import { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { AlertCircle, ArrowRight } from 'lucide-react';
import SentinelLogo from '../components/SentinelLogo';
import { useAuth } from '../context/AuthContext';

export default function RegisterPage() {
  const { register } = useAuth();
  const navigate = useNavigate();
  const [fullName, setFullName] = useState('');
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [consentAccepted, setConsentAccepted] = useState(false);
  const [error, setError] = useState('');
  const [submitting, setSubmitting] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    if (!consentAccepted) {
      setError('Accept the monitoring disclosure and privacy notice to continue.');
      return;
    }
    setSubmitting(true);
    try {
      await register({
        full_name: fullName,
        email,
        password,
        consent_accepted: consentAccepted,
      });
      navigate('/roles');
    } catch (err) {
      setError(err.message);
    } finally {
      setSubmitting(false);
    }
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
            <h1 className="font-display text-2xl font-semibold text-ink-primary">Create parent account</h1>
            <p className="text-sm text-ink-secondary mt-1">
              Add child profiles, configure age sensitivity, and pair a browser extension.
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
              <label htmlFor="reg-name" className="block text-xs font-medium text-ink-secondary mb-1.5">
                Parent full name
              </label>
              <input
                id="reg-name"
                type="text"
                required
                minLength={2}
                value={fullName}
                onChange={(e) => setFullName(e.target.value)}
                placeholder="Maya Sharma"
                className="w-full rounded-lg bg-bg-base border border-border-subtle px-3.5 py-2.5 text-sm text-ink-primary placeholder:text-ink-muted focus:outline-none focus:border-accent"
              />
            </div>

            <div>
              <label htmlFor="reg-email" className="block text-xs font-medium text-ink-secondary mb-1.5">
                Email address
              </label>
              <input
                id="reg-email"
                type="email"
                required
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                placeholder="maya@family.example"
                className="w-full rounded-lg bg-bg-base border border-border-subtle px-3.5 py-2.5 text-sm text-ink-primary placeholder:text-ink-muted focus:outline-none focus:border-accent"
              />
            </div>

            <div>
              <label htmlFor="reg-password" className="block text-xs font-medium text-ink-secondary mb-1.5">
                Password (at least 8 characters)
              </label>
              <input
                id="reg-password"
                type="password"
                required
                minLength={8}
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                placeholder="Choose a strong password"
                className="w-full rounded-lg bg-bg-base border border-border-subtle px-3.5 py-2.5 text-sm text-ink-primary placeholder:text-ink-muted focus:outline-none focus:border-accent"
              />
            </div>

            <label className="flex items-start gap-2.5 rounded-lg bg-bg-raised border border-border-subtle p-3 text-xs text-ink-secondary cursor-pointer">
              <input
                type="checkbox"
                checked={consentAccepted}
                onChange={(e) => setConsentAccepted(e.target.checked)}
                className="mt-0.5 rounded border-border-subtle accent-accent"
              />
              <span>
                I understand SentinelKid discloses monitoring clearly to my child, does not store raw
                video or audio clips after analysis, and requires pairing permission on the child&apos;s browser.
              </span>
            </label>

            <button
              type="submit"
              disabled={submitting}
              className="w-full inline-flex items-center justify-center gap-2 rounded-lg bg-accent hover:bg-accent-hover disabled:opacity-60 px-4 py-2.5 text-sm font-semibold text-bg-base transition-colors"
            >
              <span>{submitting ? 'Creating account...' : 'Create parent account'}</span>
              <ArrowRight className="w-4 h-4" strokeWidth={2} />
            </button>
          </form>

          <p className="text-center text-xs text-ink-secondary pt-2 border-t border-border-subtle">
            Already registered?{' '}
            <Link to="/login" className="text-accent hover:text-accent-hover font-medium">
              Sign in
            </Link>
          </p>
        </div>
      </div>
    </div>
  );
}
