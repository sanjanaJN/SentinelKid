import { useCallback, useEffect, useState } from 'react';
import {
  Area,
  AreaChart,
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import { Download, Sparkles } from 'lucide-react';
import AppShell from '../components/AppShell';
import { QuietShieldIllustration, SleepingSentinelIllustration } from '../components/EmptyIllustrations';
import { SkeletonCard } from '../components/SkeletonCard';
import { useAuth } from '../context/AuthContext';
import { apiRequest, getApiBase } from '../services/api';

const CHART_SERIES = [
  'var(--chart-1)',
  'var(--chart-2)',
  'var(--chart-3)',
  'var(--chart-4)',
  'var(--chart-5)',
];

const tooltipStyle = {
  backgroundColor: 'var(--chart-tooltip-bg)',
  borderColor: 'var(--chart-tooltip-border)',
  borderRadius: '10px',
  fontSize: '12px',
};

export default function AnalyticsPage() {
  const { parentToken, activeChildId } = useAuth();
  const [analytics, setAnalytics] = useState(null);
  const [loading, setLoading] = useState(true);
  const [downloadingPdf, setDownloadingPdf] = useState(false);
  const [error, setError] = useState('');

  const handleDownloadPdf = async () => {
    if (!parentToken) return;
    setDownloadingPdf(true);
    setError('');
    try {
      const q = activeChildId ? `?child_id=${encodeURIComponent(activeChildId)}` : '';
      const resp = await fetch(`${getApiBase()}/api/alerts/report/pdf${q}`, {
        headers: { Authorization: `Bearer ${parentToken}` },
      });
      if (!resp.ok) throw new Error('Could not generate the PDF safety report.');
      const blob = await resp.blob();
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = 'sentinelkid-safety-report.pdf';
      document.body.appendChild(a);
      a.click();
      a.remove();
      URL.revokeObjectURL(url);
    } catch (err) {
      setError(err.message);
    } finally {
      setDownloadingPdf(false);
    }
  };

  const loadAnalytics = useCallback(async () => {
    if (!parentToken) return;
    try {
      const q = activeChildId ? `?child_id=${encodeURIComponent(activeChildId)}` : '';
      const data = await apiRequest(`/api/alerts/analytics/summary${q}`, { token: parentToken });
      setAnalytics(data);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }, [parentToken, activeChildId]);

  useEffect(() => {
    loadAnalytics();
  }, [loadAnalytics]);

  const daily = analytics?.daily_summary;

  return (
    <AppShell
      title="Risk & Screen-Time Analytics"
      subtitle="All charts read directly from recorded database activity and safety detections."
      actions={
        <button
          type="button"
          disabled={downloadingPdf}
          onClick={handleDownloadPdf}
          className="inline-flex items-center gap-2 rounded-lg bg-accent hover:bg-accent-hover disabled:opacity-60 px-4 py-2 text-xs font-semibold text-bg-base transition-colors"
        >
          <Download className="w-3.5 h-3.5" strokeWidth={1.85} />
          <span>{downloadingPdf ? 'Generating PDF...' : 'Download PDF Safety Report'}</span>
        </button>
      }
    >
      {error && (
        <div className="rounded-panel bg-status-offline/12 border border-status-offline/40 px-4 py-3 text-sm text-status-offline">
          {error}
        </div>
      )}

      {loading ? (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-5">
          <SkeletonCard rows={5} />
          <SkeletonCard rows={5} />
        </div>
      ) : (
        <div className="space-y-6">
          {/* Smart Daily Safety Summary */}
          {daily && (
            <section className="rounded-panel bg-maroon-900/50 border border-maroon-700 p-6 grid grid-cols-1 lg:grid-cols-12 gap-6 items-center">
              <div className="lg:col-span-5 space-y-2">
                <span className="inline-flex items-center gap-1.5 text-xs font-mono uppercase tracking-wider text-violet-brand">
                  <Sparkles className="w-3.5 h-3.5" strokeWidth={1.75} />
                  Smart Daily Safety Summary ({daily.date})
                </span>
                <h2 className="font-display text-2xl font-semibold text-ink-primary">
                  {daily.videos_monitored} videos watched, {daily.alerts_detected} alerts today
                </h2>
                <p className="text-xs text-ink-secondary">
                  Most common category: <span className="text-ink-primary font-medium">{daily.top_category}</span> ·
                  Screen time: <span className="font-mono text-ink-primary">{daily.screen_time_minutes} min</span>
                </p>
              </div>
              <div className="lg:col-span-7 space-y-2">
                <p className="text-xs font-medium uppercase tracking-wider text-ink-muted">
                  Suggested parental actions
                </p>
                <ul className="space-y-2">
                  {daily.suggested_actions.map((action, idx) => (
                    <li
                      key={idx}
                      className="rounded-lg bg-bg-base/80 border border-border-subtle px-3.5 py-2.5 text-xs text-ink-primary"
                    >
                      {action}
                    </li>
                  ))}
                </ul>
              </div>
            </section>
          )}

          {/* Charts Grid */}
          <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
            {/* Weekly Videos vs Alerts */}
            <div className="lg:col-span-7 rounded-panel bg-bg-card border border-border-subtle p-6 space-y-4">
              <h3 className="font-display text-lg font-semibold text-ink-primary">
                7-Day Video Activity &amp; Alerts
              </h3>
              {!(analytics?.weekly_trends || []).some((d) => d.videos > 0 || d.alerts > 0) ? (
                <div className="h-64 flex flex-col items-center justify-center text-center space-y-2">
                  <SleepingSentinelIllustration className="w-20 h-20" />
                  <p className="text-sm font-medium text-ink-primary">No 7-day video activity yet</p>
                  <p className="text-xs text-ink-muted max-w-xs">
                    Once your child watches YouTube with the extension active, daily counts appear here.
                  </p>
                </div>
              ) : (
                <div className="h-64">
                  <ResponsiveContainer width="100%" height="100%">
                    <AreaChart data={analytics?.weekly_trends || []}>
                      <CartesianGrid stroke="var(--chart-grid)" strokeDasharray="3 3" />
                      <XAxis dataKey="day" stroke="var(--chart-axis)" fontSize={12} />
                      <YAxis stroke="var(--chart-axis)" fontSize={12} allowDecimals={false} />
                      <Tooltip contentStyle={tooltipStyle} />
                      <Area
                        type="monotone"
                        dataKey="videos"
                        name="Videos"
                        stroke="var(--chart-1)"
                        fill="var(--chart-1)"
                        fillOpacity={0.2}
                      />
                      <Area
                        type="monotone"
                        dataKey="alerts"
                        name="Alerts"
                        stroke="var(--chart-5)"
                        fill="var(--chart-5)"
                        fillOpacity={0.25}
                      />
                    </AreaChart>
                  </ResponsiveContainer>
                </div>
              )}
            </div>

            {/* Severity Distribution */}
            <div className="lg:col-span-5 rounded-panel bg-bg-card border border-border-subtle p-6 space-y-4">
              <h3 className="font-display text-lg font-semibold text-ink-primary">
                Severity Distribution
              </h3>
              {!analytics?.severity_distribution?.length ? (
                <div className="h-64 flex flex-col items-center justify-center text-center space-y-2">
                  <QuietShieldIllustration className="w-20 h-20" />
                  <p className="text-xs text-ink-muted">No severity detections recorded yet.</p>
                </div>
              ) : (
                <div className="h-64">
                  <ResponsiveContainer width="100%" height="100%">
                    <PieChart>
                      <Pie
                        data={analytics.severity_distribution}
                        dataKey="count"
                        nameKey="severity"
                        innerRadius={52}
                        outerRadius={86}
                        paddingAngle={3}
                      >
                        {analytics.severity_distribution.map((entry, index) => (
                          <Cell key={entry.severity} fill={CHART_SERIES[index % CHART_SERIES.length]} />
                        ))}
                      </Pie>
                      <Tooltip contentStyle={tooltipStyle} />
                    </PieChart>
                  </ResponsiveContainer>
                </div>
              )}
            </div>

            {/* Daily Screen Time */}
            <div className="lg:col-span-6 rounded-panel bg-bg-card border border-border-subtle p-6 space-y-4">
              <h3 className="font-display text-lg font-semibold text-ink-primary">
                Daily Screen Time (Minutes)
              </h3>
              <div className="h-60">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={analytics?.screen_time_by_day || []}>
                    <CartesianGrid stroke="var(--chart-grid)" strokeDasharray="3 3" />
                    <XAxis dataKey="day" stroke="var(--chart-axis)" fontSize={12} />
                    <YAxis stroke="var(--chart-axis)" fontSize={12} allowDecimals={false} />
                    <Tooltip contentStyle={tooltipStyle} />
                    <Bar dataKey="minutes" name="Minutes" fill="var(--chart-3)" radius={[6, 6, 0, 0]} />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </div>

            {/* Category Breakdown */}
            <div className="lg:col-span-6 rounded-panel bg-bg-card border border-border-subtle p-6 space-y-4">
              <h3 className="font-display text-lg font-semibold text-ink-primary">
                Category Breakdown
              </h3>
              {!analytics?.category_stats?.length ? (
                <div className="h-60 flex flex-col items-center justify-center text-center space-y-2">
                  <p className="text-sm font-medium text-ink-primary">No risk categories triggered</p>
                  <p className="text-xs text-ink-muted">
                    Categories appear here once detections or simulation checks are logged.
                  </p>
                </div>
              ) : (
                <div className="h-60">
                  <ResponsiveContainer width="100%" height="100%">
                    <BarChart data={analytics.category_stats} layout="vertical">
                      <CartesianGrid stroke="var(--chart-grid)" strokeDasharray="3 3" />
                      <XAxis type="number" stroke="var(--chart-axis)" fontSize={12} allowDecimals={false} />
                      <YAxis
                        type="category"
                        dataKey="category"
                        width={130}
                        stroke="var(--chart-axis)"
                        fontSize={11}
                      />
                      <Tooltip contentStyle={tooltipStyle} />
                      <Bar dataKey="count" name="Detections" fill="var(--chart-2)" radius={[0, 6, 6, 0]} />
                    </BarChart>
                  </ResponsiveContainer>
                </div>
              )}
            </div>
          </div>
        </div>
      )}
    </AppShell>
  );
}
