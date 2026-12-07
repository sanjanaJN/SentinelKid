export function SkeletonCard({ rows = 3 }) {
  return (
    <div className="rounded-panel bg-bg-card border border-border-subtle p-5 animate-pulse space-y-3">
      <div className="h-4 w-1/3 rounded bg-bg-raised" />
      {Array.from({ length: rows }).map((_, i) => (
        <div key={i} className="h-3 rounded bg-bg-raised" style={{ width: `${88 - i * 14}%` }} />
      ))}
    </div>
  );
}
