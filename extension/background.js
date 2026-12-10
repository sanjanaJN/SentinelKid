const DEFAULT_BACKEND_URL = 'http://127.0.0.1:8000';
const HEARTBEAT_ALARM = 'sentinelkid-heartbeat';

let livePlayback = {
  platform: 'youtube',
  current_url: null,
  current_video_id: null,
  is_playing: false,
  lastPingAt: 0,
};
const analyzingVideos = new Map();
const lastDecisionPollAt = new Map();
const RELEASE_POLL_INTERVAL_MS = 3000;

async function getState() {
  return chrome.storage.local.get({
    backendUrl: DEFAULT_BACKEND_URL,
    deviceToken: '',
    deviceId: '',
    childId: '',
    childName: '',
    ageGroup: '',
    protectionState: 'offline',
    lastHeartbeat: null,
    lastDecision: null,
    lastError: '',
    offlineQueue: [],
    blockedVideos: {},
    activeBlockVideoId: null,
    activeBlockMessage: null,
  });
}

function updateIconBadge(state) {
  const map = {
    active: { text: 'ON', color: '#3DDC97' },
    limited: { text: 'LIM', color: '#F5B942' },
    offline: { text: 'OFF', color: '#FF4D4D' },
  };
  const cfg = map[state] || map.offline;
  chrome.action.setBadgeText({ text: cfg.text });
  chrome.action.setBadgeBackgroundColor({ color: cfg.color });
}

async function queueOfflineEvent(event) {
  const data = await getState();
  const queue = Array.isArray(data.offlineQueue) ? data.offlineQueue : [];
  queue.push({ ...event, queued_at: new Date().toISOString() });
  await chrome.storage.local.set({ offlineQueue: queue.slice(-50) });
}

async function flushOfflineQueue(backendUrl, deviceToken) {
  const data = await getState();
  const queue = Array.isArray(data.offlineQueue) ? data.offlineQueue : [];
  if (queue.length === 0) return;

  const remaining = [];
  for (let i = 0; i < queue.length; i += 1) {
    const item = queue[i];
    try {
      const resp = await fetch(`${backendUrl}${item.path}`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'X-Device-Token': deviceToken,
        },
        body: JSON.stringify(item.body),
      });
      if (!resp.ok) {
        remaining.push(item);
      }
    } catch {
      remaining.push(...queue.slice(i));
      break;
    }
  }
  await chrome.storage.local.set({ offlineQueue: remaining });
}

async function sendHeartbeat() {
  const data = await getState();
  if (!data.deviceToken) {
    await chrome.storage.local.set({
      protectionState: 'offline',
      lastError: 'Extension not paired yet. Open Options to pair with a code.',
    });
    updateIconBadge('offline');
    return { protectionState: 'offline' };
  }

  const nowMs = Date.now();
  const recentPlayback = livePlayback.is_playing && nowMs - livePlayback.lastPingAt < 25000;

  try {
    await flushOfflineQueue(data.backendUrl, data.deviceToken);
    const resp = await fetch(`${data.backendUrl}/api/devices/heartbeat`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'X-Device-Token': data.deviceToken,
      },
      body: JSON.stringify({
        platform: livePlayback.platform || 'youtube',
        extension_version: chrome.runtime.getManifest().version,
        current_url: livePlayback.current_url,
        current_video_id: livePlayback.current_video_id,
        is_playing: recentPlayback,
        watched_delta_seconds: recentPlayback ? 20 : 0,
      }),
    });

    if (!resp.ok) {
      throw new Error(`Server returned HTTP ${resp.status}`);
    }

    const hb = await resp.json();
    const state = hb.protection_state || 'limited';
    const current = await getState();
    const blockedVideos = { ...(current.blockedVideos || {}) };
    if (hb.active_block_video_id) {
      blockedVideos[hb.active_block_video_id] = hb.active_block_message || null;
    } else {
      for (const key of Object.keys(blockedVideos)) {
        delete blockedVideos[key];
      }
    }
    await chrome.storage.local.set({
      protectionState: state,
      childName: hb.child_name,
      lastHeartbeat: hb.server_time || new Date().toISOString(),
      lastError: '',
      blockedVideos,
      activeBlockVideoId: hb.active_block_video_id || null,
      activeBlockMessage: hb.active_block_message || null,
    });
    updateIconBadge(state);
    broadcastToYouTubeTabs({ type: 'STATUS_UPDATE', protectionState: state });

    if (!hb.active_block_video_id) {
      broadcastToYouTubeTabs({ type: 'RELEASE_VIDEO', videoId: livePlayback.current_video_id || null });
    }
    return hb;
  } catch (err) {
    await chrome.storage.local.set({
      protectionState: 'offline',
      lastError: `Connection error: ${err.message}`,
    });
    updateIconBadge('offline');
    broadcastToYouTubeTabs({ type: 'STATUS_UPDATE', protectionState: 'offline' });
    return { protectionState: 'offline', error: err.message };
  }
}

