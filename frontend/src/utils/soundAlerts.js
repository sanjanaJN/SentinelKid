// Three distinct Web Audio alert tones for HIGH, CRITICAL, and EXTREME severity.

let audioCtx = null;

function getAudioContext() {
  if (typeof window === 'undefined') return null;
  const Ctx = window.AudioContext || window.webkitAudioContext;
  if (!Ctx) return null;
  if (!audioCtx) {
    audioCtx = new Ctx();
  }
  if (audioCtx.state === 'suspended') {
    audioCtx.resume().catch(() => {});
  }
  return audioCtx;
}

function playToneSequence(steps) {
  const ctx = getAudioContext();
  if (!ctx) return;

  const now = ctx.currentTime;
  steps.forEach(({ freq, start, duration, type = 'sine', gain = 0.14 }) => {
    const osc = ctx.createOscillator();
    const amp = ctx.createGain();
    osc.type = type;
    osc.frequency.setValueAtTime(freq, now + start);

    amp.gain.setValueAtTime(0.001, now + start);
    amp.gain.exponentialRampToValueAtTime(gain, now + start + 0.02);
    amp.gain.exponentialRampToValueAtTime(0.001, now + start + duration);

    osc.connect(amp);
    amp.connect(ctx.destination);
    osc.start(now + start);
    osc.stop(now + start + duration + 0.02);
  });
}

export function playSeverityAlertSound(soundType) {
  const level = (soundType || 'none').toLowerCase();
  if (level === 'none') return;

  if (level === 'high') {
    // Gentle two-note amber chime
    playToneSequence([
      { freq: 523.25, start: 0.0, duration: 0.16, type: 'sine', gain: 0.12 },
      { freq: 659.25, start: 0.18, duration: 0.22, type: 'sine', gain: 0.12 },
    ]);
    return;
  }

  if (level === 'critical') {
    // Urgent three-pulse alert
    playToneSequence([
      { freq: 740, start: 0.0, duration: 0.14, type: 'triangle', gain: 0.16 },
      { freq: 587.33, start: 0.16, duration: 0.14, type: 'triangle', gain: 0.16 },
      { freq: 740, start: 0.34, duration: 0.24, type: 'triangle', gain: 0.18 },
    ]);
    return;
  }

  if (level === 'extreme') {
    // High-priority double-siren burst
    playToneSequence([
      { freq: 880, start: 0.0, duration: 0.13, type: 'sawtooth', gain: 0.14 },
      { freq: 622.25, start: 0.14, duration: 0.13, type: 'sawtooth', gain: 0.14 },
      { freq: 880, start: 0.3, duration: 0.13, type: 'sawtooth', gain: 0.15 },
      { freq: 987.77, start: 0.45, duration: 0.28, type: 'sawtooth', gain: 0.16 },
    ]);
  }
}

export async function requestBrowserNotificationPermission() {
  if (typeof window === 'undefined' || !('Notification' in window)) return 'unsupported';
  if (Notification.permission === 'granted') return 'granted';
  if (Notification.permission === 'denied') return 'denied';
  try {
    return await Notification.requestPermission();
  } catch {
    return 'denied';
  }
}

export function showBrowserNotification(title, body) {
  if (typeof window === 'undefined' || !('Notification' in window)) return;
  if (Notification.permission !== 'granted') return;
  try {
    new Notification(title, { body, tag: 'sentinelkid-alert' });
  } catch {
    // Ignore browser notification errors in restricted contexts
  }
}
