export function QuietShieldIllustration({ className = 'w-28 h-28' }) {
  return (
    <svg viewBox="0 0 120 120" fill="none" className={className} aria-hidden="true">
      <circle cx="60" cy="60" r="48" className="fill-bg-raised stroke-border-subtle" strokeWidth="1.5" strokeDasharray="4 4" />
      <path
        d="M60 22L88 33V56C88 73.5 76 87 60 93C44 87 32 73.5 32 56V33L60 22Z"
        className="fill-maroon-900/70 stroke-maroon-500"
        strokeWidth="2"
      />
      <path
        d="M49 58L56.5 65.5L72 50"
        className="stroke-status-active"
        strokeWidth="3"
        strokeLinecap="round"
        strokeLinejoin="round"
      />
    </svg>
  );
}

export function SleepingSentinelIllustration({ className = 'w-28 h-28' }) {
  return (
    <svg viewBox="0 0 120 120" fill="none" className={className} aria-hidden="true">
      <rect x="20" y="28" width="80" height="58" rx="12" className="fill-bg-raised stroke-border-subtle" strokeWidth="1.8" />
      <path d="M20 42H100" className="stroke-border-subtle" strokeWidth="1.5" />
      <circle cx="32" cy="35" r="2.2" className="fill-maroon-500" />
      <circle cx="40" cy="35" r="2.2" className="fill-ink-muted" />
      <path d="M44 62C47 59 51 59 54 62" className="stroke-ink-secondary" strokeWidth="2" strokeLinecap="round" />
      <path d="M66 62C69 59 73 59 76 62" className="stroke-ink-secondary" strokeWidth="2" strokeLinecap="round" />
      <path d="M55 72H65" className="stroke-ink-muted" strokeWidth="2" strokeLinecap="round" />
      <path d="M84 18H93L84 26H93" className="stroke-violet-brand" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round" />
    </svg>
  );
}
