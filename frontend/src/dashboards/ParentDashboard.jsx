import { useCallback, useEffect, useMemo, useState } from 'react';
import { Link } from 'react-router-dom';
import { motion, useReducedMotion } from 'framer-motion';
import {
  Bell,
  BellRing,
  CheckCircle2,
  Clock,
  ExternalLink,
  FlaskConical,
  Laptop,
  Plus,
  RefreshCw,
  ShieldAlert,
  Unlock,
  Volume2,
} from 'lucide-react';
import AppShell from '../components/AppShell';
import { QuietShieldIllustration, SleepingSentinelIllustration } from '../components/EmptyIllustrations';
import { SkeletonCard } from '../components/SkeletonCard';
import { ProtectionStatusPill, SeverityBadge } from '../components/StatusBadge';
import { useAuth } from '../context/AuthContext';
import { apiRequest } from '../services/api';
import { playSeverityAlertSound, requestBrowserNotificationPermission } from '../utils/soundAlerts';

export default function ParentDashboard() {
  const { parentToken, childrenList, activeChildId, liveAlerts, refreshParentData } = useAuth();
  const prefersReduced = useReducedMotion();

  const [overview, setOverview] = useState(null);
  const [health, setHealth] = useState(null);
  const [notifications, setNotifications] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  // Quick forms: add child + pair device + simulation test
  const [newChildName, setNewChildName] = useState('');
  const [newChildAge, setNewChildAge] = useState('7_10');
  const [pairingInfo, setPairingInfo] = useState(null);
  const [pairingBusy, setPairingBusy] = useState(false);
  const [simBusy, setSimBusy] = useState(false);
  const [analyzeUrl, setAnalyzeUrl] = useState('');
  const [analyzeBusy, setAnalyzeBusy] = useState(false);
  const [analyzeResult, setAnalyzeResult] = useState(null);
  const [notifPerm, setNotifPerm] = useState(() =>
    typeof window !== 'undefined' && 'Notification' in window ? Notification.permission : 'unsupported'
  );

  const loadDashboard = useCallback(async () => {
    if (!parentToken) return;
    setError('');
    try {
      const q = activeChildId ? `?child_id=${encodeURIComponent(activeChildId)}` : '';
      const [ov, hl, notifs] = await Promise.all([
        apiRequest(`/api/alerts/overview${q}`, { token: parentToken }),
        apiRequest(`/api/monitoring/health${q}`, { token: parentToken }),
        apiRequest('/api/alerts/notifications/history?limit=15', { token: parentToken }),
      ]);
      setOverview(ov);
      setHealth(hl);
      setNotifications(notifs);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }, [parentToken, activeChildId]);

  useEffect(() => {
    loadDashboard();
  }, [loadDashboard, liveAlerts.length]);

  const mergedAlerts = useMemo(() => {
    const base = overview?.recent_alerts || [];
    const byId = new Map();
    [...liveAlerts, ...base].forEach((item) => {
      if (!activeChildId || item.child_id === activeChildId) {
        if (!byId.has(item.id)) byId.set(item.id, item);
      }
    });
    return Array.from(byId.values()).slice(0, 8);
  }, [overview, liveAlerts, activeChildId]);

  const handleAddChild = async (e) => {
    e.preventDefault();
    if (!newChildName.trim()) return;
    try {
      await apiRequest('/api/children', {
        method: 'POST',
        token: parentToken,
        body: { name: newChildName.trim(), age_group: newChildAge },
      });
      setNewChildName('');
      await refreshParentData();
      await loadDashboard();
    } catch (err) {
      setError(err.message);
    }
  };

  const handleGeneratePairingCode = async () => {
    const targetChildId = activeChildId || childrenList[0]?.id;
    if (!targetChildId) {
      setError('Create a child profile first before pairing a Chrome extension.');
      return;
    }
    setPairingBusy(true);
    setError('');
    try {
      const res = await apiRequest('/api/devices/pairing-code', {
        method: 'POST',
        token: parentToken,
        body: { child_id: targetChildId, device_name: 'Chrome Browser' },
      });
      setPairingInfo(res);
    } catch (err) {
      setError(err.message);
    } finally {
      setPairingBusy(false);
    }
  };

  const handleReleaseVideo = async (alertId) => {
    try {
      await apiRequest(`/api/alerts/${alertId}/release`, {
        method: 'POST',
        token: parentToken,
      });
      await loadDashboard();
    } catch (err) {
      setError(err.message);
    }
  };

  const handleSimulateAlert = async (severity = 'CRITICAL') => {
    const targetChildId = activeChildId || childrenList[0]?.id;
    if (!targetChildId) {
      setError('Add a child profile first to run a simulated alert test.');
      return;
    }
    setSimBusy(true);
    setError('');
    try {
      await apiRequest('/api/alerts/simulate', {
        method: 'POST',
        token: parentToken,
        body: {
          child_id: targetChildId,
          category: 'physical_violence',
          severity,
          confidence: 0.86,
        },
      });
      await loadDashboard();
    } catch (err) {
      setError(err.message);
    } finally {
      setSimBusy(false);
    }
  };

  const handleEnableBrowserNotifs = async () => {
    const res = await requestBrowserNotificationPermission();
    setNotifPerm(res);
  };

  const handleAnalyzeUrl = async (e) => {
    e.preventDefault();
    const targetChildId = activeChildId || childrenList[0]?.id;
    if (!targetChildId || !analyzeUrl.trim()) return;
    setAnalyzeBusy(true);
    setAnalyzeResult(null);
    setError('');
    try {
      const res = await apiRequest('/api/monitoring/analyze-url', {
        method: 'POST',
        token: parentToken,
        body: { child_id: targetChildId, video_url: analyzeUrl.trim() },
      });
      setAnalyzeResult(res);
      setAnalyzeUrl('');
      await loadDashboard();
    } catch (err) {
      setError(err.message);
    } finally {
      setAnalyzeBusy(false);
    }
  };

  return (
    <AppShell
      title="Safety Overview"
      subtitle="Live monitoring across paired Chrome devices, recent videos, and parent alerts."
      actions={
        <>
          {health && (
            <ProtectionStatusPill state={health.protection_state} label={health.protection_label} />
          )}
          <button
            type="button"
            onClick={loadDashboard}
            className="inline-flex items-center gap-2 rounded-lg border border-border-subtle bg-bg-card hover:bg-bg-raised px-3.5 py-2 text-xs font-medium text-ink-primary transition-colors"
          >
            <RefreshCw className="w-3.5 h-3.5" strokeWidth={1.75} />
            <span>Refresh</span>
          </button>
        </>
      }
    >
      {error && (
        <div className="rounded-panel bg-status-offline/12 border border-status-offline/40 px-4 py-3 text-sm text-status-offline">
          {error}
        </div>
      )}

      {loading ? (
        <div className="grid grid-cols-1 md:grid-cols-3 gap-5">
          <SkeletonCard />
          <SkeletonCard />
          <SkeletonCard />
        </div>
      ) : (
        <>
          {/* Asymmetric Stat Band: 1 Hero metric + 4 compact counters */}
          <section className="grid grid-cols-1 lg:grid-cols-12 gap-5">
            <motion.div
              initial={prefersReduced ? false : { opacity: 0, y: 10 }}
              animate={{ opacity: 1, y: 0 }}
              className="lg:col-span-4 rounded-panel bg-maroon-900/60 border border-maroon-700 p-6 flex flex-col justify-between"
            >
              <div className="flex items-center justify-between">
                <span className="text-xs font-mono uppercase tracking-wider text-ink-secondary">
                  Videos Monitored
                </span>
                <Clock className="w-4 h-4 text-accent" strokeWidth={1.75} />
              </div>
              <div className="py-4">
                <p className="font-display text-5xl font-semibold text-ink-primary">
                  {overview?.total_videos_monitored ?? 0}
                </p>
                <p className="text-xs text-ink-secondary mt-2">
                  {overview?.today_screen_time_minutes ?? 0} minutes watched today
                </p>
              </div>
              <div className="text-xs text-ink-muted border-t border-maroon-700/70 pt-3">
                Total alerts logged: <span className="text-ink-primary font-mono">{overview?.total_alerts ?? 0}</span>
              </div>
            </motion.div>

            <div className="lg:col-span-8 grid grid-cols-2 sm:grid-cols-3 gap-4">
              <div className="rounded-panel bg-bg-card border border-border-subtle p-5 flex flex-col justify-between">
                <span className="text-xs text-ink-muted">High Risk</span>
                <p className="font-display text-3xl font-semibold text-risk-high mt-2">
                  {overview?.high_risk_count ?? 0}
                </p>
                <span className="text-[11px] text-ink-secondary mt-2">Policy pause triggers</span>
              </div>

              <div className="rounded-panel bg-bg-card border border-border-subtle p-5 flex flex-col justify-between">
                <span className="text-xs text-ink-muted">Critical</span>
                <p className="font-display text-3xl font-semibold text-risk-critical mt-2">
                  {overview?.critical_count ?? 0}
                </p>
                <span className="text-[11px] text-ink-secondary mt-2">Immediate block</span>
              </div>

              <div className="rounded-panel bg-bg-card border border-border-subtle p-5 flex flex-col justify-between">
                <span className="text-xs text-ink-muted">Extreme</span>
                <p className="font-display text-3xl font-semibold text-accent mt-2">
                  {overview?.extreme_count ?? 0}
                </p>
                <span className="text-[11px] text-ink-secondary mt-2">Emergency priority</span>
              </div>

              {/* Service Health Mini-Grid */}
              {health?.services?.slice(0, 3).map((svc) => (
                <div
                  key={svc.name}
                  className="rounded-panel bg-bg-card border border-border-subtle p-4 flex flex-col justify-between gap-2"
                >
                  <div className="flex items-center justify-between gap-2">
                    <span className="text-xs font-medium text-ink-primary">{svc.name}</span>
                    <span
                      className={`h-2.5 w-2.5 rounded-full shrink-0 ${
                        svc.status === 'active'
                          ? 'bg-status-active'
                          : svc.status === 'limited'
                          ? 'bg-status-limited'
                          : 'bg-status-offline'
                      }`}
                    />
                  </div>
                  <p className="text-[11px] text-ink-secondary leading-snug">{svc.detail}</p>
                </div>
              ))}
            </div>
          </section>

          {/* Main Asymmetric Grid: Live Alert Feed (Glass #2) + Device Pairing & Quick Controls */}
          <section className="grid grid-cols-1 lg:grid-cols-12 gap-6 items-start">
            {/* Live Alert Feed */}
            <div className="lg:col-span-7 glass-surface rounded-panel p-6 space-y-5">
              <div className="flex flex-wrap items-center justify-between gap-3">
                <div>
                  <h2 className="font-display text-xl font-semibold text-ink-primary flex items-center gap-2">
                    <BellRing className="w-5 h-5 text-accent" strokeWidth={1.75} />
                    <span>Real-Time Safety Alerts</span>
                  </h2>
                  <p className="text-xs text-ink-secondary mt-0.5">
                    Updates arrive immediately over WebSocket without refreshing.
                  </p>
                </div>

                <div className="flex flex-wrap items-center gap-2">
                  {notifPerm !== 'granted' && notifPerm !== 'unsupported' && (
                    <button
                      type="button"
                      onClick={handleEnableBrowserNotifs}
                      className="rounded-lg border border-border-subtle bg-bg-base px-2.5 py-1.5 text-xs text-ink-secondary hover:text-ink-primary"
                    >
                      Enable desktop alerts
                    </button>
                  )}
                  <button
                    type="button"
                    onClick={() => playSeverityAlertSound('high')}
                    title="Test High alert sound"
                    className="inline-flex items-center gap-1 rounded-lg border border-border-subtle bg-bg-base px-2.5 py-1.5 text-[11px] text-risk-high hover:bg-bg-card"
                  >
                    <Volume2 className="w-3 h-3" /> High
                  </button>
                  <button
                    type="button"
                    onClick={() => playSeverityAlertSound('critical')}
                    title="Test Critical alert sound"
                    className="inline-flex items-center gap-1 rounded-lg border border-border-subtle bg-bg-base px-2.5 py-1.5 text-[11px] text-risk-critical hover:bg-bg-card"
                  >
                    <Volume2 className="w-3 h-3" /> Critical
                  </button>
                  <button
                    type="button"
                    onClick={() => playSeverityAlertSound('extreme')}
                    title="Test Extreme alert sound"
                    className="inline-flex items-center gap-1 rounded-lg border border-border-subtle bg-bg-base px-2.5 py-1.5 text-[11px] text-accent hover:bg-bg-card"
                  >
                    <Volume2 className="w-3 h-3" /> Extreme
                  </button>
                </div>
              </div>

              {mergedAlerts.length === 0 ? (
                <div className="py-8 flex flex-col items-center text-center space-y-3">
                  <QuietShieldIllustration className="w-24 h-24" />
                  <p className="text-sm font-medium text-ink-primary">No alerts yet. That&apos;s good news.</p>
                  <p className="text-xs text-ink-muted max-w-sm">
                    When SentinelKid pauses or flags a video, the incident explanation, confidence score,
                    and release button appear here right away.
                  </p>
                </div>
              ) : (
                <div className="space-y-3">
                  {mergedAlerts.map((alert) => (
                    <div
                      key={alert.id}
                      className="rounded-xl bg-bg-base/85 border border-border-subtle p-4 space-y-2.5 hover:border-maroon-500/70 transition-colors"
                    >
                      <div className="flex flex-wrap items-center justify-between gap-2">
                        <div className="flex items-center gap-2">
                          <SeverityBadge severity={alert.severity} isSimulated={alert.is_simulated} />
                          <span className="text-xs font-medium text-ink-secondary">
                            {alert.child_name || 'Child'}
                          </span>
                        </div>
                        <span className="text-[11px] font-mono text-ink-muted">
                          {new Date(alert.created_at).toLocaleString()}
                        </span>
                      </div>

                      <div className="flex items-start justify-between gap-3">
                        <div className="min-w-0">
                          <p className="text-sm font-semibold text-ink-primary truncate">
                            {alert.video_title}
                          </p>
                          <p className="text-xs text-ink-secondary mt-1">{alert.explanation}</p>
                        </div>
                        <span className="shrink-0 rounded-md bg-bg-card border border-border-subtle px-2 py-1 text-[11px] font-mono text-ink-secondary">
                          {Math.round((alert.confidence || 0) * 100)}% conf
                        </span>
                      </div>

                      <div className="flex flex-wrap items-center justify-between gap-2 pt-2 border-t border-border-subtle/70 text-xs">
                        <span className="text-ink-muted">
                          Category: <span className="text-ink-secondary">{alert.category.replace(/_/g, ' ')}</span> · Action:{' '}
                          <span className="text-ink-primary">{alert.action_taken}</span>
                        </span>
                        <div className="flex items-center gap-2">
                          {alert.is_blocked && (
                            <button
                              type="button"
                              onClick={() => handleReleaseVideo(alert.id)}
                              className="inline-flex items-center gap-1 rounded-md bg-status-active/15 border border-status-active/40 px-2.5 py-1 text-xs font-medium text-status-active hover:bg-status-active/25"
                            >
                              <Unlock className="w-3 h-3" strokeWidth={1.75} />
                              <span>Release this video</span>
                            </button>
                          )}
                          <Link
                            to={`/parent/alerts/${alert.id}`}
                            className="inline-flex items-center gap-1 rounded-md border border-border-subtle bg-bg-card px-2.5 py-1 text-xs text-ink-primary hover:border-accent"
                          >
                            <span>Inspect</span>
                            <ExternalLink className="w-3 h-3" strokeWidth={1.75} />
                          </Link>
                        </div>
                      </div>
                    </div>
                  ))}
                </div>
              )}

              {/* Explicitly labelled SIMULATION test trigger */}
              <div className="rounded-xl border border-violet-brand/35 bg-violet-brand/10 p-4 flex flex-col sm:flex-row sm:items-center justify-between gap-3">
                <div className="space-y-0.5">
                  <p className="text-xs font-semibold text-ink-primary flex items-center gap-1.5">
                    <FlaskConical className="w-3.5 h-3.5 text-violet-brand" strokeWidth={1.75} />
                    <span>SIMULATION: Test WebSocket &amp; Blocking Flow</span>
                  </p>
                  <p className="text-[11px] text-ink-secondary">
                    Sends a clearly labelled synthetic alert. Never presented as real AI output.
                  </p>
                </div>
                <button
                  type="button"
                  disabled={simBusy}
                  onClick={() => handleSimulateAlert('CRITICAL')}
                  className="shrink-0 rounded-lg bg-violet-brand/25 hover:bg-violet-brand/35 border border-violet-brand/50 px-3 py-1.5 text-xs font-semibold text-ink-primary disabled:opacity-50"
                >
                  {simBusy ? 'Sending...' : 'Trigger SIMULATION alert'}
                </button>
              </div>
            </div>

            {/* Right Column: Pair Chrome Extension + Add Child + Notification History */}
            <div className="lg:col-span-5 space-y-5">
              {/* Pair Extension Card */}
              <div className="rounded-panel bg-bg-card border border-border-subtle p-5 space-y-4">
                <div className="flex items-start justify-between gap-3">
                  <div>
                    <h3 className="font-display text-lg font-semibold text-ink-primary flex items-center gap-2">
                      <Laptop className="w-4 h-4 text-accent" strokeWidth={1.75} />
                      <span>Chrome Extension Pairing</span>
                    </h3>
                    <p className="text-xs text-ink-secondary mt-1">
                      Generate a one-time 6-character code and paste it into the SentinelKid extension Options page.
                    </p>
                  </div>
                </div>

                {pairingInfo ? (
                  <div className="rounded-xl bg-maroon-900/60 border border-maroon-500/60 p-4 space-y-2">
                    <p className="text-[11px] uppercase tracking-wider text-ink-secondary font-medium">
                      One-time pairing code (expires in 15 min)
                    </p>
                    <p className="font-mono text-2xl font-semibold tracking-[0.22em] text-ink-primary">
                      {pairingInfo.pairing_code}
                    </p>
                    <p className="text-xs text-ink-muted">
                      Device: {pairingInfo.device_name}
                    </p>
                  </div>
                ) : null}

                <button
                  type="button"
                  disabled={pairingBusy}
                  onClick={handleGeneratePairingCode}
                  className="w-full rounded-lg bg-accent hover:bg-accent-hover disabled:opacity-60 px-4 py-2.5 text-sm font-semibold text-bg-base transition-colors"
                >
                  {pairingBusy ? 'Generating code...' : 'Pair a device'}
                </button>
              </div>

              {/* Live AI URL Screening Card (Real Models, NOT Simulation) */}
              <div className="rounded-panel bg-bg-card border border-border-subtle p-5 space-y-3">
                <div>
                  <h3 className="font-display text-lg font-semibold text-ink-primary">
                    Screen a YouTube URL (Live AI)
                  </h3>
                  <p className="text-xs text-ink-secondary mt-0.5">
                    Downloads a temporary 360p clip, runs CLIP, NSFW, Whisper, and NLP risk scoring, then deletes the clip.
                  </p>
                </div>
                <form onSubmit={handleAnalyzeUrl} className="flex flex-col sm:flex-row gap-2">
                  <input
                    type="url"
                    required
                    value={analyzeUrl}
                    onChange={(e) => setAnalyzeUrl(e.target.value)}
                    placeholder="https://www.youtube.com/watch?v=..."
                    className="flex-1 rounded-lg bg-bg-base border border-border-subtle px-3 py-2 text-xs text-ink-primary placeholder:text-ink-muted focus:outline-none focus:border-accent"
                  />
                  <button
                    type="submit"
                    disabled={analyzeBusy}
                    className="rounded-lg bg-maroon-700 hover:bg-maroon-500 disabled:opacity-60 px-3.5 py-2 text-xs font-semibold text-ink-primary shrink-0"
                  >
                    {analyzeBusy ? 'Analyzing...' : 'Run AI check'}
                  </button>
                </form>
                {analyzeResult && (
                  <div className="rounded-lg bg-bg-base border border-border-subtle p-3 text-xs space-y-1">
                    <div className="flex items-center justify-between">
                      <span className="font-semibold text-ink-primary">
                        Result: {analyzeResult.severity || analyzeResult.analysis_status}
                      </span>
                      {analyzeResult.risk_score !== undefined && (
                        <span className="font-mono text-ink-muted">
                          Score {analyzeResult.risk_score}/100
                        </span>
                      )}
                    </div>
                    <p className="text-ink-secondary">
                      {analyzeResult.explanation || analyzeResult.message}
                    </p>
                  </div>
                )}
              </div>

              {/* Quick Add Child Profile */}
              <div className="rounded-panel bg-bg-card border border-border-subtle p-5 space-y-3">
                <h3 className="font-display text-lg font-semibold text-ink-primary">Add child profile</h3>
                <form onSubmit={handleAddChild} className="flex flex-col sm:flex-row gap-2.5">
                  <input
                    type="text"
                    required
                    value={newChildName}
                    onChange={(e) => setNewChildName(e.target.value)}
                    placeholder="Child name"
                    className="flex-1 rounded-lg bg-bg-base border border-border-subtle px-3 py-2 text-sm text-ink-primary placeholder:text-ink-muted focus:outline-none focus:border-accent"
                  />
                  <select
                    value={newChildAge}
                    onChange={(e) => setNewChildAge(e.target.value)}
                    className="rounded-lg bg-bg-base border border-border-subtle px-3 py-2 text-sm text-ink-primary focus:outline-none focus:border-accent"
                  >
                    <option value="under_7">Under 7</option>
                    <option value="7_10">7-10</option>
                    <option value="11_13">11-13</option>
                    <option value="14_16">14-16</option>
                    <option value="17_plus">17+</option>
                  </select>
                  <button
                    type="submit"
                    className="inline-flex items-center justify-center gap-1 rounded-lg border border-border-subtle bg-bg-raised hover:bg-maroon-900 px-3.5 py-2 text-sm font-medium text-ink-primary"
                  >
                    <Plus className="w-4 h-4" strokeWidth={1.75} />
                    <span>Add</span>
                  </button>
                </form>
              </div>

              {/* Notification History */}
              <div className="rounded-panel bg-bg-card border border-border-subtle p-5 space-y-3">
                <div className="flex items-center justify-between">
                  <h3 className="font-display text-lg font-semibold text-ink-primary flex items-center gap-2">
                    <Bell className="w-4 h-4 text-ink-secondary" strokeWidth={1.75} />
                    <span>Notification History</span>
                  </h3>
                  <span className="text-xs font-mono text-ink-muted">{notifications.length}</span>
                </div>
                {notifications.length === 0 ? (
                  <p className="text-xs text-ink-muted py-2">No notifications recorded yet.</p>
                ) : (
                  <ul className="space-y-2 max-h-60 overflow-y-auto pr-1">
                    {notifications.map((n) => (
                      <li
                        key={n.id}
                        className="rounded-lg bg-bg-base border border-border-subtle px-3 py-2.5 text-xs space-y-1"
                      >
                        <div className="flex items-center justify-between gap-2">
                          <span className="font-medium text-ink-primary truncate">{n.title}</span>
                          <span className="font-mono text-[10px] text-ink-muted shrink-0">
                            {new Date(n.created_at).toLocaleTimeString()}
                          </span>
                        </div>
                        <p className="text-ink-secondary">{n.message}</p>
                      </li>
                    ))}
                  </ul>
                )}
              </div>
            </div>
          </section>

          {/* Recent Monitored Videos Table */}
          <section className="rounded-panel bg-bg-card border border-border-subtle p-6 space-y-4">
            <div className="flex items-center justify-between">
              <h2 className="font-display text-xl font-semibold text-ink-primary">
                Recent Child Video Activity
              </h2>
              <Link to="/parent/analytics" className="text-xs text-accent hover:text-accent-hover font-medium">
                View analytics
              </Link>
            </div>

            {!overview?.recent_activities?.length ? (
              <div className="py-6 flex flex-col items-center text-center space-y-2">
                <SleepingSentinelIllustration className="w-24 h-24" />
                <p className="text-sm font-medium text-ink-primary">No YouTube activity logged yet</p>
                <p className="text-xs text-ink-muted max-w-md">
                  Pair the SentinelKid Chrome extension and play a YouTube video to see real activity
                  entries appear here.
                </p>
              </div>
            ) : (
              <div className="overflow-x-auto">
                <table className="w-full text-left text-sm">
                  <thead className="border-b border-border-subtle text-xs text-ink-muted uppercase">
                    <tr>
                      <th className="py-2.5 pr-4">Video</th>
                      <th className="py-2.5 pr-4">Child</th>
                      <th className="py-2.5 pr-4">Platform</th>
                      <th className="py-2.5 pr-4">Risk</th>
                      <th className="py-2.5 pr-4">Action</th>
                      <th className="py-2.5">Time</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-border-subtle/70 text-xs">
                    {overview.recent_activities.map((act) => (
                      <tr key={act.id} className="hover:bg-bg-raised/60">
                        <td className="py-3 pr-4 max-w-xs">
                          <a
                            href={act.video_url}
                            target="_blank"
                            rel="noreferrer"
                            className="font-medium text-ink-primary hover:text-accent line-clamp-1"
                          >
                            {act.video_title}
                          </a>
                        </td>
                        <td className="py-3 pr-4 text-ink-secondary">{act.child_name}</td>
                        <td className="py-3 pr-4 capitalize text-ink-secondary">{act.platform}</td>
                        <td className="py-3 pr-4">
                          <SeverityBadge severity={act.risk_level} isSimulated={act.is_simulated} />
                        </td>
                        <td className="py-3 pr-4 text-ink-secondary capitalize">
                          <span className="inline-flex items-center gap-1">
                            {act.action_taken === 'released' && (
                              <CheckCircle2 className="w-3.5 h-3.5 text-status-active" />
                            )}
                            {act.action_taken === 'blocked' && (
                              <ShieldAlert className="w-3.5 h-3.5 text-risk-critical" />
                            )}
                            {act.action_taken}
                          </span>
                        </td>
                        <td className="py-3 font-mono text-ink-muted">
                          {new Date(act.started_at).toLocaleTimeString()}
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </section>
        </>
      )}
    </AppShell>
  );
}