function broadcastToYouTubeTabs(message) {
  chrome.tabs.query({ url: 'https://www.youtube.com/*' }, (tabs) => {
    (tabs || []).forEach((tab) => {
      if (tab.id) {
        chrome.tabs.sendMessage(tab.id, message).catch(() => {});
      }
    });
  });
}

async function handleVideoStart(payload) {
  const data = await getState();
  livePlayback.current_video_id = payload.video_id;
  livePlayback.current_url = payload.video_url;
  livePlayback.is_playing = true;
  livePlayback.lastPingAt = Date.now();

  if (!data.deviceToken) {
    return { protectionState: 'offline', decision: null };
  }

  try {
    const resp = await fetch(`${data.backendUrl}/api/monitoring/video-start`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'X-Device-Token': data.deviceToken,
      },
      body: JSON.stringify(payload),
    });
    if (!resp.ok) throw new Error(`HTTP ${resp.status}`);
    const decision = await resp.json();
    const now = Date.now();
    for (const [id, startedAt] of analyzingVideos.entries()) {
      if (now - startedAt > 120000) analyzingVideos.delete(id);
    }
    if (decision.analysis_status === 'analyzing') {
      analyzingVideos.set(decision.video_id, now);
    } else {
      analyzingVideos.delete(decision.video_id);
    }

    const blockedVideos = { ...(data.blockedVideos || {}) };
    if (decision.should_block || decision.should_pause) {
      blockedVideos[decision.video_id] = decision.block_message || null;
    } else if (decision.is_released || decision.analysis_status === 'completed') {
      delete blockedVideos[decision.video_id];
    }

    const firstBlockedId = Object.keys(blockedVideos)[0] || null;
    await chrome.storage.local.set({
      lastDecision: decision,
      lastHeartbeat: new Date().toISOString(),
      lastError: '',
      blockedVideos,
      activeBlockVideoId: decision.should_block ? decision.video_id : firstBlockedId,
      activeBlockMessage: decision.should_block
        ? decision.block_message || null
        : firstBlockedId
          ? blockedVideos[firstBlockedId]
          : null,
    });
    return { protectionState: data.protectionState || 'limited', decision };
  } catch (err) {
    await queueOfflineEvent({ path: '/api/monitoring/video-start', body: payload });
    await chrome.storage.local.set({
      protectionState: 'offline',
      lastError: `Queued video event offline (${err.message})`,
    });
    updateIconBadge('offline');
    return { protectionState: 'offline', decision: null };
  }
}

chrome.runtime.onInstalled.addListener(() => {
  chrome.alarms.create(HEARTBEAT_ALARM, { periodInMinutes: 0.35 });
  sendHeartbeat();
});

chrome.runtime.onStartup.addListener(() => {
  chrome.alarms.create(HEARTBEAT_ALARM, { periodInMinutes: 0.35 });
  sendHeartbeat();
});

chrome.alarms.onAlarm.addListener((alarm) => {
  if (alarm.name === HEARTBEAT_ALARM) {
    sendHeartbeat();
  }
});

