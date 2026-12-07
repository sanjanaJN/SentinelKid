import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { motion, useReducedMotion } from 'framer-motion';
import {
  ArrowRight,
  BellRing,
  Chrome,
  Cpu,
  Eye,
  LockKeyhole,
  ShieldAlert,
  ShieldCheck,
} from 'lucide-react';
import SentinelLogo from '../components/SentinelLogo';
import { apiRequest } from '../services/api';

export default function LandingPage() {
  const prefersReduced = useReducedMotion();
  const [health, setHealth] = useState(null);

  useEffect(() => {
    apiRequest('/api/health')
      .then(setHealth)
      .catch(() => setHealth({ status: 'unreachable' }));
  }, []);

  const backendUp = health?.status === 'ok';
  const aiActive = Boolean(health?.ai_engine_enabled);

  return (
    <div className="min-h-screen bg-bg-base text-ink-primary relative overflow-hidden">
      <div className="hero-wash absolute inset-0 pointer-events-none" />

      {/* Header */}
      <header className="relative z-10 max-w-6xl mx-auto px-5 sm:px-8 py-6 flex items-center justify-between">
        <SentinelLogo subtitle="Child Safety System" />
        <nav className="flex items-center gap-3">
          <Link
            to="/login"
            className="rounded-lg px-4 py-2 text-sm font-medium text-ink-secondary hover:text-ink-primary transition-colors"
          >
            Sign in
          </Link>
          <Link
            to="/register"
            className="rounded-lg bg-accent hover:bg-accent-hover px-4 py-2 text-sm font-semibold text-bg-base transition-colors"
          >
            Create account
          </Link>
        </nav>
      </header>

      {/* Asymmetric Hero */}
      <main className="relative z-10 max-w-6xl mx-auto px-5 sm:px-8 pt-8 pb-20 space-y-20">
        <section className="grid grid-cols-1 lg:grid-cols-12 gap-10 items-center">
          <motion.div
            initial={prefersReduced ? false : { opacity: 0, y: 16 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.45 }}
            className="lg:col-span-7 space-y-6"
          >
            <div className="inline-flex items-center gap-2 rounded-pill border border-maroon-500/60 bg-maroon-900/70 px-3.5 py-1 text-xs font-medium text-ink-secondary">
              <Chrome className="w-3.5 h-3.5 text-accent" strokeWidth={1.75} />
              <span>YouTube Extension + FastAPI + Real-Time Parent Alerts</span>
            </div>

            <h1 className="font-display text-4xl sm:text-5xl lg:text-[3.35rem] font-semibold leading-[1.1] tracking-tight text-ink-primary">
              Calm, transparent video safety for families.
            </h1>

            <p className="text-base sm:text-lg text-ink-secondary max-w-xl leading-relaxed">
              SentinelKid watches over YouTube playback alongside your child, pauses risky videos
              automatically, and sends an explanation straight to your parent dashboard.
            </p>

            <div className="flex flex-wrap items-center gap-3.5 pt-2">
              <Link
                to="/login"
                className="inline-flex items-center gap-2 rounded-lg bg-accent hover:bg-accent-hover px-5 py-3 text-sm font-semibold text-bg-base transition-colors"
              >
                <span>Open Parent Console</span>
                <ArrowRight className="w-4 h-4" strokeWidth={2} />
              </Link>
              <Link
                to="/register"
                className="inline-flex items-center gap-2 rounded-lg border border-border-subtle bg-bg-raised hover:bg-bg-card px-5 py-3 text-sm font-medium text-ink-primary transition-colors"
              >
                <span>Set up a family profile</span>
              </Link>
            </div>

            <div className="pt-3 flex flex-wrap items-center gap-6 text-xs text-ink-muted">
              <span className="inline-flex items-center gap-1.5">
                <Eye className="w-3.5 h-3.5 text-status-active" strokeWidth={1.75} />
                Disclosed to child with visible badge
              </span>
              <span className="inline-flex items-center gap-1.5">
                <LockKeyhole className="w-3.5 h-3.5 text-violet-brand" strokeWidth={1.75} />
                No raw video or audio stored
              </span>
            </div>
          </motion.div>

          {/* Hero Live Protection Shield Card (Glass surface #1) */}
          <motion.div
            initial={prefersReduced ? false : { opacity: 0, scale: 0.97 }}
            animate={{ opacity: 1, scale: 1 }}
            transition={{ duration: 0.5, delay: 0.08 }}
            className="lg:col-span-5"
          >
            <div className="glass-surface rounded-2xl p-6 sm:p-7 shadow-shield space-y-6">
              <div className="flex items-center justify-between">
                <span className="text-xs font-mono uppercase tracking-wider text-ink-muted">
                  Live System Check
                </span>
                <span
                  className={`inline-flex items-center gap-1.5 rounded-pill px-2.5 py-1 text-xs font-medium border ${
                    backendUp
                      ? aiActive
                        ? 'bg-status-active/15 text-status-active border-status-active/40'
                        : 'bg-status-limited/15 text-status-limited border-status-limited/40'
                      : 'bg-status-offline/15 text-status-offline border-status-offline/40'
                  }`}
                >
                  {backendUp ? (
                    aiActive ? (
                      <ShieldCheck className="w-3.5 h-3.5" strokeWidth={1.9} />
                    ) : (
                      <ShieldAlert className="w-3.5 h-3.5" strokeWidth={1.9} />
                    )
                  ) : (
                    <ShieldAlert className="w-3.5 h-3.5" strokeWidth={1.9} />
                  )}
                  <span>
                    {!health
                      ? 'Checking...'
                      : !backendUp
                      ? 'Backend Offline'
                      : aiActive
                      ? 'AI + Backend Ready'
                      : 'Core Online (AI Pending)'}
                  </span>
                </span>
              </div>

              {/* Animated Shield Crest */}
              <div className="flex items-center gap-5 py-2">
                <motion.div
                  animate={
                    prefersReduced
                      ? {}
                      : { scale: [1, 1.03, 1], opacity: [0.92, 1, 0.92] }
                  }
                  transition={{ duration: 4, repeat: Infinity, ease: 'easeInOut' }}
                  className="w-20 h-20 rounded-2xl bg-maroon-900 border border-maroon-500/60 flex items-center justify-center shrink-0"
                >
                  <SentinelLogo size={46} showWordmark={false} />
                </motion.div>
                <div className="space-y-1">
                  <p className="font-display text-xl font-semibold text-ink-primary">
                    Transparent by design
                  </p>
                  <p className="text-sm text-ink-secondary leading-snug">
                    Status turns green only when backend, extension heartbeat, and AI screening are all running.
                  </p>
                </div>
              </div>

              <div className="grid grid-cols-2 gap-3 pt-2 border-t border-border-subtle/70 text-xs">
                <div className="rounded-lg bg-bg-base/70 p-3 border border-border-subtle">
                  <span className="text-ink-muted block">Database Engine</span>
                  <span className="font-mono text-ink-primary mt-1 block">
                    {health?.database_engine || 'connecting'}
                  </span>
                </div>
                <div className="rounded-lg bg-bg-base/70 p-3 border border-border-subtle">
                  <span className="text-ink-muted block">Supported Site</span>
                  <span className="font-mono text-ink-primary mt-1 block">YouTube (MV3)</span>
                </div>
              </div>
            </div>
          </motion.div>
        </section>

        {/* Asymmetric Architecture Strip (not 3 identical cards) */}
        <section className="grid grid-cols-1 lg:grid-cols-12 gap-6 items-stretch">
          <div className="lg:col-span-7 rounded-panel bg-bg-card border border-border-subtle p-6 sm:p-7 flex flex-col justify-between gap-5">
            <div className="space-y-2">
              <span className="text-xs font-mono uppercase tracking-wider text-violet-brand">
                Four-part pipeline
              </span>
              <h2 className="font-display text-2xl font-semibold text-ink-primary">
                Built so parents see why a video stopped
              </h2>
              <p className="text-sm text-ink-secondary leading-relaxed">
                Instead of relying on video titles alone, SentinelKid inspects temporary low-resolution
                clips and spoken audio, scores risk by your child&apos;s age group, and deletes the
                temporary clip right after scoring.
              </p>
            </div>
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 pt-2">
              <div className="border-l-2 border-maroon-500 pl-3.5">
                <p className="text-sm font-semibold text-ink-primary flex items-center gap-2">
                  <Cpu className="w-4 h-4 text-violet-brand" strokeWidth={1.75} />
                  Visual &amp; audio checks
                </p>
                <p className="text-xs text-ink-secondary mt-1">
                  OpenCV frame sampling, CLIP screening, NSFW check, and Whisper speech review.
                </p>
              </div>
              <div className="border-l-2 border-accent pl-3.5">
                <p className="text-sm font-semibold text-ink-primary flex items-center gap-2">
                  <BellRing className="w-4 h-4 text-accent" strokeWidth={1.75} />
                  Parent release control
                </p>
                <p className="text-xs text-ink-secondary mt-1">
                  Blocked videos stay paused until a parent reviews the reason and taps Release.
                </p>
              </div>
            </div>
          </div>

          <div className="lg:col-span-5 rounded-panel bg-maroon-900/50 border border-maroon-700/80 p-6 sm:p-7 flex flex-col justify-between gap-4">
            <div className="space-y-2">
              <span className="text-xs font-mono uppercase tracking-wider text-accent">
                Child-first tone
              </span>
              <h2 className="font-display text-2xl font-semibold text-ink-primary">
                No hidden spyware. No scary warnings.
              </h2>
              <p className="text-sm text-ink-secondary leading-relaxed">
                A visible &ldquo;Protected by SentinelKid&rdquo; badge stays on YouTube, and any
                paused video explains calmly that a parent has been notified.
              </p>
            </div>
            <div className="rounded-lg bg-bg-base/80 border border-border-subtle p-3.5 text-xs text-ink-secondary">
              &ldquo;SentinelKid paused this video because it may contain content that is not
              suitable for your age. Your parent has been notified.&rdquo;
            </div>
          </div>
        </section>
      </main>
    </div>
  );
}
