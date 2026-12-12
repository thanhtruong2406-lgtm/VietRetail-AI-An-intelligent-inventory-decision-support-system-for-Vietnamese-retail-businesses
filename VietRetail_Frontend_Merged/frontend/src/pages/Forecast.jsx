import { useCallback, useState } from 'react';
import { Link } from 'react-router-dom';
import {
  Area,
  CartesianGrid,
  ComposedChart,
  Line,
  ReferenceLine,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import { DataTable, PageHeading, Panel } from '../components/Common.jsx';
import { DateFilter } from '../components/Filters.jsx';
import { ForecastTooltip } from '../components/ForecastTooltip.jsx';
import { ArrowRightIcon, CalendarIcon, TagIcon } from '../components/Icons.jsx';
import { ErrorState, RequestState } from '../components/States.jsx';
import { useApp } from '../context/AppContext.jsx';
import { useRequest } from '../hooks/useRequest.js';
import { DATES, displayDate, number, pairReady } from '../utils/contract.js';

const SERIES_META = [
  {
    key: 'actual_sales',
    label: 'Thực tế',
    stroke: '#64748B',
    badgeClass: 'border-slate-300 bg-slate-100 text-slate-800',
    lineStyle: 'solid-dot',
  },
  {
    key: 'mean28',
    label: 'Mean28',
    stroke: '#0D9488',
    badgeClass: 'border-teal-300 bg-teal-50 text-teal-900',
    lineStyle: 'dashed',
  },
  {
    key: 'lightgbm',
    label: 'LightGBM_B_Price',
    stroke: '#2563EB',
    badgeClass: 'border-blue-300 bg-blue-50 text-blue-900',
    lineStyle: 'solid',
  },
];

function SeriesSwatch({ lineStyle, stroke }) {
  if (lineStyle === 'dashed') {
    return (
      <span
        className="inline-block w-4 border-t-2 border-dashed"
        style={{ borderColor: stroke }}
        aria-hidden="true"
      />
    );
  }
  if (lineStyle === 'solid-dot') {
    return (
      <span className="inline-flex items-center" aria-hidden="true">
        <span className="inline-block h-2 w-2 rounded-full" style={{ backgroundColor: stroke }} />
      </span>
    );
  }
  return <span className="inline-block h-0.5 w-4 rounded" style={{ backgroundColor: stroke }} aria-hidden="true" />;
}

export default function Forecast() {
  const { api, selection, products, setDate } = useApp();
  const { store_id, item_id, date } = selection;
  const [visible, setVisible] = useState({
    actual_sales: true,
    mean28: true,
    lightgbm: true,
  });

  const result = useRequest(
    JSON.stringify(['forecast', store_id, item_id]),
    useCallback((s) => api.forecast(store_id, item_id, s), [api, store_id, item_id]),
    pairReady(selection)
  );

  const selectedProduct =
    products.status === 'success' && products.data?.products
      ? products.data.products.find((p) => p.item_id === item_id) || null
      : null;

  const toggleSeries = (key) => {
    setVisible((prev) => ({ ...prev, [key]: !prev[key] }));
  };

  const anySeriesVisible = visible.actual_sales || visible.mean28 || visible.lightgbm;
  const currentDateIndex = DATES.indexOf(date);

  return (
    <div className="space-y-5">
      <PageHeading
        title="Dự báo 28 ngày"
        description="So sánh doanh số quan sát (Thực tế) với hai phương pháp dự báo Mean28 và LightGBM_B_Price trên horizon cố định 28 ngày (sản phẩm/ngày). Giá trị null tạo khoảng trống trên biểu đồ."
        actions={
          <Link to="/explain" className="button-secondary">
            <span>Xem SHAP Local ({displayDate(date)})</span>
            <ArrowRightIcon className="h-4 w-4" />
          </Link>
        }
      />

      <RequestState result={result} idleMessage="Chọn cửa hàng và SKU ở bộ lọc phía trên để xem chuỗi dự báo 28 ngày.">
        {(d) => {
          if (!Array.isArray(d.points) || d.points.length !== 28) {
            return (
              <ErrorState
                error={{
                  code: 'CONTRACT_MISMATCH',
                  message: `Dữ liệu dự báo không hợp lệ: cần đúng 28 ngày theo API Contract nhưng nhận ${d.points?.length ?? 0}.`,
                }}
                retry={result.retry}
              />
            );
          }

          const selectedPoint = d.points.find((p) => p.date === date) || d.points[0];
          const missingActualCount = d.points.filter((p) => p.actual_sales == null).length;

          const tableColumns = [
            {
              key: 'date',
              label: 'Ngày',
              render: (r) => (
                <div className="flex items-center gap-2">
                  <button
                    type="button"
                    onClick={(e) => {
                      e.stopPropagation();
                      setDate(r.date);
                    }}
                    className={`rounded-md px-2 py-1 text-left font-medium transition-colors ${
                      r.date === date
                        ? 'bg-brand text-white'
                        : 'text-slate-800 hover:bg-slate-100'
                    }`}
                  >
                    {displayDate(r.date)}
                  </button>
                  {r.date === date && (
                    <span className="rounded bg-teal-100 px-1.5 py-0.5 text-[11px] font-semibold text-teal-900">
                      Đang chọn
                    </span>
                  )}
                </div>
              ),
            },
            {
              key: 'day_number',
              label: 'Chỉ số ngày',
              render: (r) => <span className="font-mono text-xs text-slate-600">d_{r.day_number}</span>,
            },
            {
              key: 'actual_sales',
              label: 'Thực tế (SP)',
              align: 'right',
              render: (r) =>
                r.actual_sales == null ? (
                  <span className="inline-flex rounded bg-amber-50 px-2 py-0.5 text-xs font-medium italic text-amber-800 ring-1 ring-inset ring-amber-600/20">
                    Không xác định (null)
                  </span>
                ) : (
                  <span className="font-semibold text-slate-900">{number(r.actual_sales, 4)}</span>
                ),
            },
            {
              key: 'mean28',
              label: 'Mean28 (SP)',
              align: 'right',
              format: (v) => number(v, 4),
            },
            {
              key: 'lightgbm',
              label: 'LightGBM_B_Price (SP)',
              align: 'right',
              render: (r) => (
                <span className="font-semibold text-blue-800">{number(r.lightgbm, 4)}</span>
              ),
            },
          ];

          return (
            <div className="space-y-5">
              {/* Summary Context Row (directly from API fields — no computed metrics) */}
              <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-4">
                <article className="kpi-card">
                  <div className="flex items-start justify-between gap-2">
                    <p className="text-xs font-semibold uppercase tracking-wide text-slate-500">Cặp Store / SKU</p>
                    <TagIcon className="h-4 w-4 text-brand" />
                  </div>
                  <p className="mt-2 text-base font-bold text-slate-900 break-all">
                    {d.store_id} / {d.item_id}
                  </p>
                  <p className="mt-1 text-xs text-slate-500">
                    {selectedProduct
                      ? `${selectedProduct.cat_id} · ${selectedProduct.dept_id}`
                      : 'Khóa định danh kép từ API'}
                  </p>
                </article>

                <article className="kpi-card">
                  <div className="flex items-start justify-between gap-2">
                    <p className="text-xs font-semibold uppercase tracking-wide text-slate-500">Khoảng lịch sử</p>
                    <CalendarIcon className="h-4 w-4 text-slate-500" />
                  </div>
                  <p className="mt-2 text-base font-bold text-slate-900 tabular-nums">
                    {displayDate(d.start_date)} – {displayDate(d.end_date)}
                  </p>
                  <p className="mt-1 text-xs text-slate-500">
                    {d.points.length} ngày · Origin d_{d.origin} · Đơn vị: SP/ngày
                  </p>
                </article>

                <article className="kpi-card">
                  <p className="text-xs font-semibold uppercase tracking-wide text-slate-500">Ngày đang chọn</p>
                  <p className="mt-2 text-base font-bold text-slate-900 tabular-nums">
                    {displayDate(selectedPoint.date)}{' '}
                    <span className="font-mono text-xs font-medium text-slate-500">(d_{selectedPoint.day_number})</span>
                  </p>
                  <p className="mt-1 text-xs text-slate-500">
                    Thực tế:{' '}
                    <strong className={selectedPoint.actual_sales == null ? 'text-amber-800' : 'text-slate-900'}>
                      {selectedPoint.actual_sales == null
                        ? 'Không xác định (null)'
                        : `${number(selectedPoint.actual_sales, 4)} SP`}
                    </strong>
                  </p>
                </article>

                <article className="kpi-card">
                  <p className="text-xs font-semibold uppercase tracking-wide text-slate-500">Dự báo tại ngày chọn</p>
                  <div className="mt-2 space-y-1 text-sm tabular-nums">
                    <p className="flex items-center justify-between">
                      <span className="text-slate-600">Mean28:</span>
                      <strong className="text-teal-800">{number(selectedPoint.mean28, 4)} SP</strong>
                    </p>
                    <p className="flex items-center justify-between">
                      <span className="text-slate-600">LightGBM:</span>
                      <strong className="text-blue-800">{number(selectedPoint.lightgbm, 4)} SP</strong>
                    </p>
                  </div>
                </article>
              </div>

              {/* Main TailAdmin Chart Card */}
              <Panel
                title="Biểu đồ dự báo 28 ngày (sản phẩm / ngày)"
                subtitle={`${d.store_id} / ${d.item_id} · Trục Y bắt đầu từ 0 · Nhấn lên điểm dữ liệu để chọn ngày`}
                right={
                  <div className="flex flex-wrap items-center gap-1.5" role="group" aria-label="Bật tắt chuỗi biểu đồ">
                    {SERIES_META.map((s) => {
                      const active = visible[s.key];
                      return (
                        <button
                          key={s.key}
                          type="button"
                          aria-pressed={active}
                          onClick={() => toggleSeries(s.key)}
                          className={`inline-flex min-h-[34px] items-center gap-2 rounded-lg border px-2.5 py-1 text-xs font-semibold transition-colors ${
                            active
                              ? s.badgeClass
                              : 'border-slate-200 bg-white text-slate-400 hover:text-slate-600'
                          }`}
                        >
                          <SeriesSwatch lineStyle={s.lineStyle} stroke={active ? s.stroke : '#CBD5E1'} />
                          <span>{s.label}</span>
                        </button>
                      );
                    })}
                  </div>
                }
              >
                {missingActualCount > 0 && (
                  <div
                    role="status"
                    className="mb-4 rounded-xl border border-amber-200 bg-amber-50/80 px-3.5 py-2.5 text-xs text-amber-950"
                  >
                    Có <strong>{missingActualCount}</strong> ngày thiếu giá trị thực tế (<code>actual_sales = null</code>).
                    Biểu đồ ngắt đoạn tại ngày thiếu và không nội suy hoặc thay thế bằng 0.
                  </div>
                )}

                {!anySeriesVisible ? (
                  <div className="flex h-72 items-center justify-center rounded-xl border border-dashed border-slate-200 bg-slate-50/60 p-4 text-sm text-slate-600">
                    Đang ẩn cả 3 chuỗi dữ liệu. Bật lại ít nhất một nút chuỗi ở phía trên để hiển thị biểu đồ.
                  </div>
                ) : (
                  <div className="h-80 w-full min-w-0">
                    <ResponsiveContainer width="100%" height="100%">
                      <ComposedChart
                        data={d.points}
                        margin={{ top: 10, right: 16, left: 0, bottom: 4 }}
                        onClick={(chartState) => {
                          const clickedDate = chartState?.activeLabel;
                          if (clickedDate && DATES.includes(clickedDate)) {
                            setDate(clickedDate);
                          }
                        }}
                      >
                        <defs>
                          <linearGradient id="lightgbmAreaGradient" x1="0" y1="0" x2="0" y2="1">
                            <stop offset="5%" stopColor="#2563EB" stopOpacity={0.18} />
                            <stop offset="95%" stopColor="#2563EB" stopOpacity={0.01} />
                          </linearGradient>
                        </defs>
                        <CartesianGrid stroke="#F1F5F9" strokeDasharray="3 3" vertical={false} />
                        <XAxis
                          dataKey="date"
                          tickFormatter={(v) => displayDate(v).slice(0, 5)}
                          minTickGap={20}
                          tick={{ fill: '#64748B', fontSize: 12 }}
                          axisLine={{ stroke: '#E2E8F0' }}
                          tickLine={false}
                        />
                        <YAxis
                          domain={[0, 'auto']}
                          tickFormatter={(value) => number(value)}
                          tick={{ fill: '#64748B', fontSize: 12 }}
                          axisLine={false}
                          tickLine={false}
                          width={44}
                        />
                        <Tooltip filterNull={false} content={<ForecastTooltip visible={visible} />} />
                        <ReferenceLine
                          x={selectedPoint.date}
                          stroke="#0D9488"
                          strokeDasharray="3 3"
                          strokeWidth={1.5}
                        />
                        {visible.lightgbm && (
                          <Area
                            type="linear"
                            dataKey="lightgbm"
                            name="LightGBM_B_Price"
                            stroke="#2563EB"
                            strokeWidth={2.4}
                            fill="url(#lightgbmAreaGradient)"
                            dot={false}
                            activeDot={{ r: 5, fill: '#2563EB', stroke: '#FFFFFF', strokeWidth: 2 }}
                            isAnimationActive={false}
                          />
                        )}
                        {visible.mean28 && (
                          <Line
                            type="linear"
                            dataKey="mean28"
                            name="Mean28"
                            stroke="#0D9488"
                            strokeWidth={2.2}
                            strokeDasharray="6 4"
                            dot={false}
                            activeDot={{ r: 4.5, fill: '#0D9488', stroke: '#FFFFFF', strokeWidth: 2 }}
                            isAnimationActive={false}
                          />
                        )}
                        {visible.actual_sales && (
                          <Line
                            type="linear"
                            dataKey="actual_sales"
                            name="Thực tế"
                            stroke="#64748B"
                            strokeWidth={2}
                            connectNulls={false}
                            dot={{ r: 3, fill: '#94A3B8', stroke: '#64748B', strokeWidth: 1.2 }}
                            activeDot={{ r: 5, fill: '#64748B', stroke: '#FFFFFF', strokeWidth: 2 }}
                            isAnimationActive={false}
                          />
                        )}
                      </ComposedChart>
                    </ResponsiveContainer>
                  </div>
                )}
              </Panel>

              {/* Date Selector & Cross-Page Sync Card */}
              <Panel
                title="Chọn ngày xem chi tiết & đồng bộ SHAP Local"
                subtitle="Chọn ngày để xem giá trị và giải thích SHAP tương ứng. Biểu đồ vẫn hiển thị đủ 28 ngày."
              >
                <div className="grid gap-4 md:grid-cols-12 md:items-end">
                  <DateFilter className="md:col-span-5" />
                  <div className="flex flex-wrap items-center gap-2 md:col-span-7 md:justify-end">
                    <button
                      type="button"
                      className="button-secondary"
                      disabled={currentDateIndex <= 0}
                      onClick={() => currentDateIndex > 0 && setDate(DATES[currentDateIndex - 1])}
                    >
                      Ngày trước
                    </button>
                    <button
                      type="button"
                      className="button-secondary"
                      disabled={currentDateIndex >= DATES.length - 1}
                      onClick={() => currentDateIndex < DATES.length - 1 && setDate(DATES[currentDateIndex + 1])}
                    >
                      Ngày sau
                    </button>
                    <Link to="/explain" className="button">
                      <span>Mở SHAP Local ({displayDate(date)})</span>
                      <ArrowRightIcon className="h-4 w-4" />
                    </Link>
                  </div>
                </div>
              </Panel>

              {/* Full 28-Row Table */}
              <Panel
                title="Bảng dữ liệu chi tiết 28 ngày"
                subtitle="Hiển thị đầy đủ 28 ngày theo thứ tự API (không phân trang); hỗ trợ thao tác bàn phím và đọc dữ liệu thay thế biểu đồ."
                right={
                  <span className="inline-flex rounded-full bg-slate-100 px-2.5 py-1 text-xs font-semibold text-slate-700 tabular-nums">
                    {d.points.length} / 28 dòng
                  </span>
                }
              >
                <DataTable
                  rows={d.points}
                  rowKey={(r) => r.date}
                  columns={tableColumns}
                  highlightRow={(r) => r.date === date}
                  onRowClick={(r) => setDate(r.date)}
                  caption={`Bảng dự báo 28 ngày cho ${d.store_id} / ${d.item_id}`}
                />
              </Panel>
            </div>
          );
        }}
      </RequestState>
    </div>
  );
}
