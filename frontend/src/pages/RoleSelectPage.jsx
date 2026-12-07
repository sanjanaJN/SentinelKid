import { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { ArrowRight, ShieldCheck, Smile, UserCheck } from 'lucide-react';
import SentinelLogo from '../components/SentinelLogo';
import { useAuth } from '../context/AuthContext';

const AGE_LABELS = {
  under_7: 'Under 7',
  '7_10': 'Ages 7 to 10',
  '11_13': 'Ages 11 to 13',
  '14_16': 'Ages 14 to 16',
  '17_plus': 'Ages 17+',
};

export default function RoleSelectPage() {
  const { parent, childrenList, enterChildSession } = useAuth();
  const navigate = useNavigate();
  const [busyChildId, setBusyChildId] = useState('');
  const [error, setError] = useState('');

  const handleOpenChild = async (childId) => {
    setError('');
    setBusyChildId(childId);
    try {
      await enterChildSession(childId);
      navigate('/child');
    } catch (err) {
      setError(err.message);
    } finally {
      setBusyChildId('');
    }
  };

  return (
    <div className="min-h-screen bg-bg-base text-ink-primary px-4 py-12 hero-wash">
      <div className="max-w-4xl mx-auto space-y-10">
        <div className="flex items-center justify-between">
          <Link to="/">
            <SentinelLogo />
          </Link>
          <span className="text-xs text-ink-muted">Signed in as {parent?.full_name}</span>
        </div>

        <div className="space-y-2">
          <h1 className="font-display text-3xl sm:text-4xl font-semibold text-ink-primary">
            Choose a dashboard view
          </h1>
          <p className="text-sm text-ink-secondary">
            Open the Parent Console to configure rules and review alerts, or preview a child&apos;s calm safety view.
          </p>
        </div>

        {error && (
          <div className="rounded-lg bg-status-offline/12 border border-status-offline/40 p-3 text-sm text-status-offline">
            {error}
          </div>
        )}

        <div className="grid grid-cols-1 md:grid-cols-12 gap-6">
          {/* Parent Card */}
          <div className="md:col-span-5 rounded-2xl bg-maroon-900/70 border border-maroon-500/60 p-6 flex flex-col justify-between gap-6">
            <div className="space-y-3">
              <div className="w-11 h-11 rounded-xl bg-bg-base/80 border border-maroon-500/50 flex items-center justify-center">
                <UserCheck className="w-5 h-5 text-accent" strokeWidth={1.75} />
              </div>
              <h2 className="font-display text-2xl font-semibold text-ink-primary">Parent Console</h2>
              <p className="text-sm text-ink-secondary leading-relaxed">
                Monitor live video activity, review alerts, generate device pairing codes, and release paused videos.
              </p>
            </div>
            <Link
              to="/parent"
              className="inline-flex items-center justify-center gap-2 rounded-lg bg-accent hover:bg-accent-hover px-4 py-2.5 text-sm font-semibold text-bg-base transition-colors"
            >
              <span>Enter Parent Dashboard</span>
              <ArrowRight className="w-4 h-4" strokeWidth={2} />
            </Link>
          </div>

          {/* Child Profiles */}
          <div className="md:col-span-7 rounded-2xl bg-bg-card border border-border-subtle p-6 space-y-4">
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-2.5">
                <Smile className="w-5 h-5 text-child-warm" strokeWidth={1.75} />
                <h2 className="font-display text-xl font-semibold text-ink-primary">Child Dashboards</h2>
              </div>
              <Link to="/parent" className="text-xs text-accent hover:text-accent-hover font-medium">
                Manage profiles
              </Link>
            </div>

            {childrenList.length === 0 ? (
              <div className="rounded-xl bg-bg-raised border border-border-subtle p-5 text-sm text-ink-secondary">
                No child profiles yet. Open the Parent Console to add your first child profile.
              </div>
            ) : (
              <div className="space-y-3">
                {childrenList.map((child) => (
                  <div
                    key={child.id}
                    className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 rounded-xl bg-child-card border border-child-border p-4"
                  >
                    <div>
                      <p className="font-semibold text-ink-primary flex items-center gap-2">
                        <span>{child.name}</span>
                        <span className="inline-flex items-center gap-1 text-[11px] font-normal text-child-warm bg-child-warm/12 px-2 py-0.5 rounded-pill">
                          <ShieldCheck className="w-3 h-3" strokeWidth={1.75} />
                          {AGE_LABELS[child.age_group] || child.age_group}
                        </span>
                      </p>
                      <p className="text-xs text-ink-secondary mt-0.5">
                        Friendly screen-time and protection status view
                      </p>
                    </div>
                    <button
                      type="button"
                      disabled={busyChildId === child.id}
                      onClick={() => handleOpenChild(child.id)}
                      className="rounded-lg bg-child-warm hover:opacity-90 disabled:opacity-60 px-4 py-2 text-xs font-semibold text-bg-base transition-opacity shrink-0"
                    >
                      {busyChildId === child.id ? 'Opening...' : 'Open Child View'}
                    </button>
                  </div>
                ))}
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
