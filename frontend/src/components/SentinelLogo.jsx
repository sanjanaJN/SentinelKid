export default function SentinelLogo({ size = 34, showWordmark = true, subtitle = '' }) {
  return (
    <div className="inline-flex items-center gap-3 select-none">
      <svg
        width={size}
        height={size}
        viewBox="0 0 44 44"
        fill="none"
        xmlns="http://www.w3.org/2000/svg"
        aria-hidden="true"
        className="shrink-0"
      >
        <path
          d="M22 3L38 9.2V21.5C38 30.8 31.1 37.9 22 41C12.9 37.9 6 30.8 6 21.5V9.2L22 3Z"
          className="fill-maroon-900 stroke-maroon-500"
          strokeWidth="2"
        />
        <path
          d="M22 8.5L32.5 12.6V21.2C32.5 27.8 27.9 33 22 35.4C16.1 33 11.5 27.8 11.5 21.2V12.6L22 8.5Z"
          className="fill-bg-raised stroke-border-subtle"
          strokeWidth="1.5"
        />
        <path
          d="M15.5 21.5C17.4 18.6 19.6 17.2 22 17.2C24.4 17.2 26.6 18.6 28.5 21.5C26.6 24.4 24.4 25.8 22 25.8C19.6 25.8 17.4 24.4 15.5 21.5Z"
          className="stroke-accent"
          strokeWidth="1.8"
          strokeLinejoin="round"
        />
        <circle cx="22" cy="21.5" r="2.4" className="fill-accent" />
      </svg>
      {showWordmark && (
        <div className="leading-tight">
          <span className="font-display text-lg font-semibold tracking-tight text-ink-primary">
            Sentinel<span className="text-accent">Kid</span>
          </span>
          {subtitle && (
            <span className="block text-[11px] font-medium tracking-wide uppercase text-ink-muted">
              {subtitle}
            </span>
          )}
        </div>
      )}
    </div>
  );
}
