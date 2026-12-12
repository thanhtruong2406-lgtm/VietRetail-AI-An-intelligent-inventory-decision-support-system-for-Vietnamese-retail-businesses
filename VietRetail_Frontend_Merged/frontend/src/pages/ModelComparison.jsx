// Frontend B: comparison KPIs and charts using API metrics without recomputation.
import { useCallback, useState } from 'react';
import {
  ResponsiveContainer,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ReferenceLine,
  Cell,
} from 'recharts';
import { useApp } from '../context/AppContext.jsx';
import { useRequest } from '../hooks/useRequest.js';
import { RequestState } from '../components/States.jsx';
import { PageHeading, Panel, DataTable, metricColumns } from '../components/Common.jsx';
import { comparisonParams, pairReady, number, percent } from '../utils/contract.js';

const SCOPE_LABELS = {
  all: 'Toàn hệ thống',
  store: 'Theo cửa hàng',
  sku: 'Theo SKU tại cửa hàng',
};

const MODEL_COLORS = {
  Mean28: '#0D9488',
  LightGBM_B_Price: '#2563EB',
};

export default function ModelComparison() {
  const { api, selection } = useApp();
  const [choice, setChoice] = useState(null);
  const scope = choice ?? (pairReady(selection) ? 'sku' : 'all');
  const params = comparisonParams(scope, selection);
  const store = params?.store_id;
  const item = params?.item_id;

  const result = useRequest(
    JSON.stringify(['comparison', scope, store, item]),
    useCallback((s) => api.comparison({ store_id: store, item_id: item }, s), [api, store, item]),
    params !== null
  );

  return (
    <>
      <PageHeading
        owner="Frontend B"
        title="So sánh mô hình"
        description="Các metric lấy từ API, không tính lại trong giao diện. Bias dương là dự báo thừa; WAPE không giới hạn ở 100%."
      />

      <Panel title="Phạm vi đánh giá">
        <div className="max-w-xs">
          <label htmlFor="scope" className="field-label">
            Phạm vi
          </label>
          <select id="scope" value={scope} onChange={(e) => setChoice(e.target.value)}>
            <option value="all">Toàn hệ thống</option>
            <option value="store">Cửa hàng</option>
            <option value="sku">SKU tại cửa hàng</option>
          </select>
        </div>

        <div className="mt-4">
          <RequestState result={result} idleMessage="Chọn đủ cửa hàng / SKU cho phạm vi này">
            {(d) => {
              const mean28 = d.metrics.find((m) => m.model === 'Mean28');
              const lgbm = d.metrics.find((m) => m.model === 'LightGBM_B_Price');

              const errorChartData = [
                {
                  metric: 'MAE (SP)',
                  Mean28: mean28?.mae ?? null,
                  LightGBM_B_Price: lgbm?.mae ?? null,
                },
                {
                  metric: 'RMSE (SP)',
                  Mean28: mean28?.rmse ?? null,
                  LightGBM_B_Price: lgbm?.rmse ?? null,
                },
              ];

              const hasWape = d.metrics.some((m) => m.wape_pct != null);
              const wapeChartData = d.metrics.map((m) => ({
                model: m.model,
                wape_pct: m.wape_pct,
              }));

              const biasChartData = d.metrics.map((m) => ({
                model: m.model,
                bias: m.bias,
              }));

              return (
                <div className="space-y-6">
                  <p className="text-sm text-slate-600">
                    Đang xem:{' '}
                    <strong className="text-slate-900">{SCOPE_LABELS[d.scope] ?? d.scope}</strong>
                    {d.store_id ? ` · ${d.store_id}` : ''}
                    {d.item_id ? ` / ${d.item_id}` : ''}
                  </p>

                  {/* Thẻ KPI tóm tắt 2 mô hình */}
                  <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
                    {d.metrics.map((m) => (
                      <div
                        key={m.model}
                        className="rounded-lg border border-slate-200 bg-slate-50 p-4"
                      >
                        <div className="flex items-center justify-between">
                          <span className="font-semibold text-slate-900">{m.model}</span>
                          <span
                            className="h-2.5 w-2.5 rounded-full"
                            style={{ backgroundColor: MODEL_COLORS[m.model] ?? '#64748B' }}
                          />
                        </div>
                        <dl className="mt-3 grid grid-cols-2 gap-3 text-sm">
                          <div>
                            <dt className="text-xs text-slate-500">MAE (SP)</dt>
                            <dd className="font-medium text-slate-900">{number(m.mae)}</dd>
                          </div>
                          <div>
                            <dt className="text-xs text-slate-500">RMSE (SP)</dt>
                            <dd className="font-medium text-slate-900">{number(m.rmse)}</dd>
                          </div>
                          <div>
                            <dt className="text-xs text-slate-500">WAPE (%)</dt>
                            <dd className="font-medium text-slate-900">{percent(m.wape_pct)}</dd>
                          </div>
                          <div>
                            <dt className="text-xs text-slate-500">Bias (SP)</dt>
                            <dd className="font-medium text-slate-900">{number(m.bias)}</dd>
                          </div>
                        </dl>
                      </div>
                    ))}
                  </div>

                  {/* Biểu đồ MAE/RMSE, WAPE và Bias */}
                  <div className="grid grid-cols-1 gap-6 lg:grid-cols-3">
                    <div className="rounded-lg border border-slate-200 p-4">
                      <h3 className="mb-2 text-sm font-semibold text-slate-800">
                        Sai số MAE &amp; RMSE (SP)
                      </h3>
                      <div className="h-64 w-full min-w-0">
                        <ResponsiveContainer width="100%" height="100%">
                          <BarChart data={errorChartData}>
                            <CartesianGrid strokeDasharray="3 3" />
                            <XAxis dataKey="metric" />
                            <YAxis />
                            <Tooltip formatter={(v) => `${number(v)} SP`} />
                            <Legend />
                            <Bar
                              dataKey="Mean28"
                              name="Mean28"
                              fill={MODEL_COLORS.Mean28}
                              radius={[4, 4, 0, 0]}
                            />
                            <Bar
                              dataKey="LightGBM_B_Price"
                              name="LightGBM_B_Price"
                              fill={MODEL_COLORS.LightGBM_B_Price}
                              radius={[4, 4, 0, 0]}
                            />
                          </BarChart>
                        </ResponsiveContainer>
                      </div>
                    </div>

                    <div className="rounded-lg border border-slate-200 p-4">
                      <h3 className="mb-2 text-sm font-semibold text-slate-800">
                        Sai số phần trăm WAPE (%)
                      </h3>
                      {hasWape ? (
                        <div className="h-64 w-full min-w-0">
                          <ResponsiveContainer width="100%" height="100%">
                            <BarChart data={wapeChartData}>
                              <CartesianGrid strokeDasharray="3 3" />
                              <XAxis dataKey="model" />
                              <YAxis />
                              <Tooltip formatter={(v) => percent(v)} />
                              <Bar dataKey="wape_pct" name="WAPE (%)" radius={[4, 4, 0, 0]}>
                                {wapeChartData.map((entry) => (
                                  <Cell
                                    key={entry.model}
                                    fill={MODEL_COLORS[entry.model] ?? '#64748B'}
                                  />
                                ))}
                              </Bar>
                            </BarChart>
                          </ResponsiveContainer>
                        </div>
                      ) : (
                        <div className="flex h-64 items-center justify-center rounded-lg bg-slate-50 p-4 text-center text-sm text-slate-600">
                          WAPE: Không xác định (tổng doanh số quan sát bằng 0).
                        </div>
                      )}
                    </div>

                    <div className="rounded-lg border border-slate-200 p-4">
                      <h3 className="mb-2 text-sm font-semibold text-slate-800">
                        Độ lệch dự báo — Bias (SP)
                      </h3>
                      <div className="h-64 w-full min-w-0">
                        <ResponsiveContainer width="100%" height="100%">
                          <BarChart data={biasChartData}>
                            <CartesianGrid strokeDasharray="3 3" />
                            <XAxis dataKey="model" />
                            <YAxis />
                            <Tooltip formatter={(v) => `${number(v)} SP`} />
                            <ReferenceLine y={0} stroke="#475569" strokeDasharray="3 3" />
                            <Bar dataKey="bias" name="Bias (SP)" radius={[4, 4, 0, 0]}>
                              {biasChartData.map((entry) => (
                                <Cell
                                  key={entry.model}
                                  fill={MODEL_COLORS[entry.model] ?? '#64748B'}
                                />
                              ))}
                            </Bar>
                          </BarChart>
                        </ResponsiveContainer>
                      </div>
                      <p className="mt-2 text-xs text-slate-500">
                        Bias &gt; 0: dự báo thừa; Bias &lt; 0: dự báo thiếu.
                      </p>
                    </div>
                  </div>

                  {/* Bảng số liệu chi tiết */}
                  <div>
                    <h3 className="mb-2 text-sm font-semibold text-slate-800">
                      Bảng số liệu chi tiết
                    </h3>
                    <DataTable rows={d.metrics} columns={metricColumns} rowKey={(r) => r.model} />
                  </div>
                </div>
              );
            }}
          </RequestState>
        </div>
      </Panel>
    </>
  );
}
