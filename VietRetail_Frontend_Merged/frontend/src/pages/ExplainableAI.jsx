// Frontend B: SHAP global & local visualizations, keeping signed contributions and raw output.
import { useCallback, useState } from 'react';
import {
  ResponsiveContainer,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ReferenceLine,
  Cell,
} from 'recharts';
import { useApp } from '../context/AppContext.jsx';
import { useRequest } from '../hooks/useRequest.js';
import { RequestState } from '../components/States.jsx';
import { PageHeading, Panel, DataTable } from '../components/Common.jsx';
import { DateFilter } from '../components/Filters.jsx';
import { number, displayDate, pairReady } from '../utils/contract.js';

function LocalTooltip({ active, payload }) {
  if (!active || !payload?.length) return null;
  const row = payload[0].payload;
  const inputDisplay =
    typeof row.input_value === 'number'
      ? number(row.input_value, 4)
      : row.input_value ?? 'Không xác định';

  return (
    <div className="rounded-lg border border-slate-200 bg-white p-2.5 text-xs shadow-md">
      <p className="font-semibold text-slate-900">{row.feature}</p>
      <p className="mt-1 text-slate-600">Giá trị đầu vào: {inputDisplay}</p>
      <p className="font-medium text-slate-900">Đóng góp SHAP: {number(row.shap_value, 5)}</p>
    </div>
  );
}

