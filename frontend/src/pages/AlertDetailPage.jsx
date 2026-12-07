import { useCallback, useEffect, useState } from 'react';
import { Link, useParams } from 'react-router-dom';
import {
  ArrowLeft,
  Check,
  ExternalLink,
  MessageSquarePlus,
  ShieldAlert,
  Unlock,
} from 'lucide-react';
import AppShell from '../components/AppShell';
import { SkeletonCard } from '../components/SkeletonCard';
import { SeverityBadge } from '../components/StatusBadge';
import { useAuth } from '../context/AuthContext';
import { apiRequest } from '../services/api';

export default function AlertDetailPage() {
  const { alertId } = useParams();
  const { parentToken } = useAuth();
  const [detail, setDetail] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [verdict, setVerdict] = useState('correct');
  const [notes, setNotes] = useState('');
  const [saving, setSaving] = useState(false);

  const loadDetail = useCallback(async () => {
    if (!parentToken || !alertId) return;
    try {
      const data = await apiRequest(`/api/alerts/${alertId}`, { token: parentToken });
      setDetail(data);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }, [parentToken, alertId]);

  useEffect(() => {
    loadDetail();
  }, [loadDetail]);

  const handleReview = async () => {
    setSaving(true);
    try {
      await apiRequest(`/api/alerts/${alertId}/review`, { method: 'POST', token: parentToken });
      await loadDetail();
    } catch (err) {
      setError(err.message);
    } finally {
      setSaving(false);
    }
  };

  const handleRelease = async () => {
    setSaving(true);
    try {
      await apiRequest(`/api/alerts/${alertId}/release`, { method: 'POST', token: parentToken });
      await loadDetail();
    } catch (err) {
      setError(err.message);
    } finally {
      setSaving(false);
    }
  };

  const handleFeedback = async (e) => {
    e.preventDefault();
    setSaving(true);
    setError('');
    try {
      await apiRequest(`/api/alerts/${alertId}/feedback`, {
        method: 'POST',
        token: parentToken,
        body: { verdict, notes: notes.trim() || null },
      });
      setNotes('');
      await loadDetail();
    } catch (err) {
      setError(err.message);
    } finally {
      setSaving(false);
    }
  };

  const alert = detail?.alert;
  const detection = detail?.detection;

  return (
    <AppShell
      title="Incident Review"
      subtitle="Inspect detection evidence, release a paused video, or log evaluation feedback."
      actions={
        <Link
          to="/parent"
          className="inline-flex items-center gap-2 rounded-lg border border-border-subtle bg-bg-card px-3.5 py-2 text-xs font-medium text-ink-primary hover:bg-bg-raised"
        >
          <ArrowLeft className="w-3.5 h-3.5" strokeWidth={1.75} />
          <span>Back to Overview</span>
        </Link>
      }
    >
      {error && (
        <div className="rounded-panel bg-status-offline/12 border border-status-offline/40 px-4 py-3 text-sm text-status-offline">
          {error}
        </div>
      )}

      {loading ? (
        <SkeletonCard rows={6} />
      ) : alert ? (
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-6 items-start">
          <div className="lg:col-span-7 rounded-panel bg-bg-card border border-border-subtle p-6 space-y-5">
            <div className="flex flex-wrap items-center justify-between gap-3">
              <SeverityBadge severity={alert.severity} isSimulated={alert.is_simulated} />
              <span className="font-mono text-xs text-ink-muted">
                {new Date(alert.created_at).toLocaleString()}
              </span>
            </div>

            {alert.is_simulated && (
              <div className="rounded-lg border border-violet-brand/40 bg-violet-brand/10 px-4 py-2.5 text-xs text-ink-secondary">
                This incident is labelled <span className="font-mono text-violet-brand">SIMULATION</span>. It was generated for testing and is not an AI model prediction.
              </div>
            )}

            <div>
              <h2 className="font-display text-2xl font-semibold text-ink-primary">{alert.video_title}</h2>
              <a
                href={alert.video_url}
                target="_blank"
                rel="noreferrer"
                className="mt-1 inline-flex items-center gap-1.5 text-xs text-accent hover:text-accent-hover break-all"
              >
                <span>{alert.video_url}</span>
                <ExternalLink className="w-3 h-3 shrink-0" />
              </a>
            </div>

            <div className="rounded-xl bg-bg-raised border border-border-subtle p-4 space-y-2">
              <p className="text-xs font-medium uppercase tracking-wider text-ink-muted">
                Why SentinelKid flagged this video
              </p>
              <p className="text-sm text-ink-primary leading-relaxed">{alert.explanation}</p>
            </div>

            <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 text-xs">
              <div className="rounded-lg bg-bg-base border border-border-subtle p-3">
                <span className="text-ink-muted block">Child</span>
                <span className="font-medium text-ink-primary mt-1 block">{alert.child_name}</span>
              </div>
              <div className="rounded-lg bg-bg-base border border-border-subtle p-3">
                <span className="text-ink-muted block">Category</span>
                <span className="font-medium text-ink-primary mt-1 block capitalize">
                  {alert.category.replace(/_/g, ' ')}
                </span>
              </div>
              <div className="rounded-lg bg-bg-base border border-border-subtle p-3">
                <span className="text-ink-muted block">Confidence</span>
                <span className="font-mono font-medium text-ink-primary mt-1 block">
                  {Math.round(alert.confidence * 100)}%
                </span>
              </div>
              <div className="rounded-lg bg-bg-base border border-border-subtle p-3">
                <span className="text-ink-muted block">Risk Score</span>
                <span className="font-mono font-medium text-ink-primary mt-1 block">
                  {detection?.risk_score ?? '--'} / 100
                </span>
              </div>
            </div>

            <div className="flex flex-wrap items-center gap-3 pt-2 border-t border-border-subtle">
              {alert.is_blocked ? (
                <button
                  type="button"
                  disabled={saving}
                  onClick={handleRelease}
                  className="inline-flex items-center gap-2 rounded-lg bg-status-active px-4 py-2.5 text-sm font-semibold text-bg-base hover:opacity-90 disabled:opacity-60"
                >
                  <Unlock className="w-4 h-4" strokeWidth={1.8} />
                  <span>Release this video</span>
                </button>
              ) : (
                <span className="inline-flex items-center gap-1.5 text-xs text-status-active font-medium">
                  <ShieldAlert className="w-4 h-4" />
                  Block status: {alert.status}
                </span>
              )}

              {alert.status === 'unread' && (
                <button
                  type="button"
                  disabled={saving}
                  onClick={handleReview}
                  className="inline-flex items-center gap-2 rounded-lg border border-border-subtle bg-bg-raised px-4 py-2.5 text-sm font-medium text-ink-primary hover:bg-maroon-900"
                >
                  <Check className="w-4 h-4" strokeWidth={1.8} />
                  <span>Mark reviewed</span>
                </button>
              )}
            </div>
          </div>

          {/* False-Positive Feedback Panel */}
          <div className="lg:col-span-5 rounded-panel bg-bg-card border border-border-subtle p-6 space-y-4">
            <div>
              <h3 className="font-display text-xl font-semibold text-ink-primary flex items-center gap-2">
                <MessageSquarePlus className="w-5 h-5 text-violet-brand" strokeWidth={1.75} />
                <span>Parent Evaluation Feedback</span>
              </h3>
              <p className="text-xs text-ink-secondary mt-1">
                Feedback is stored for offline model evaluation. SentinelKid never auto-retrains models
                from unverified labels.
              </p>
            </div>

            <form onSubmit={handleFeedback} className="space-y-3">
              <div className="space-y-2">
                {[
                  { id: 'correct', label: 'Correct detection' },
                  { id: 'false_positive', label: 'False positive' },
                  { id: 'needs_review', label: 'Needs review' },
                ].map((opt) => (
                  <label
                    key={opt.id}
                    className={`flex items-center gap-2.5 rounded-lg border px-3.5 py-2.5 text-sm cursor-pointer ${
                      verdict === opt.id
                        ? 'border-accent bg-maroon-900/60 text-ink-primary'
                        : 'border-border-subtle bg-bg-base text-ink-secondary'
                    }`}
                  >
                    <input
                      type="radio"
                      name="verdict"
                      value={opt.id}
                      checked={verdict === opt.id}
                      onChange={(e) => setVerdict(e.target.value)}
                      className="accent-accent"
                    />
                    <span>{opt.label}</span>
                  </label>
                ))}
              </div>

              <textarea
                rows={3}
                value={notes}
                onChange={(e) => setNotes(e.target.value)}
                placeholder="Optional note (e.g., documentary clip, safe context)..."
                className="w-full rounded-lg bg-bg-base border border-border-subtle px-3 py-2 text-sm text-ink-primary placeholder:text-ink-muted focus:outline-none focus:border-accent"
              />

              <button
                type="submit"
                disabled={saving}
                className="w-full rounded-lg bg-accent hover:bg-accent-hover disabled:opacity-60 px-4 py-2.5 text-sm font-semibold text-bg-base"
              >
                {saving ? 'Saving...' : 'Submit evaluation'}
              </button>
            </form>

            {detail?.feedback?.length > 0 && (
              <div className="pt-3 border-t border-border-subtle space-y-2">
                <p className="text-xs font-medium uppercase tracking-wider text-ink-muted">
                  Recorded Feedback
                </p>
                {detail.feedback.map((f) => (
                  <div key={f.id} className="rounded-lg bg-bg-base border border-border-subtle p-3 text-xs space-y-1">
                    <div className="flex justify-between">
                      <span className="font-semibold text-ink-primary capitalize">
                        {f.verdict.replace(/_/g, ' ')}
                      </span>
                      <span className="font-mono text-ink-muted">
                        {new Date(f.created_at).toLocaleDateString()}
                      </span>
                    </div>
                    {f.notes && <p className="text-ink-secondary">{f.notes}</p>}
                  </div>
                ))}
              </div>
            )}
          </div>
        </div>
      ) : null}
    </AppShell>
  );
}
