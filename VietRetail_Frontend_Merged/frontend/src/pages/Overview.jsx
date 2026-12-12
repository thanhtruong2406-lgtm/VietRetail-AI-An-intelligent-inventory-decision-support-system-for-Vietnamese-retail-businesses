import { useCallback } from 'react';
import { Link } from 'react-router-dom';
import { Bar, BarChart, CartesianGrid, Legend, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts';
import { DataTable, PageHeading, Panel, metricColumns } from '../components/Common.jsx';
import { ArrowRightIcon, CalendarIcon, ComparisonIcon, StoreIcon, TagIcon } from '../components/Icons.jsx';
import { MetricCard } from '../components/MetricCard.jsx';
import { Empty, RequestState } from '../components/States.jsx';
import { useApp } from '../context/AppContext.jsx';
import { useRequest } from '../hooks/useRequest.js';
import { displayDate, number, percent } from '../utils/contract.js';

const MODEL_STYLE = {
  Mean28: {
    color: '#0D9488',
    role: 'Baseline trung bình 28 ngày',
    badgeClass: 'bg-teal-50 text-teal-800 ring-teal-600/20',
    dotClass: 'bg-brand',
    borderAccent: 'border-t-4 border-t-brand',
  },
  LightGBM_B_Price: {
    color: '#2563EB',
    role: 'Mô hình LightGBM + Giá',
    badgeClass: 'bg-blue-50 text-blue-800 ring-blue-600/20',
    dotClass: 'bg-model',
    borderAccent: 'border-t-4 border-t-model',
  },
};

function biasDirectionText(bias) {
  if (bias == null) return 'Không xác định';
  if (bias > 0) return 'Dự báo thừa (+)';
  if (bias < 0) return 'Dự báo thiếu (−)';
  return 'Không thiên lệch (0)';
}

function OverviewBarTooltip({ active, payload, label }) {
  if (!active || !payload?.length) return null;
  return (
    <div className="rounded-xl border border-slate-200 bg-white px-3.5 py-2.5 text-xs shadow-lg">
      <p className="mb-1.5 font-semibold text-slate-900">{label} (đơn vị: sản phẩm)</p>
      <ul className="space-y-1">
        {payload.map((entry) => (
          <li key={entry.dataKey} className="flex items-center justify-between gap-4">
            <span className="flex items-center gap-1.5 text-slate-600">
              <span className="h-2.5 w-2.5 rounded-sm" style={{ backgroundColor: entry.color }} />
              <span>{entry.name}</span>
            </span>
            <span className="font-semibold text-slate-900 tabular-nums">
              {entry.value == null ? 'Không xác định' : `${number(entry.value, 4)} SP`}
            </span>
          </li>
        ))}
      </ul>
    </div>
  );
}

function ModelSummaryCard({ row }) {
  const style = MODEL_STYLE[row.model] || {
    role: 'Mô hình đánh giá',
    badgeClass: 'bg-slate-100 text-slate-800 ring-slate-600/20',
    dotClass: 'bg-slate-500',
    borderAccent: '',
  };

  return (
    <article className={`panel flex flex-col gap-4 ${style.borderAccent}`}>
      <div className="flex flex-wrap items-start justify-between gap-2">
        <div className="flex items-center gap-2.5">
          <span className={`h-3 w-3 rounded-full ${style.dotClass}`} aria-hidden="true" />
          <div>
            <h3 className="text-base font-bold text-slate-900">{row.model}</h3>
            <p className="text-xs text-slate-500">{style.role}</p>
          </div>
        </div>
        <span className={`inline-flex rounded-full px-2.5 py-0.5 text-xs font-semibold ring-1 ring-inset ${style.badgeClass}`}>
          scope: all
        </span>
      </div>

      <div className="grid grid-cols-2 gap-3 sm:grid-cols-4">
        <div className="rounded-xl border border-slate-100 bg-slate-50/80 p-3">
          <p className="text-[11px] font-semibold uppercase tracking-wide text-slate-500">MAE (SP)</p>
          <p className="mt-1 text-lg font-bold text-slate-900 tabular-nums">{number(row.mae, 4)}</p>
        </div>
        <div className="rounded-xl border border-slate-100 bg-slate-50/80 p-3">
          <p className="text-[11px] font-semibold uppercase tracking-wide text-slate-500">RMSE (SP)</p>
          <p className="mt-1 text-lg font-bold text-slate-900 tabular-nums">{number(row.rmse, 4)}</p>
        </div>
        <div className="rounded-xl border border-slate-100 bg-slate-50/80 p-3">
          <p className="text-[11px] font-semibold uppercase tracking-wide text-slate-500">WAPE (%)</p>
          <p className="mt-1 text-lg font-bold text-slate-900 tabular-nums">{percent(row.wape_pct)}</p>
        </div>
        <div className="rounded-xl border border-slate-100 bg-slate-50/80 p-3">
          <p className="text-[11px] font-semibold uppercase tracking-wide text-slate-500">Bias (SP)</p>
          <p className="mt-1 text-lg font-bold text-slate-900 tabular-nums">{number(row.bias, 4)}</p>
          <p className="mt-0.5 text-[11px] text-slate-500">{biasDirectionText(row.bias)}</p>
        </div>
      </div>
    </article>
  );
}

export default function Overview() {
  const { api, selection } = useApp();
  const overview = useRequest('overview', useCallback((s) => api.overview(s), [api]));
  const metrics = useRequest('comparison:all', useCallback((s) => api.comparison({}, s), [api]));

  const hasPair = Boolean(selection.store_id && selection.item_id);

  return (
    <div className="space-y-5">
      <PageHeading
        title="Tổng quan hệ thống"
        description="Quy mô danh mục và hiệu suất dự báo tổng hợp toàn hệ thống (scope all). Kết quả trên trang này giữ nguyên khi đổi cửa hàng hoặc SKU ở bộ lọc."
        actions={
          <Link to="/forecast" className="button-secondary">
            <span>Mở Dự báo 28 ngày</span>
            <ArrowRightIcon className="h-4 w-4" />
          </Link>
        }
      />

      {/* Section 1: Catalog KPIs from GET /overview */}
      <RequestState result={overview}>
        {(d) => (
          <section aria-label="Chỉ số danh mục toàn hệ thống" className="space-y-3">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <h2 className="text-sm font-semibold uppercase tracking-wider text-slate-500">
                Danh mục dữ liệu ({d.dataset})
              </h2>
              <span className="text-xs text-slate-500">
                Phạm vi: toàn bộ danh mục
              </span>
            </div>
            <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-4 md:gap-5">
              <MetricCard
                label="Số cửa hàng"
                value={number(d.store_count, 0)}
                badge="Store"
                badgeTone="brand"
                subtext={`Nguồn: ${d.dataset}`}
                icon={<StoreIcon className="h-5 w-5 text-brand" />}
              />
              <MetricCard
                label="Số sản phẩm (SKU)"
                value={number(d.product_count, 0)}
                badge="Mã duy nhất"
                badgeTone="model"
                subtext="Số mã sản phẩm duy nhất trong danh mục"
                icon={<TagIcon className="h-5 w-5 text-model" />}
              />
              <MetricCard
                label="Số chuỗi Store–SKU"
                value={number(d.series_count, 0)}
                badge="store_id + item_id"
                badgeTone="neutral"
                subtext="Tổng số chuỗi trong hệ thống"
                icon={<ComparisonIcon className="h-5 w-5 text-slate-700" />}
              />
              <MetricCard
                label="Horizon đánh giá"
                value={`${number(d.horizon, 0)} ngày`}
                badge={`Origin d_${d.origin}`}
                badgeTone="amber"
                subtext={`${displayDate(d.start_date)} – ${displayDate(d.end_date)}`}
                icon={<CalendarIcon className="h-5 w-5 text-amber-700" />}
              />
            </div>
          </section>
        )}
      </RequestState>

      {/* Section 2: System-wide Evaluation from GET /models/comparison (scope = all) */}
      <RequestState result={metrics}>
        {(d) => {
          if (!d.metrics || d.metrics.length === 0) {
            return (
              <Panel title="Hiệu suất toàn hệ thống — scope all">
                <Empty message="Chưa có số liệu đánh giá mô hình cho phạm vi toàn hệ thống." />
              </Panel>
            );
          }

          const meanRow = d.metrics.find((m) => m.model === 'Mean28');
          const lgbRow = d.metrics.find((m) => m.model === 'LightGBM_B_Price');
          const barData = [
            {
              metric: 'MAE (SP)',
              Mean28: meanRow?.mae ?? null,
              LightGBM_B_Price: lgbRow?.mae ?? null,
            },
            {
              metric: 'RMSE (SP)',
              Mean28: meanRow?.rmse ?? null,
              LightGBM_B_Price: lgbRow?.rmse ?? null,
            },
          ];

          return (
            <div className="space-y-5">
              {/* Model Comparison Summary Cards */}
              <section aria-label="Chỉ số từng mô hình toàn hệ thống" className="grid grid-cols-1 gap-4 lg:grid-cols-2 md:gap-5">
                {d.metrics.map((row) => (
                  <ModelSummaryCard key={row.model} row={row} />
                ))}
              </section>

              {/* 12-Col Bento Grid: Error Bar Chart + Metric Guide & Links */}
              <div className="grid grid-cols-1 gap-4 xl:grid-cols-12 md:gap-5">
                <Panel
                  className="xl:col-span-7"
                  title="Đối chiếu sai số toàn hệ thống (MAE & RMSE)"
                  subtitle="Đơn vị: sản phẩm (SP) · Kết quả đánh giá toàn hệ thống"
                  right={
                    <span className="inline-flex rounded-full bg-slate-100 px-2.5 py-1 text-xs font-semibold text-slate-700">
                      scope: {d.scope}
                    </span>
                  }
                >
                  <div className="h-72 w-full min-w-0">
                    <ResponsiveContainer width="100%" height="100%">
                      <BarChart data={barData} margin={{ top: 8, right: 16, left: 0, bottom: 4 }}>
                        <CartesianGrid stroke="#F1F5F9" strokeDasharray="3 3" vertical={false} />
                        <XAxis dataKey="metric" tick={{ fill: '#475569', fontSize: 12 }} axisLine={{ stroke: '#E2E8F0' }} tickLine={false} />
                        <YAxis domain={[0, 'auto']} tickFormatter={(value) => number(value)} tick={{ fill: '#64748B', fontSize: 12 }} axisLine={false} tickLine={false} />
                        <Tooltip content={<OverviewBarTooltip />} />
                        <Legend wrapperStyle={{ fontSize: '12px', paddingTop: '8px' }} />
                        <Bar dataKey="Mean28" name="Mean28" fill="#0D9488" radius={[6, 6, 0, 0]} maxBarSize={56} />
                        <Bar dataKey="LightGBM_B_Price" name="LightGBM_B_Price" fill="#2563EB" radius={[6, 6, 0, 0]} maxBarSize={56} />
                      </BarChart>
                    </ResponsiveContainer>
                  </div>
                </Panel>

                <Panel
                  className="xl:col-span-5"
                  title="Diễn giải chỉ số & Điều hướng"
                  subtitle="Quy ước đọc số liệu theo API Contract 1.1.0"
                >
                  <div className="space-y-4">
                    <dl className="divide-y divide-slate-100 text-sm">
                      <div className="flex items-start justify-between gap-3 py-2.5 first:pt-0">
                        <dt className="font-semibold text-slate-800">MAE &amp; RMSE</dt>
                        <dd className="text-right text-slate-600">Sai số theo đơn vị sản phẩm (SP), giá trị thấp hơn nghĩa là sai số nhỏ hơn.</dd>
                      </div>
                      <div className="flex items-start justify-between gap-3 py-2.5">
                        <dt className="font-semibold text-slate-800">WAPE (%)</dt>
                        <dd className="text-right text-slate-600">Tỷ lệ sai số tuyệt đối theo %. Có thể vượt 100%; không diễn giải là &ldquo;độ chính xác&rdquo;.</dd>
                      </div>
                      <div className="flex items-start justify-between gap-3 py-2.5">
                        <dt className="font-semibold text-slate-800">Bias (SP)</dt>
                        <dd className="text-right text-slate-600">Sai số có dấu (dự báo − thực tế). Bias dương nghĩa là dự báo thừa.</dd>
                      </div>
                      <div className="flex items-start justify-between gap-3 py-2.5 last:pb-0">
                        <dt className="font-semibold text-slate-800">Giá trị thiếu</dt>
                        <dd className="text-right text-slate-600">Trường <code className="font-mono text-xs">null</code> hiển thị &ldquo;Không xác định&rdquo;, không đổi thành 0.</dd>
                      </div>
                    </dl>

                    <div className="space-y-2 border-t border-slate-100 pt-3">
                      <Link to="/forecast" className="button-secondary w-full justify-between">
                        <span>
                          Xem Dự báo 28 ngày
                          {hasPair ? ` (${selection.store_id} / ${selection.item_id})` : ''}
                        </span>
                        <ArrowRightIcon className="h-4 w-4 shrink-0" />
                      </Link>
                      <Link to="/comparison" className="button-secondary w-full justify-between">
                        <span>Đi tới So sánh mô hình (chọn phạm vi trên trang)</span>
                        <ArrowRightIcon className="h-4 w-4 shrink-0" />
                      </Link>
                    </div>
                  </div>
                </Panel>
              </div>

              {/* Detail Table */}
              <Panel
                title="Bảng đối chiếu chi tiết — scope all"
                subtitle="Lấy nguyên giá trị từ API, giữ phân biệt giữa 0 và Không xác định (null)."
              >
                <DataTable
                  rows={d.metrics}
                  columns={metricColumns}
                  rowKey={(r) => r.model}
                  caption="Bảng metric đánh giá toàn hệ thống scope all"
                />
              </Panel>
            </div>
          );
        }}
      </RequestState>
    </div>
  );
}
