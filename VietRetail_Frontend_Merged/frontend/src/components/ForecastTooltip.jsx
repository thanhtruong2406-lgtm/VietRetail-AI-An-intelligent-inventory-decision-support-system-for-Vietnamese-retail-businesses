import { displayDate, number } from '../utils/contract.js';

export function ForecastTooltip({ active, payload, visible }) {
  if (!active || !payload?.length) return null;
  const point = payload[0]?.payload;
  if (!point) return null;

  const actualIsNull = point.actual_sales == null;

  return (
    <div className="min-w-[230px] rounded-xl border border-slate-200 bg-white p-3.5 text-xs shadow-lg">
      <div className="mb-2 flex items-center justify-between gap-3 border-b border-slate-100 pb-2">
        <span className="font-semibold text-slate-900">{displayDate(point.date)}</span>
        <span className="rounded bg-slate-100 px-1.5 py-0.5 font-mono text-[11px] text-slate-600">
          d_{point.day_number}
        </span>
      </div>

      <ul className="space-y-1.5">
        {(!visible || visible.actual_sales) && (
          <li className="flex items-center justify-between gap-4">
            <span className="flex items-center gap-2 text-slate-600">
              <span className="h-2.5 w-2.5 rounded-full bg-actual" aria-hidden="true" />
              <span>Thực tế</span>
            </span>
            <span
              className={`font-semibold tabular-nums ${
                actualIsNull ? 'italic text-amber-800' : 'text-slate-900'
              }`}
            >
              {actualIsNull ? 'Thiếu dữ liệu (null)' : `${number(point.actual_sales, 4)} SP`}
            </span>
          </li>
        )}

        {(!visible || visible.mean28) && (
          <li className="flex items-center justify-between gap-4">
            <span className="flex items-center gap-2 text-slate-600">
              <span className="h-0.5 w-3 border-t-2 border-dashed border-brand" aria-hidden="true" />
              <span>Mean28</span>
            </span>
            <span className="font-semibold text-teal-800 tabular-nums">
              {point.mean28 == null ? 'Không xác định' : `${number(point.mean28, 4)} SP`}
            </span>
          </li>
        )}

        {(!visible || visible.lightgbm) && (
          <li className="flex items-center justify-between gap-4">
            <span className="flex items-center gap-2 text-slate-600">
              <span className="h-0.5 w-3 bg-model" aria-hidden="true" />
              <span>LightGBM_B_Price</span>
            </span>
            <span className="font-semibold text-blue-800 tabular-nums">
              {point.lightgbm == null ? 'Không xác định' : `${number(point.lightgbm, 4)} SP`}
            </span>
          </li>
        )}
      </ul>
    </div>
  );
}
