// Modular platform adapter registry.
// Additional supported platforms can register adapters without changing content.js core.
(function (global) {
  class PlatformAdapter {
    constructor(name) {
      this.name = name;
    }

    matchesUrl(_url) {
      return false;
    }

    extractVideoMetadata() {
      return null;
    }

    getAllVideoElements() {
      return Array.from(document.querySelectorAll('video'));
    }

    getVideoElement() {
      const videos = this.getAllVideoElements();
      return (
        videos.find((v) => !v.paused && v.offsetWidth > 0 && v.offsetHeight > 0) ||
        videos.find((v) => v.offsetWidth > 0 && v.offsetHeight > 0 && v.readyState > 0) ||
        videos[0] ||
        null
      );
    }

    pauseAndMute() {
      const videos = this.getAllVideoElements();
      for (const video of videos) {
        try {
          if (!video.paused) {
            video.pause();
          }
          video.muted = true;
        } catch {
          // ignore transient media errors
        }
      }
    }

    unmuteAll() {
      const videos = this.getAllVideoElements();
      for (const video of videos) {
        try {
          video.muted = false;
        } catch {
          // ignore
        }
      }
    }
  }

  global.SentinelKidAdapters = global.SentinelKidAdapters || {
    PlatformAdapter,
    registry: {},
    register(adapter) {
      this.registry[adapter.name] = adapter;
    },
    resolve(url) {
      return Object.values(this.registry).find((adapter) => adapter.matchesUrl(url)) || null;
    },
  };
})(window);
