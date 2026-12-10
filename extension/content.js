(function () {
  const FRIENDLY_BLOCK_MESSAGE =
    'SentinelKid paused this video because it may contain content that is not suitable for your age. Your parent has been notified.';

  let currentVideoId = null;
  let activeBlockedVideoId = null;
  let lastBlockDecision = null;
  let blockWatchdog = null;
  let keyGuardBound = false;
  let reportedVideoIds = new Set();

  function blockKeyHandler(e) {
    if (!activeBlockedVideoId || currentVideoId !== activeBlockedVideoId) return;
    const blockedKeys = [
      ' ',
      'Spacebar',
      'k',
      'K',
      'MediaPlayPause',
      'f',
      'F',
      'j',
      'J',
      'l',
      'L',
      'ArrowLeft',
      'ArrowRight',
    ];
    if (blockedKeys.includes(e.key) || e.code === 'Space' || /^[0-9]$/.test(e.key)) {
      e.preventDefault();
      e.stopImmediatePropagation();
    }
  }

  function enforceBlock(adapter) {
    adapter.pauseAndMute();
    if (document.fullscreenElement && typeof document.exitFullscreen === 'function') {
      document.exitFullscreen().catch(() => {});
    }
  }

  function ensureBadge(state = 'limited') {
    let badge = document.getElementById('sentinelkid-badge');
    if (!badge) {
      badge = document.createElement('div');
      badge.id = 'sentinelkid-badge';
      badge.innerHTML = `<span class="sk-dot"></span><span>Protected by SentinelKid</span>`;
      document.body.appendChild(badge);
    }
    badge.classList.remove('sk-active', 'sk-limited', 'sk-offline');
    if (state === 'active') badge.classList.add('sk-active');
    else if (state === 'offline') badge.classList.add('sk-offline');
    else badge.classList.add('sk-limited');
  }

  function removeBlockOverlay(adapter = null, unmute = false) {
    activeBlockedVideoId = null;
    lastBlockDecision = null;
    document.documentElement.classList.remove('sk-player-locked');
    if (blockWatchdog) {
      clearInterval(blockWatchdog);
      blockWatchdog = null;
    }
    const overlay = document.getElementById('sentinelkid-block-overlay');
    if (overlay) overlay.remove();
    if (unmute && adapter) {
      adapter.unmuteAll();
    }
  }

  function renderOverlayDom(decision) {
    let overlay = document.getElementById('sentinelkid-block-overlay');
    if (!overlay) {
      overlay = document.createElement('div');
      overlay.id = 'sentinelkid-block-overlay';
      (document.fullscreenElement || document.body || document.documentElement).appendChild(overlay);
    }

    const messageText = decision.block_message || FRIENDLY_BLOCK_MESSAGE;
    const categoryText = decision.category ? decision.category.replace(/_/g, ' ') : 'Safety policy';
    const severityText = decision.risk_level || 'BLOCKED';
    const simNotice = decision.is_simulated ? ' [SIMULATION]' : '';

    overlay.innerHTML = `
      <div class="sk-overlay-card" role="dialog" aria-modal="true" aria-labelledby="sk-block-title">
        <div class="sk-overlay-crest">
          <svg width="32" height="32" viewBox="0 0 44 44" fill="none" aria-hidden="true">
            <path d="M22 3L38 9.2V21.5C38 30.8 31.1 37.9 22 41C12.9 37.9 6 30.8 6 21.5V9.2L22 3Z" fill="#2A0F1A" stroke="#7A2238" stroke-width="2.2"/>
            <circle cx="22" cy="21.5" r="3" fill="#E5566D"/>
          </svg>
        </div>
        <h2 id="sk-block-title" class="sk-overlay-title">Video Paused${simNotice}</h2>
        <p class="sk-overlay-message">${messageText}</p>
        <div class="sk-overlay-meta">
          <div><strong>Severity:</strong> ${severityText}</div>
          <div><strong>Category:</strong> ${categoryText}</div>
          <div><strong>Details:</strong> ${decision.explanation || 'Paused pending parent review.'}</div>
        </div>
        <p class="sk-overlay-note">A parent can review and release this video from their SentinelKid dashboard.</p>
      </div>
    `;
  }

  function bindVideoListeners(adapter) {
    const videos = adapter.getAllVideoElements ? adapter.getAllVideoElements() : [];
    for (const videoEl of videos) {
      if (videoEl.dataset.skBound === '1') continue;
      videoEl.dataset.skBound = '1';
      const onAttempt = (ev) => {
        if (activeBlockedVideoId && currentVideoId === activeBlockedVideoId) {
          try {
            ev.stopImmediatePropagation();
          } catch {}
          enforceBlock(adapter);
          return;
        }
        if (ev.type === 'play') {
          const playMeta = adapter.extractVideoMetadata();
          if (playMeta && !reportedVideoIds.has(playMeta.video_id)) {
            setTimeout(() => {
              const settled = adapter.extractVideoMetadata();
              if (settled && !reportedVideoIds.has(settled.video_id)) {
                reportedVideoIds.add(settled.video_id);
                reportVideoStart(adapter);
              }
            }, 500);
          }
        }
      };
      ['play', 'playing', 'seeking', 'ratechange'].forEach((evt) => {
        videoEl.addEventListener(evt, onAttempt, true);
      });
    }
  }

  function showBlockOverlay(decision, adapter) {
    activeBlockedVideoId = decision.video_id;
    lastBlockDecision = decision;
    document.documentElement.classList.add('sk-player-locked');
    enforceBlock(adapter);
    bindVideoListeners(adapter);
    if (!keyGuardBound) {
      keyGuardBound = true;
      window.addEventListener('keydown', blockKeyHandler, true);
    }

    renderOverlayDom(decision);

    // Enforce pause + mute aggressively if the player or user tries to resume while blocked
    if (blockWatchdog) clearInterval(blockWatchdog);
    blockWatchdog = setInterval(() => {
      if (!activeBlockedVideoId) return;
      document.documentElement.classList.add('sk-player-locked');
      enforceBlock(adapter);
      bindVideoListeners(adapter);
      if (!document.getElementById('sentinelkid-block-overlay') && lastBlockDecision) {
        renderOverlayDom(lastBlockDecision);
      }
    }, 150);
  }

  function applyDecision(decision, adapter) {
    if (!decision) return;
    if (decision.should_block || decision.should_pause) {
      showBlockOverlay(decision, adapter);
    } else if (decision.is_released && (!activeBlockedVideoId || decision.video_id === activeBlockedVideoId)) {
      removeBlockOverlay(adapter, true);
    }
  }

  function checkCurrentVideo() {
    const adapter = window.SentinelKidAdapters?.resolve(window.location.href);
    if (!adapter) {
      removeBlockOverlay();
      return;
    }

    ensureBadge('limited');
    const meta = adapter.extractVideoMetadata();
    if (!meta) return;

    if (currentVideoId !== meta.video_id) {
      currentVideoId = meta.video_id;
      reportedVideoIds.delete(meta.video_id);
      removeBlockOverlay(adapter, true);
    }

    bindVideoListeners(adapter);

    if (!reportedVideoIds.has(meta.video_id)) {
      reportedVideoIds.add(meta.video_id);
      reportVideoStart(adapter);
    }
  }

  function reportVideoStart(adapter) {
    const meta = adapter.extractVideoMetadata();
    if (!meta) return;
    chrome.runtime.sendMessage({ type: 'VIDEO_START', payload: meta }, (response) => {
      if (chrome.runtime.lastError || !response) return;
      if (response.protectionState) {
        ensureBadge(response.protectionState);
      }
      if (response.decision) {
        applyDecision(response.decision, adapter);
      }
    });
  }

  // Periodically send playback status to background for screen-time accuracy
  setInterval(() => {
    const adapter = window.SentinelKidAdapters?.resolve(window.location.href);
    if (!adapter) return;
    const meta = adapter.extractVideoMetadata();
    if (meta && meta.video_id !== currentVideoId) {
      checkCurrentVideo();
    }
    const videoEl = adapter.getVideoElement();
    const isPlaying = Boolean(videoEl && !videoEl.paused && !videoEl.ended);
    chrome.runtime.sendMessage(
      {
        type: 'PLAYBACK_PING',
        payload: {
          platform: 'youtube',
          current_url: window.location.href,
          current_video_id: meta ? meta.video_id : null,
          is_playing: isPlaying,
        },
      },
      (response) => {
        if (chrome.runtime.lastError || !response) return;
        if (response.protectionState) {
          ensureBadge(response.protectionState);
        }
        const blockedMap = response.blockedVideos || {};
        const vid = meta?.video_id || null;
        const isBlockedNow = Boolean(
          vid && (Object.prototype.hasOwnProperty.call(blockedMap, vid) || response.activeBlockVideoId === vid)
        );
        if (isBlockedNow) {
          showBlockOverlay(
            {
              video_id: vid,
              block_message: blockedMap[vid] || response.activeBlockMessage || FRIENDLY_BLOCK_MESSAGE,
              risk_level: 'BLOCKED',
              explanation: 'This video is paused by parental safety policy.',
            },
            adapter
          );
        } else if (
          activeBlockedVideoId &&
          (!vid ||
            activeBlockedVideoId !== vid ||
            response.releasedVideoId === activeBlockedVideoId ||
            !Object.prototype.hasOwnProperty.call(blockedMap, activeBlockedVideoId))
        ) {
          removeBlockOverlay(adapter, response.releasedVideoId === activeBlockedVideoId);
        }
      }
    );
  }, 1500);

  chrome.runtime.onMessage.addListener((message) => {
    const adapter = window.SentinelKidAdapters?.resolve(window.location.href);
    if (message.type === 'APPLY_DECISION' && adapter) {
      applyDecision(message.decision, adapter);
    } else if (message.type === 'RELEASE_VIDEO') {
      if (!message.videoId || message.videoId === activeBlockedVideoId || message.videoId === currentVideoId) {
        removeBlockOverlay(adapter, true);
      }
    } else if (message.type === 'STATUS_UPDATE') {
      ensureBadge(message.protectionState || 'limited');
    }
  });

  window.addEventListener('yt-navigate-finish', () => {
    reportedVideoIds.clear();
    setTimeout(checkCurrentVideo, 900);
  });
  window.addEventListener('popstate', () => setTimeout(checkCurrentVideo, 500));

  ensureBadge('limited');
  setTimeout(checkCurrentVideo, 900);
})();
