import { number, percent } from '../utils/contract.js';

export function PageHeading({ title, description, badge, actions }) {
  return (
    <header className="flex flex-col gap-3 sm:flex-row sm:items-end sm:justify-between">
      <div>
        {badge && (
          <p className="mb-1.5 inline-flex items-center rounded-full bg-teal-50 px-2.5 py-0.5 text-xs font-semibold text-teal-800 ring-1 ring-inset ring-teal-600/20">
            {badge}
          </p>
        )}
        <h1 className="text-xl font-bold tracking-tight text-slate-900 sm:text-2xl">{title}</h1>
        {description && <p className="mt-1 max-w-3xl text-sm leading-relaxed text-slate-600">{description}</p>}
      </div>
      {actions && <div className="flex flex-wrap items-center gap-2">{actions}</div>}
    </header>
  );
}

export function Panel({ title, subtitle, right, children, className = '', bodyClassName = '' }) {
  return (
    <section className={`panel ${className}`}>
      {(title || subtitle || right) && (
        <div className="mb-4 flex flex-col gap-2 border-b border-slate-100 pb-4 sm:flex-row sm:items-start sm:justify-between">
          <div className="min-w-0">
            {title && <h2 className="text-base font-semibold text-slate-900 sm:text-lg">{title}</h2>}
            {subtitle && <p className="mt-0.5 text-sm text-slate-500">{subtitle}</p>}
          </div>
          {right && <div className="shrink-0">{right}</div>}
        </div>
      )}
      <div className={bodyClassName}>{children}</div>
    </section>
  );
}

export function DataTable({
  columns,
  rows,
  rowKey,
  highlightRow,
  onRowClick,
  emptyMessage = 'Chưa có dữ liệu trong bảng.',
  caption,
}) {
  if (!rows || rows.length === 0) {
    return (
      <div className="rounded-xl border border-dashed border-slate-200 bg-slate-50/70 p-4 text-sm text-slate-500">
        {emptyMessage}
      </div>
    );
  }

  return (
    <div className="overflow-x-auto rounded-xl border border-slate-200">
      <table className="min-w-full border-collapse text-left text-sm">
        {caption && <caption className="sr-only">{caption}</caption>}
        <thead>
          <tr className="border-b border-slate-200 bg-slate-50/90">
            {columns.map((c) => (
              <th
                scope="col"
                key={c.key}
                className={`whitespace-nowrap px-4 py-3 text-xs font-semibold uppercase tracking-wide text-slate-500 ${
                  c.align === 'right' ? 'text-right' : ''
                }`}
              >
                {c.label}
              </th>
            ))}
          </tr>
        </thead>
        <tbody className="divide-y divide-slate-100 bg-white">
          {rows.map((r) => {
            const isHighlighted = highlightRow ? highlightRow(r) : false;
            return (
              <tr
                key={rowKey(r)}
                onClick={onRowClick ? () => onRowClick(r) : undefined}
                className={`transition-colors ${
                  isHighlighted
                    ? 'bg-teal-50/80'
                    : onRowClick
                      ? 'cursor-pointer hover:bg-slate-50'
                      : 'hover:bg-slate-50/70'
                }`}
              >
                {columns.map((c) => {
                  const content = c.render
                    ? c.render(r)
                    : c.format
                      ? c.format(r[c.key])
                      : (r[c.key] ?? 'Không xác định');
                  return (
                    <td
                      key={c.key}
                      className={`whitespace-nowrap px-4 py-3 text-slate-700 ${
                        c.align === 'right' ? 'text-right tabular-nums' : ''
                      } ${c.cellClassName || ''}`}
                    >
                      {content}
                    </td>
                  );
                })}
              </tr>
            );
          })}
        </tbody>
      </table>
    </div>
  );
}

export const metricColumns = [
  { key: 'model', label: 'Mô hình' },
  { key: 'mae', label: 'MAE (SP)', format: number, align: 'right' },
  { key: 'rmse', label: 'RMSE (SP)', format: number, align: 'right' },
  { key: 'wape_pct', label: 'WAPE (%)', format: percent, align: 'right' },
  { key: 'bias', label: 'Bias (SP)', format: number, align: 'right' },
];