export default function ExplainableAI() {
  const { api, selection } = useApp();
  const { store_id, item_id, date } = selection;
  const [showAllGlobal, setShowAllGlobal] = useState(false);
  const [showAllLocal, setShowAllLocal] = useState(false);

  const global = useRequest(
    'shap:global',
    useCallback((s) => api.globalExplanation(s), [api])
  );
  const local = useRequest(
    JSON.stringify(['shap:local', store_id, item_id, date]),
    useCallback(
      (s) => api.localExplanation(store_id, item_id, date, s),
      [api, store_id, item_id, date]
    ),
    pairReady(selection)
  );

  return (
    <>
      <PageHeading
        owner="Frontend B"
        title="Explainable AI"
        description="SHAP giải thích đầu ra mô hình LightGBM_B_Price, không chứng minh quan hệ nhân quả."
      />

      {/* KHỐI 1: SHAP GLOBAL */}
      <Panel title="SHAP Global — Tầm quan trọng đặc trưng toàn cục">
        <RequestState result={global}>
          {(d) => {
            const visibleFeatures = showAllGlobal ? d.features : d.features.slice(0, 10);
            const chartHeight = Math.max(260, visibleFeatures.length * 28);

            return (
              <div className="space-y-4">
                <div className="flex flex-wrap items-center justify-between gap-2 text-sm text-slate-600">
                  <p>
                    Mẫu đánh giá:{' '}
                    <strong className="text-slate-900">{number(d.sample_size, 0)}</strong> quan sát ·
                    Không phụ thuộc bộ lọc SKU.
                  </p>
                  <button
                    type="button"
                    className="button"
                    onClick={() => setShowAllGlobal((v) => !v)}
                  >
                    {showAllGlobal ? 'Thu gọn Top 10' : `Xem đủ ${d.features.length} đặc trưng`}
                  </button>
                </div>

                <div className="w-full min-w-0" style={{ height: chartHeight }}>
                  <ResponsiveContainer width="100%" height="100%">
                    <BarChart
                      data={visibleFeatures}
                      layout="vertical"
                      margin={{ top: 4, right: 16, left: 4, bottom: 4 }}
                    >
                      <CartesianGrid strokeDasharray="3 3" />
                      <XAxis type="number" />
                      <YAxis
                        type="category"
                        dataKey="feature"
                        width={135}
                        tick={{ fontSize: 11 }}
                      />
                      <Tooltip
                        formatter={(v, _name, props) => [
                          `${number(v, 5)} (Mean signed: ${number(
                            props.payload.mean_signed_shap,
                            5
                          )})`,
                          'Mean |SHAP|',
                        ]}
                      />
                      <Bar dataKey="mean_abs_shap" name="Mean |SHAP|" radius={[0, 4, 4, 0]}>
                        {visibleFeatures.map((entry) => (
                          <Cell
                            key={entry.feature}
                            fill={entry.mean_signed_shap >= 0 ? '#0D9488' : '#64748B'}
                          />
                        ))}
                      </Bar>
                    </BarChart>
                  </ResponsiveContainer>
                </div>
                <p className="text-xs text-slate-500">
                  Màu xanh ngọc: tác động trung bình dương; màu xám: tác động trung bình âm.
                </p>
              </div>
            );
          }}
        </RequestState>
      </Panel>

      {/* KHỐI 2: SHAP LOCAL */}
      <Panel title="SHAP Local — Giải thích theo SKU và ngày">
        <div className="max-w-xs">
          <DateFilter />
        </div>

        <div className="mt-4">
          <RequestState
            result={local}
            idleMessage="Chọn cửa hàng và SKU để xem giải thích Local"
          >
            {(d) => {
              const visibleContribs = showAllLocal
                ? d.contributions
                : d.contributions.slice(0, 12);
              const chartHeight = Math.max(280, visibleContribs.length * 28);

              return (
                <div className="space-y-4">
                  <p className="text-sm text-slate-600">
                    {d.store_id} / {d.item_id} · Ngày{' '}
                    <strong className="text-slate-900">{displayDate(d.date)}</strong>
                  </p>

                  {/* 3 thẻ tóm tắt Base -> Raw -> Prediction */}
                  <div className="grid grid-cols-1 gap-3 sm:grid-cols-3">
                    <div className="rounded-lg border border-slate-200 bg-slate-50 p-3">
                      <p className="text-xs text-slate-500">Base value (giá trị nền)</p>
                      <p className="mt-1 text-lg font-semibold text-slate-900">
                        {number(d.base_value, 4)}
                      </p>
                    </div>
                    <div className="rounded-lg border border-slate-200 bg-slate-50 p-3">
                      <p className="text-xs text-slate-500">Raw prediction (trước clipping)</p>
                      <p className="mt-1 text-lg font-semibold text-slate-900">
                        {number(d.raw_prediction, 4)}
                      </p>
                    </div>
                    <div className="rounded-lg border border-slate-200 bg-slate-50 p-3">
                      <p className="text-xs text-slate-500">Dự báo cuối (khớp Forecast)</p>
                      <p className="mt-1 text-lg font-semibold text-[#2563EB]">
                        {number(d.prediction, 4)}
                      </p>
                    </div>
                  </div>

                  {d.raw_prediction < 0 && (
                    <div className="rounded-lg border border-amber-200 bg-amber-50 p-3 text-sm text-amber-800">
                      Đầu ra thô âm ({number(d.raw_prediction, 4)}) đã được chặn về 0 ở bước dự
                      báo cuối. Biểu đồ đóng góp bên dưới giải thích giá trị raw, không cắt SHAP âm.
                    </div>
                  )}

                  <div className="flex flex-wrap items-center justify-between gap-2">
                    <span className="text-xs text-slate-500">
                      Xanh dương: đẩy dự báo tăng · Đỏ: đẩy dự báo giảm
                    </span>
                    <button
                      type="button"
                      className="button"
                      onClick={() => setShowAllLocal((v) => !v)}
                    >
                      {showAllLocal
                        ? 'Thu gọn Top 12'
                        : `Xem đủ ${d.contributions.length} đặc trưng`}
                    </button>
                  </div>

                  <div className="w-full min-w-0" style={{ height: chartHeight }}>
                    <ResponsiveContainer width="100%" height="100%">
                      <BarChart
                        data={visibleContribs}
                        layout="vertical"
                        margin={{ top: 4, right: 16, left: 4, bottom: 4 }}
                      >
                        <CartesianGrid strokeDasharray="3 3" />
                        <XAxis type="number" />
                        <YAxis
                          type="category"
                          dataKey="feature"
                          width={135}
                          tick={{ fontSize: 11 }}
                        />
                        <Tooltip content={<LocalTooltip />} />
                        <ReferenceLine x={0} stroke="#334155" />
                        <Bar dataKey="shap_value" name="SHAP value">
                          {visibleContribs.map((entry) => (
                            <Cell
                              key={entry.feature}
                              fill={entry.shap_value >= 0 ? '#2563EB' : '#E11D48'}
                            />
                          ))}
                        </Bar>
                      </BarChart>
                    </ResponsiveContainer>
                  </div>

                  <details className="rounded-lg border border-slate-200 p-3">
                    <summary className="cursor-pointer text-sm font-medium text-slate-800">
                      Xem bảng giá trị đầu vào và đóng góp chi tiết ({d.contributions.length} đặc
                      trưng)
                    </summary>
                    <div className="mt-3">
                      <DataTable
                        rows={d.contributions}
                        rowKey={(r) => r.feature}
                        columns={[
                          { key: 'feature', label: 'Đặc trưng' },
                          {
                            key: 'input_value',
                            label: 'Giá trị đầu vào',
                            format: (v) =>
                              typeof v === 'number' ? number(v, 5) : v ?? 'Không xác định',
                          },
                          {
                            key: 'shap_value',
                            label: 'Đóng góp có dấu',
                            format: (v) => number(v, 5),
                          },
                        ]}
                      />
                    </div>
                  </details>
                </div>
              );
            }}
          </RequestState>
        </div>
      </Panel>
    </>
  );
}
