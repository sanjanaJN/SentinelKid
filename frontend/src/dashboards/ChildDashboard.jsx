import { useCallback, useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import {
  ArrowLeft,
  Clock,
  Eye,
  HeartHandshake,
  ShieldAlert,
  ShieldCheck,
  ShieldOff,
  Sparkles,
} from 'lucide-react';
import SentinelLogo from '../components/SentinelLogo';
import { useAuth } from '../context/AuthContext';
import { apiRequest } from '../services/api';

const AGE_DISPLAY = {
  under_7: 'Under 7',
  '7_10': 'Ages 7 to 10',
  '11_13': 'Ages 11 to 13',
  '14_16': 'Ages 14 to 16',
  '17_plus': 'Ages 17+',
};

export default function ChildDashboard() {
  const { childToken, parentToken, childrenList, activeChildId, enterChildSession } = useAuth();
  const [data, setData] = useState(null);
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(true);

  const loadChildView = useCallback(async () => {
    let activeTok = childToken;
    if (!activeTok && parentToken && childrenList.length > 0) {
      try {
        const targetId = activeChildId || childrenList[0].id;
        const session = await enterChildSession(targetId);
        activeTok = session.access_token;
      } catch {
        // Fall through to error message below
      }
    }
    if (!activeTok) {
      setError('Select a child profile from Role Selection first.');
      setLoading(false);
      return;
    }
    try {
      const res = await apiRequest('/api/monitoring/child-dashboard', { token: activeTok });
      setData(res);
      setError('');
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }, [childToken, parentToken, childrenList, activeChildId, enterChildSession]);

  useEffect(() => {
    loadChildView();
    const timer = setInterval(loadChildView, 15000);
    return () => clearInterval(timer);
  }, [loadChildView]);

  const state = data?.health?.protection_state || 'offline';
  const indicatorConfig = {
    active: {
      title: 'Protection Active',
      note: 'All SentinelKid safety checks and your browser helper are running.',
      bg: 'bg-status-active/15 border-status-active/45',
      text: 'text-status-active',
      Icon: ShieldCheck,
    },
    limited: {
      title: 'Monitoring Limited',
      note: 'Basic rules are on, while live AI screening or device heartbeat is still starting up.',
      bg: 'bg-status-limited/15 border-status-limited/45',
      text: 'text-status-limited',
      Icon: ShieldAlert,
    },
    offline: {
      title: 'Protection Offline',
      note: 'No active Chrome extension heartbeat is connected right now. Ask a parent to check pairing.',
      bg: 'bg-status-offline/15 border-status-offline/45',
      text: 'text-status-offline',
      Icon: ShieldOff,
    },
  }[state];

  const IndicatorIcon = indicatorConfig.Icon;
  const todayMin = data?.screen_time?.today_minutes ?? 0;
  const limitMin = data?.screen_time?.daily_limit_minutes ?? 90;
  const pct = Math.min(100, Math.round((todayMin / Math.max(1, limitMin)) * 100));

  return (
    <div className="min-h-screen bg-child-base text-ink-primary px-4 sm:px-8 py-8">
      <div className="max-w-5xl mx-auto space-y-7">
        {/* Top bar */}
        <header className="flex flex-wrap items-center justify-between gap-4">
          <SentinelLogo subtitle="Kid Safety Space" />
          <div className="flex flex-wrap items-center gap-3">
            {parentToken && childrenList.length > 1 && (
              <select
                aria-label="Select child profile"
                value={data?.child?.id || activeChildId || childrenList[0]?.id}
                onChange={async (e) => {
                  setLoading(true);
                  await enterChildSession(e.target.value);
                }}
                className="rounded-full bg-child-card border border-child-border px-3.5 py-2 text-xs text-ink-primary focus:outline-none"
              >
                {childrenList.map((c) => (
                  <option key={c.id} value={c.id}>
                    {c.name}
                  </option>
                ))}
              </select>
            )}
            <Link
              to="/parent"
              className="inline-flex items-center gap-2 rounded-full bg-child-card border border-child-border px-4 py-2 text-xs font-medium text-ink-secondary hover:text-ink-primary transition-colors"
            >
              <ArrowLeft className="w-3.5 h-3.5" strokeWidth={1.75} />
              <span>Back to Parent Console</span>
            </Link>
          </div>
        </header>

        {error && (
          <div className="rounded-2xl bg-status-offline/12 border border-status-offline/40 p-4 text-sm text-status-offline">
            {error}{' '}
            <Link to="/roles" className="underline font-medium">
              Go to role selection
            </Link>
          </div>
        )}

        {loading ? (
          <div className="rounded-2xl bg-child-card border border-child-border p-8 text-sm text-ink-secondary">
            Loading your safety space...
          </div>
        ) : data ? (
          <>
            {/* Big Protection Indicator + Greeting */}
            <section className="grid grid-cols-1 lg:grid-cols-12 gap-6 items-stretch">
              <div className="lg:col-span-7 rounded-2xl bg-child-card border border-child-border p-7 flex flex-col justify-between gap-4">
                <div className="space-y-2">
                  <span className="inline-flex items-center gap-1.5 rounded-pill bg-child-warm/15 border border-child-warm/40 px-3 py-1 text-xs font-medium text-child-warm">
                    <Sparkles className="w-3.5 h-3.5" strokeWidth={1.75} />
                    <span>{AGE_DISPLAY[data.child.age_group] || data.child.age_group}</span>
                  </span>
                  <h1 className="font-display text-3xl sm:text-4xl font-semibold text-ink-primary">
                    Hi {data.child.name}, here is your safety check.
                  </h1>
                  <p className="text-base text-ink-secondary leading-relaxed">
                    {data.disclosure_notice}
                  </p>
                </div>

                {/* Screen time friendly meter */}
                <div className="rounded-xl bg-child-raised border border-child-border p-4 space-y-2">
                  <div className="flex items-center justify-between text-sm">
                    <span className="inline-flex items-center gap-2 font-medium text-ink-primary">
                      <Clock className="w-4 h-4 text-child-warm" strokeWidth={1.75} />
                      Today&apos;s screen time
                    </span>
                    <span className="font-mono text-sm text-child-warm">
                      {todayMin} / {limitMin} min
                    </span>
                  </div>
                  <div className="h-3 w-full rounded-full bg-child-base overflow-hidden">
                    <div
                      className="h-full rounded-full bg-child-warm transition-all duration-500"
                      style={{ width: `${pct}%` }}
                    />
                  </div>
                  <p className="text-xs text-ink-secondary">
                    {data.screen_time.remaining_minutes} minutes left in today&apos;s plan.
                  </p>
                </div>
              </div>

              {/* Highly Visible 3-State Protection Indicator */}
              <div
                className={`lg:col-span-5 rounded-2xl border p-7 flex flex-col justify-between gap-5 ${indicatorConfig.bg}`}
              >
                <div className="flex items-center justify-between">
                  <span className="text-xs font-mono uppercase tracking-wider text-ink-secondary">
                    Protection Status
                  </span>
                  <Eye className="w-4 h-4 text-ink-secondary" strokeWidth={1.75} />
                </div>
                <div className="space-y-3">
                  <div className="w-16 h-16 rounded-2xl bg-child-base/70 flex items-center justify-center">
                    <IndicatorIcon className={`w-9 h-9 ${indicatorConfig.text}`} strokeWidth={1.85} />
                  </div>
                  <h2 className={`font-display text-3xl font-semibold ${indicatorConfig.text}`}>
                    {indicatorConfig.title}
                  </h2>
                  <p className="text-sm text-ink-primary leading-relaxed">
                    {indicatorConfig.note}
                  </p>
                </div>
                <div className="text-xs text-ink-secondary border-t border-child-border/60 pt-3">
                  Paired devices online: <span className="font-mono text-ink-primary">{data.health.connected_devices}</span>
                </div>
              </div>
            </section>

            {/* Safe Browsing Guidance + Blocked History */}
            <section className="grid grid-cols-1 lg:grid-cols-12 gap-6">
              <div className="lg:col-span-5 rounded-2xl bg-child-card border border-child-border p-6 space-y-4">
                <h2 className="font-display text-xl font-semibold text-ink-primary flex items-center gap-2">
                  <HeartHandshake className="w-5 h-5 text-child-warm" strokeWidth={1.75} />
                  <span>Friendly Safety Tips</span>
                </h2>
                <ul className="space-y-3">
                  {data.safety_tips.map((tip, idx) => (
                    <li
                      key={idx}
                      className="rounded-xl bg-child-raised border border-child-border p-3.5 text-sm text-ink-secondary leading-relaxed"
                    >
                      {tip}
                    </li>
                  ))}
                </ul>
              </div>

              <div className="lg:col-span-7 rounded-2xl bg-child-card border border-child-border p-6 space-y-5">
                <div>
                  <h2 className="font-display text-xl font-semibold text-ink-primary">
                    Paused Videos &amp; Recent Activity
                  </h2>
                  <p className="text-xs text-ink-secondary mt-1">
                    If SentinelKid pauses a video, you can ask your parent to take a look together.
                  </p>
                </div>

                {data.blocked_history.length > 0 && (
                  <div className="space-y-2.5">
                    <p className="text-xs font-medium uppercase tracking-wider text-child-warm">
                      Paused Videos
                    </p>
                    {data.blocked_history.map((item) => (
                      <div
                        key={item.id}
                        className="rounded-xl bg-child-raised border border-child-border p-4 space-y-1.5"
                      >
                        <p className="text-sm font-semibold text-ink-primary">{item.video_title}</p>
                        <p className="text-xs text-ink-secondary leading-relaxed">
                          {item.friendly_message}
                        </p>
                      </div>
                    ))}
                  </div>
                )}

                <div className="space-y-2">
                  <p className="text-xs font-medium uppercase tracking-wider text-ink-muted">
                    Recent Videos
                  </p>
                  {data.recent_activities.length === 0 ? (
                    <p className="text-sm text-ink-secondary py-3">
                      No videos watched yet today. Enjoy safe browsing!
                    </p>
                  ) : (
                    <ul className="space-y-2">
                      {data.recent_activities.slice(0, 6).map((act) => (
                        <li
                          key={act.id}
                          className="flex items-center justify-between gap-3 rounded-xl bg-child-raised border border-child-border px-4 py-3 text-sm"
                        >
                          <span className="text-ink-primary truncate">{act.video_title}</span>
                          <span className="text-xs font-mono text-ink-muted shrink-0 capitalize">
                            {act.action_taken}
                          </span>
                        </li>
                      ))}
                    </ul>
                  )}
                </div>
              </div>
            </section>
          </>
        ) : null}
      </div>
    </div>
  );
}
