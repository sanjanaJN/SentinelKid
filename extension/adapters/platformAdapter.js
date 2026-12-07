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

    getVideoElement() {
      return document.querySelector('video');
    }

    pauseAndMute() {
      const video = this.getVideoElement();
      if (video) {
        if (!video.paused) {
          video.pause();
        }
        video.muted = true;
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
