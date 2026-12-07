// YouTube platform adapter (only YouTube is implemented in this release).
(function (global) {
  const { PlatformAdapter } = global.SentinelKidAdapters;

  class YouTubeAdapter extends PlatformAdapter {
    constructor() {
      super('youtube');
    }

    matchesUrl(url) {
      try {
        const parsed = new URL(url);
        return parsed.hostname.includes('youtube.com') && parsed.pathname === '/watch' && parsed.searchParams.has('v');
      } catch {
        return false;
      }
    }

    extractVideoMetadata() {
      try {
        const parsed = new URL(window.location.href);
        const videoId = parsed.searchParams.get('v');
        if (!videoId) return null;

        const titleEl =
          document.querySelector('h1.ytd-watch-metadata yt-formatted-string') ||
          document.querySelector('#title h1 yt-formatted-string') ||
          document.querySelector('meta[name="title"]');

        const rawTitle = titleEl
          ? titleEl.textContent || titleEl.getAttribute('content') || ''
          : document.title.replace(/\s*-\s*YouTube$/, '');

        const channelEl =
          document.querySelector('#owner #channel-name a') ||
          document.querySelector('ytd-channel-name a');

        const videoEl = this.getVideoElement();
        const durationSeconds =
          videoEl && Number.isFinite(videoEl.duration) ? Math.round(videoEl.duration) : 0;

        return {
          platform: 'youtube',
          video_id: videoId,
          video_title: (rawTitle || `YouTube Video ${videoId}`).trim().slice(0, 300),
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
