export function MetricCard({ label, value, subtext, badge, badgeTone = 'neutral', icon }) {
  const badgeStyles = {
    neutral: 'bg-slate-100 text-slate-700',
    brand: 'bg-teal-50 text-teal-800 ring-1 ring-inset ring-teal-600/20',
    model: 'bg-blue-50 text-blue-800 ring-1 ring-inset ring-blue-600/20',
    amber: 'bg-amber-50 text-amber-800 ring-1 ring-inset ring-amber-600/20',
  };

  return (
    <article className="kpi-card flex flex-col justify-between gap-3">
      <div className="flex items-start justify-between gap-3">
        <p className="text-sm font-medium text-slate-500">{label}</p>
        {icon && (
          <span className="flex h-10 w-10 shrink-0 items-center justify-center rounded-xl bg-slate-100 text-slate-600">
            {icon}
          </span>
        )}
      </div>
      <div className="flex flex-wrap items-end justify-between gap-2">
        <p className="text-2xl font-bold tracking-tight text-slate-900 tabular-nums">{value}</p>
        {badge && (
          <span
            className={`inline-flex items-center rounded-lg px-2.5 py-0.5 text-xs font-medium ${badgeStyles[badgeTone] || badgeStyles.neutral}`}
          >
            {badge}
          </span>
        )}
      </div>
      {subtext && <p className="text-xs text-slate-500">{subtext}</p>}
    </article>
  );
}
