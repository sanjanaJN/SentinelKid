import { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { AlertCircle, ArrowRight, KeyRound } from 'lucide-react';
import SentinelLogo from '../components/SentinelLogo';
import { useAuth } from '../context/AuthContext';

export default function LoginPage() {
  const { login } = useAuth();
  const navigate = useNavigate();
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const [submitting, setSubmitting] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    setSubmitting(true);
    try {
      await login(email, password);
      navigate('/roles');
    } catch (err) {
      setError(err.message);
    } finally {
      setSubmitting(false);
    }
  };

  const fillDemo = () => {
    setEmail('demo@sentinelkid.org');
    setPassword('DemoUser!2026');
  };

  return (
    <div className="min-h-screen bg-bg-base text-ink-primary flex items-center justify-center px-4 py-12 hero-wash">
      <div className="w-full max-w-md space-y-6">
        <div className="flex justify-center">
          <Link to="/">
            <SentinelLogo />
          </Link>
        </div>

        <div className="rounded-2xl bg-bg-card border border-border-subtle p-7 shadow-card space-y-5">
          <div>
            <h1 className="font-display text-2xl font-semibold text-ink-primary">Sign in to SentinelKid</h1>
            <p className="text-sm text-ink-secondary mt-1">
              Use your parent account to manage profiles, devices, and safety alerts.
            </p>
          </div>

          {error && (
            <div className="rounded-lg bg-status-offline/12 border border-status-offline/40 px-3.5 py-2.5 text-sm text-status-offline flex items-start gap-2">
              <AlertCircle className="w-4 h-4 shrink-0 mt-0.5" strokeWidth={1.75} />
              <span>{error}</span>
            </div>
          )}

          <form onSubmit={handleSubmit} className="space-y-4">
            <div>
              <label htmlFor="login-email" className="block text-xs font-medium text-ink-secondary mb-1.5">
                Parent email
              </label>
              <input
                id="login-email"
                type="email"
                required
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                placeholder="parent@family.example"
                className="w-full rounded-lg bg-bg-base border border-border-subtle px-3.5 py-2.5 text-sm text-ink-primary placeholder:text-ink-muted focus:outline-none focus:border-accent"
              />
            </div>

            <div>
              <label htmlFor="login-password" className="block text-xs font-medium text-ink-secondary mb-1.5">
                Password
              </label>
              <input
                id="login-password"
                type="password"
                required
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                placeholder="Enter your password"
                className="w-full rounded-lg bg-bg-base border border-border-subtle px-3.5 py-2.5 text-sm text-ink-primary placeholder:text-ink-muted focus:outline-none focus:border-accent"
              />
            </div>

            <button
              type="submit"
              disabled={submitting}
              className="w-full inline-flex items-center justify-center gap-2 rounded-lg bg-accent hover:bg-accent-hover disabled:opacity-60 px-4 py-2.5 text-sm font-semibold text-bg-base transition-colors"
            >
              <span>{submitting ? 'Signing in...' : 'Sign in'}</span>
              <ArrowRight className="w-4 h-4" strokeWidth={2} />
            </button>
          </form>

          <div className="pt-3 border-t border-border-subtle space-y-2.5">
            <button
              type="button"
              onClick={fillDemo}
              className="w-full inline-flex items-center justify-center gap-2 rounded-lg border border-violet-brand/40 bg-violet-brand/10 hover:bg-violet-brand/20 px-3.5 py-2 text-xs font-medium text-violet-brand transition-colors"
            >
              <KeyRound className="w-3.5 h-3.5" strokeWidth={1.75} />
              <span>Fill DEMO ACCOUNT credentials</span>
            </button>
            <p className="text-center text-xs text-ink-secondary">
              New to SentinelKid?{' '}
              <Link to="/register" className="text-accent hover:text-accent-hover font-medium">
                Create a parent account
              </Link>
            </p>
          </div>
        </div>
      </div>
    </div>
  );
}
