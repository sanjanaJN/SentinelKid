(function () {
  const FRIENDLY_BLOCK_MESSAGE =
    'SentinelKid paused this video because it may contain content that is not suitable for your age. Your parent has been notified.';

  let currentVideoId = null;
  let activeBlockedVideoId = null;
  let blockWatchdog = null;
  let reportedVideoIds = new Set();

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

  function removeBlockOverlay() {
    activeBlockedVideoId = null;
    if (blockWatchdog) {
      clearInterval(blockWatchdog);
      blockWatchdog = null;
    }
    const overlay = document.getElementById('sentinelkid-block-overlay');
    if (overlay) overlay.remove();
  }

  function showBlockOverlay(decision, adapter) {
    activeBlockedVideoId = decision.video_id;
    adapter.pauseAndMute();

    let overlay = document.getElementById('sentinelkid-block-overlay');
    if (!overlay) {
      overlay = document.createElement('div');
      overlay.id = 'sentinelkid-block-overlay';
      document.body.appendChild(overlay);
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

    // Enforce pause + mute if the video tries to resume while block is active
    if (blockWatchdog) clearInterval(blockWatchdog);
    blockWatchdog = setInterval(() => {
      if (!activeBlockedVideoId) return;
      adapter.pauseAndMute();
    }, 500);
  }

  function applyDecision(decision, adapter) {
    if (!decision) return;
    if (decision.should_block || decision.should_pause) {
      showBlockOverlay(decision, adapter);
    } else if (activeBlockedVideoId && decision.video_id === activeBlockedVideoId && decision.is_released) {
      removeBlockOverlay();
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
      removeBlockOverlay();
    }

    const videoEl = adapter.getVideoElement();
    if (videoEl && !videoEl.dataset.skBound) {
      videoEl.dataset.skBound = '1';
      videoEl.addEventListener('play', () => {
        if (activeBlockedVideoId && currentVideoId === activeBlockedVideoId) {
          adapter.pauseAndMute();
          return;
        }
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
      });
    }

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
        if (response.activeBlockVideoId && meta && response.activeBlockVideoId === meta.video_id) {
          showBlockOverlay(
            {
              video_id: response.activeBlockVideoId,
              block_message: response.activeBlockMessage || FRIENDLY_BLOCK_MESSAGE,
              risk_level: 'BLOCKED',
              explanation: 'This video is paused by parental safety policy.',
            },
            adapter
          );
        } else if (activeBlockedVideoId && (!response.activeBlockVideoId || response.activeBlockVideoId !== activeBlockedVideoId)) {
          removeBlockOverlay();
        }
      }
    );
  }, 1500);

  chrome.runtime.onMessage.addListener((message) => {
    const adapter = window.SentinelKidAdapters?.resolve(window.location.href);
    if (message.type === 'APPLY_DECISION' && adapter) {
      applyDecision(message.decision, adapter);
    } else if (message.type === 'RELEASE_VIDEO') {
      if (!message.videoId || message.videoId === activeBlockedVideoId) {
        removeBlockOverlay();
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
