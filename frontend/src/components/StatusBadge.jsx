import { AlertOctagon, AlertTriangle, Info, ShieldAlert, ShieldCheck, ShieldOff } from 'lucide-react';

export function ProtectionStatusPill({ state, label, size = 'md' }) {
  const map = {
    active: {
      text: label || 'Protection Active',
      cls: 'bg-status-active/12 text-status-active border-status-active/35',
      Icon: ShieldCheck,
    },
    limited: {
      text: label || 'Monitoring Limited',
      cls: 'bg-status-limited/12 text-status-limited border-status-limited/35',
      Icon: ShieldAlert,
    },
    offline: {
      text: label || 'Protection Offline',
      cls: 'bg-status-offline/12 text-status-offline border-status-offline/35',
      Icon: ShieldOff,
    },
  };

  const entry = map[state] || map.offline;
  const Icon = entry.Icon;
  const padding = size === 'lg' ? 'px-4 py-2 text-sm' : 'px-3 py-1 text-xs';

  return (
    <span className={`inline-flex items-center gap-2 rounded-pill border font-medium ${padding} ${entry.cls}`}>
      <Icon className="w-4 h-4 shrink-0" strokeWidth={1.75} />
      <span>{entry.text}</span>
    </span>
  );
}

export function SeverityBadge({ severity, isSimulated = false }) {
  const key = (severity || 'LOW').toUpperCase();
  const map = {
    LOW: {
      cls: 'bg-risk-low/15 text-risk-low border-risk-low/35',
      Icon: Info,
      label: 'LOW',
    },
    HIGH: {
      cls: 'bg-risk-high/15 text-risk-high border-risk-high/40',
      Icon: AlertTriangle,
      label: 'HIGH',
    },
    CRITICAL: {
      cls: 'bg-risk-critical/15 text-risk-critical border-risk-critical/45',
      Icon: ShieldAlert,
      label: 'CRITICAL',
    },
    EXTREME: {
      cls: 'bg-risk-extreme/25 text-accent-hover border-risk-extreme animate-pulse-slow',
      Icon: AlertOctagon,
      label: 'EXTREME',
    },
    NONE: {
      cls: 'bg-status-active/10 text-status-active border-status-active/30',
      Icon: ShieldCheck,
      label: 'SAFE',
    },
  };

  const entry = map[key] || map.LOW;
  const Icon = entry.Icon;

  return (
    <span className="inline-flex items-center gap-1.5">
      <span className={`inline-flex items-center gap-1.5 rounded-pill border px-2.5 py-0.5 text-[11px] font-semibold tracking-wide ${entry.cls}`}>
        <Icon className="w-3.5 h-3.5 shrink-0" strokeWidth={1.9} />
        <span>{entry.label}</span>
      </span>
      {isSimulated && (
        <span className="inline-flex items-center rounded-pill border border-violet-brand/40 bg-violet-brand/15 px-2 py-0.5 text-[10px] font-mono uppercase tracking-wider text-violet-brand">
          SIMULATION
        </span>
      )}
    </span>
  );
}