chrome.runtime.onMessage.addListener((message, _sender, sendResponse) => {
  if (message.type === 'VIDEO_START') {
    handleVideoStart(message.payload).then(sendResponse);
    return true;
  }

  if (message.type === 'PLAYBACK_PING') {
    livePlayback = {
      ...livePlayback,
      ...message.payload,
      lastPingAt: Date.now(),
    };
    (async () => {
      const st = await getState();
      const blockedVideos = { ...(st.blockedVideos || {}) };
      const vid = message.payload?.current_video_id;
      let releasedVideoId = null;

      const isAnalyzing = Boolean(vid && analyzingVideos.has(vid));
      const isBlockedVid = Boolean(vid && Object.prototype.hasOwnProperty.call(blockedVideos, vid));
      const now = Date.now();
      const lastPoll = vid ? lastDecisionPollAt.get(vid) || 0 : 0;
      const shouldPoll = Boolean(
        st.deviceToken && vid && (isAnalyzing || (isBlockedVid && now - lastPoll >= RELEASE_POLL_INTERVAL_MS))
      );

      if (shouldPoll) {
        lastDecisionPollAt.set(vid, now);
        try {
          const resp = await fetch(`${st.backendUrl}/api/monitoring/decision/${encodeURIComponent(vid)}`, {
            headers: { 'X-Device-Token': st.deviceToken },
          });
          if (resp.ok) {
            const dec = await resp.json();
            if (dec.analysis_status !== 'analyzing') {
              analyzingVideos.delete(vid);
            }

            if (dec.should_block || dec.should_pause) {
              blockedVideos[dec.video_id] = dec.block_message || null;
              broadcastToYouTubeTabs({ type: 'APPLY_DECISION', decision: dec });
            } else if (dec.is_released || (dec.analysis_status === 'completed' && !dec.should_block)) {
              if (Object.prototype.hasOwnProperty.call(blockedVideos, dec.video_id)) {
                delete blockedVideos[dec.video_id];
                releasedVideoId = dec.video_id;
              } else if (dec.is_released) {
                releasedVideoId = dec.video_id;
              }
              if (releasedVideoId) {
                broadcastToYouTubeTabs({ type: 'RELEASE_VIDEO', videoId: releasedVideoId });
              }
            }

            const nextFirstBlocked = Object.keys(blockedVideos)[0] || null;
            await chrome.storage.local.set({
              lastDecision: dec,
              blockedVideos,
              activeBlockVideoId: nextFirstBlocked,
              activeBlockMessage: nextFirstBlocked ? blockedVideos[nextFirstBlocked] : null,
            });
          }
        } catch {
          // Keep current state if polling fails temporarily
        }
      }

      const isCurrentBlocked = Boolean(vid && Object.prototype.hasOwnProperty.call(blockedVideos, vid));
      sendResponse({
        protectionState: st.protectionState,
        blockedVideos,
        releasedVideoId,
        activeBlockVideoId: isCurrentBlocked ? vid : null,
        activeBlockMessage: isCurrentBlocked ? blockedVideos[vid] : null,
      });
    })();
    return true;
  }

  if (message.type === 'GET_STATUS') {
    getState().then(sendResponse);
    return true;
  }

  if (message.type === 'FORCE_HEARTBEAT') {
    sendHeartbeat().then(sendResponse);
    return true;
  }

  if (message.type === 'PAIR_DEVICE') {
    (async () => {
      const { backendUrl, pairingCode } = message;
      const cleanUrl = (backendUrl || DEFAULT_BACKEND_URL).replace(/\/+$/, '');
      try {
        const resp = await fetch(`${cleanUrl}/api/devices/pair`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({
            pairing_code: pairingCode,
            extension_version: chrome.runtime.getManifest().version,
          }),
        });
        const body = await resp.json();
        if (!resp.ok) {
          sendResponse({ ok: false, error: body.detail || `Pairing failed (${resp.status})` });
          return;
        }
        await chrome.storage.local.set({
          backendUrl: cleanUrl,
          deviceToken: body.device_token,
          deviceId: body.device_id,
          childId: body.child_id,
          childName: body.child_name,
          ageGroup: body.age_group,
          protectionState: 'limited',
          lastError: '',
        });
        await sendHeartbeat();
        sendResponse({ ok: true, data: body });
      } catch (err) {
        sendResponse({ ok: false, error: `Could not reach backend at ${cleanUrl}: ${err.message}` });
      }
    })();
    return true;
  }

  if (message.type === 'UNPAIR') {
    analyzingVideos.clear();
    lastDecisionPollAt.clear();
    chrome.storage.local
      .set({
        deviceToken: '',
        deviceId: '',
        childId: '',
        childName: '',
        protectionState: 'offline',
        lastDecision: null,
        blockedVideos: {},
        activeBlockVideoId: null,
        activeBlockMessage: null,
      })
      .then(() => {
        updateIconBadge('offline');
        sendResponse({ ok: true });
      });
    return true;
  }

  return false;
});
