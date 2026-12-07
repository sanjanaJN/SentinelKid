import { useState } from 'react';
import { Link, NavLink, useNavigate } from 'react-router-dom';
import {
  Activity,
  BarChart3,
  Bell,
  LogOut,
  Menu,
  Radio,
  Settings,
  Shield,
  Users,
  X,
} from 'lucide-react';
import { useAuth } from '../context/AuthContext';
import SentinelLogo from './SentinelLogo';

const NAV_ITEMS = [
  { to: '/parent', label: 'Overview', icon: Activity, end: true },
  { to: '/parent/analytics', label: 'Analytics', icon: BarChart3 },
  { to: '/parent/settings', label: 'Parental Controls', icon: Settings },
];

export default function AppShell({ children, title, subtitle, actions = null }) {
  const {
    parent,
    childrenList,
    activeChildId,
    selectActiveChild,
    enterChildSession,
    wsConnected,
    logout,
  } = useAuth();
  const [mobileOpen, setMobileOpen] = useState(false);
  const navigate = useNavigate();

  const handleOpenChildDashboard = async () => {
    const targetId = activeChildId || childrenList[0]?.id;
    if (!targetId) {
      navigate('/roles');
      return;
    }
    try {
      await enterChildSession(targetId);
      navigate('/child');
    } catch {
      navigate('/roles');
    }
  };

  const handleLogout = () => {
    logout();
    navigate('/login');
  };

  const sidebarContent = (
    <div className="flex h-full flex-col justify-between p-5 bg-bg-raised border-r border-border-subtle">
      <div className="space-y-6">
        <Link to="/" className="block">
          <SentinelLogo subtitle="Parent Console" />
        </Link>

        {/* Child Switcher */}
        <div className="rounded-panel bg-bg-card border border-border-subtle p-3.5 space-y-2">
          <label htmlFor="child-switcher" className="block text-[11px] font-medium uppercase tracking-wider text-ink-muted">
            Active Child Profile
          </label>
          <select
            id="child-switcher"
            value={activeChildId}
            onChange={(e) => selectActiveChild(e.target.value)}
            className="w-full rounded-lg bg-bg-base border border-border-subtle px-3 py-2 text-sm text-ink-primary focus:outline-none focus:border-accent"
          >
            <option value="">All children ({childrenList.length})</option>
            {childrenList.map((c) => (
              <option key={c.id} value={c.id}>
                {c.name}
              </option>
            ))}
          </select>
        </div>

        {/* Navigation */}
        <nav className="space-y-1.5" aria-label="Parent navigation">
          {NAV_ITEMS.map(({ to, label, icon: Icon, end }) => (
            <NavLink
              key={to}
              to={to}
              end={end}
              onClick={() => setMobileOpen(false)}
              className={({ isActive }) =>
                `flex items-center gap-3 rounded-lg px-3.5 py-2.5 text-sm font-medium transition-colors ${
                  isActive
                    ? 'bg-maroon-900/90 text-ink-primary border border-maroon-500/60'
                    : 'text-ink-secondary hover:bg-bg-card hover:text-ink-primary border border-transparent'
                }`
              }
            >
              <Icon className="w-4 h-4 shrink-0" strokeWidth={1.75} />
              <span>{label}</span>
            </NavLink>
          ))}
          <Link
            to="/roles"
            onClick={() => setMobileOpen(false)}
            className="flex items-center gap-3 rounded-lg px-3.5 py-2.5 text-sm font-medium text-ink-secondary hover:bg-bg-card hover:text-ink-primary transition-colors"
          >
            <Users className="w-4 h-4 shrink-0" strokeWidth={1.75} />
            <span>Switch to Child View</span>
          </Link>
        </nav>
      </div>

      {/* Footer status & account */}
      <div className="space-y-3 pt-4 border-t border-border-subtle">
        <div className="flex items-center justify-between rounded-lg bg-bg-card px-3 py-2 border border-border-subtle">
          <div className="flex items-center gap-2 text-xs text-ink-secondary">
            <Radio
              className={`w-3.5 h-3.5 ${wsConnected ? 'text-status-active' : 'text-status-limited'}`}
              strokeWidth={1.9}
            />
            <span>{wsConnected ? 'Live stream connected' : 'Stream reconnecting'}</span>
          </div>
          <Bell className="w-3.5 h-3.5 text-ink-muted" strokeWidth={1.75} />
        </div>

        <div className="flex items-center justify-between gap-2 px-1">
          <div className="min-w-0">
            <p className="text-sm font-medium text-ink-primary truncate">{parent?.full_name}</p>
            <p className="text-xs text-ink-muted truncate">{parent?.email}</p>
          </div>
          <button
            type="button"
            onClick={handleLogout}
            title="Sign out"
            className="rounded-lg p-2 text-ink-secondary hover:bg-bg-card hover:text-accent transition-colors"
          >
            <LogOut className="w-4 h-4" strokeWidth={1.75} />
          </button>
        </div>
      </div>
    </div>
  );

  return (
    <div className="min-h-screen bg-bg-base text-ink-primary flex flex-col lg:flex-row">
      {/* Desktop Sidebar */}
      <aside className="hidden lg:block lg:w-72 lg:shrink-0 lg:sticky lg:top-0 lg:h-screen">
        {sidebarContent}
      </aside>

      {/* Mobile Topbar */}
      <header className="lg:hidden flex items-center justify-between px-4 py-3 bg-bg-raised border-b border-border-subtle">
        <Link to="/">
          <SentinelLogo size={28} />
        </Link>
        <button
          type="button"
          onClick={() => setMobileOpen(!mobileOpen)}
          className="rounded-lg p-2 text-ink-secondary hover:bg-bg-card"
          aria-label="Toggle menu"
        >
          {mobileOpen ? <X className="w-5 h-5" /> : <Menu className="w-5 h-5" />}
        </button>
      </header>

      {mobileOpen && (
        <div className="lg:hidden fixed inset-0 z-50 flex">
          <div className="w-72 max-w-[85vw] h-full">{sidebarContent}</div>
          <div className="flex-1 bg-bg-base/80" onClick={() => setMobileOpen(false)} />
        </div>
      )}

      {/* Main Content */}
      <main className="flex-1 min-w-0 grain-surface">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-7 space-y-7">
          <div className="flex flex-col sm:flex-row sm:items-end sm:justify-between gap-4 border-b border-border-subtle pb-5">
            <div>
              {parent?.is_demo_account && (
                <span className="inline-flex items-center gap-1.5 rounded-pill bg-violet-brand/15 border border-violet-brand/40 px-2.5 py-0.5 text-[11px] font-mono uppercase tracking-wider text-violet-brand mb-2">
                  <Shield className="w-3 h-3" strokeWidth={1.75} />
                  DEMO ACCOUNT
                </span>
              )}
              <h1 className="font-display text-2xl sm:text-3xl font-semibold text-ink-primary tracking-tight">
                {title}
              </h1>
              {subtitle && <p className="mt-1 text-sm text-ink-secondary">{subtitle}</p>}
            </div>
            {actions && <div className="flex flex-wrap items-center gap-3">{actions}</div>}
            <button
              type="button"
              onClick={handleOpenChildDashboard}
              className="inline-flex items-center gap-2 rounded-lg border border-child-warm/50 bg-child-warm/15 hover:bg-child-warm/25 px-3.5 py-2 text-xs font-semibold text-child-warm transition-colors"
            >
              <Users className="w-3.5 h-3.5" strokeWidth={1.75} />
              <span>Open Child Dashboard</span>
            </button>
          </div>

          {children}
        </div>
      </main>
    </div>
  );
}
