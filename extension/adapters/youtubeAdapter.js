// YouTube platform adapter (only YouTube is implemented in this release).
(function (global) {
  const { PlatformAdapter } = global.SentinelKidAdapters;

  class YouTubeAdapter extends PlatformAdapter {
    constructor() {
      super('youtube');
      this._lastVideoId = null;
      this._lastTitle = null;
    }

    matchesUrl(url) {
      try {
        const parsed = new URL(url);
        if (!parsed.hostname.includes('youtube.com')) return false;
        if (parsed.pathname === '/watch' && parsed.searchParams.has('v')) return true;
        if (/^\/shorts\/[^/?#]+/.test(parsed.pathname)) return true;
        return false;
      } catch {
        return false;
      }
    }

    extractVideoMetadata() {
      try {
        const parsed = new URL(window.location.href);
        const shortsMatch = parsed.pathname.match(/^\/shorts\/([^/?#]+)/);
        const videoId = parsed.searchParams.get('v') || (shortsMatch ? shortsMatch[1] : null);
        if (!videoId) return null;

        const titleEl =
          document.querySelector('h1.ytd-watch-metadata yt-formatted-string') ||
          document.querySelector('#title h1 yt-formatted-string') ||
          document.querySelector('ytd-reel-video-renderer[is-active] h2 yt-formatted-string') ||
          document.querySelector('yt-shorts-video-title-view-model h2') ||
          document.querySelector('meta[name="title"]');

        const flexy = document.querySelector('ytd-watch-flexy');
        const flexyVid = flexy ? flexy.getAttribute('video-id') : null;
        const domMatches = !flexyVid || flexyVid === videoId;
        const docTitle = document.title.replace(/\s*-\s*YouTube$/, '').trim();
        const rawTitle =
          domMatches && titleEl
            ? titleEl.textContent || titleEl.getAttribute('content') || docTitle
            : docTitle;

        let cleanedTitle = (rawTitle || '').trim();
        // Avoid attaching the previous video's lagged SPA DOM title to a newly navigated videoId
        if (this._lastVideoId && this._lastVideoId !== videoId && cleanedTitle && cleanedTitle === this._lastTitle) {
          cleanedTitle = '';
        }
        this._lastVideoId = videoId;
        if (cleanedTitle) {
          this._lastTitle = cleanedTitle;
        }

        const channelEl =
          document.querySelector('#owner #channel-name a') ||
          document.querySelector('ytd-channel-name a');

        const videoEl = this.getVideoElement();
        const durationSeconds =
          videoEl && Number.isFinite(videoEl.duration) ? Math.round(videoEl.duration) : 0;

        return {
          platform: 'youtube',
          video_id: videoId,
          video_title: (cleanedTitle || `YouTube Video (${videoId})`).slice(0, 300),
          video_url: window.location.href,
          channel_name: channelEl ? channelEl.textContent.trim().slice(0, 150) : null,
          duration_seconds: durationSeconds,
        };
      } catch {
        return null;
      }
    }
  }

  global.SentinelKidAdapters.register(new YouTubeAdapter());
})(window);
