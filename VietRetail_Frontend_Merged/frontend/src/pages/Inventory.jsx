// Frontend B: inventory simulation cards/charts; never reimplement inventory formulas.
import { useCallback } from 'react';
import {
  ResponsiveContainer,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
} from 'recharts';
import { useApp } from '../context/AppContext.jsx';
import { useRequest } from '../hooks/useRequest.js';
import { RequestState } from '../components/States.jsx';
import { PageHeading, Panel, DataTable } from '../components/Common.jsx';
import { number, percent, pairReady } from '../utils/contract.js';

function InventoryRecommendation({ results, parameters }) {
  const chartData = results.map((r) => ({
    model: r.model,
    initial_inventory: r.initial_inventory,
    order_qty: r.order_qty,
  }));

  return (
    <div className="space-y-4">
      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
        {results.map((r) => (
          <div key={r.model} className="rounded-lg border border-slate-200 bg-slate-50 p-4">
            <div className="flex items-center justify-between">
              <span className="font-semibold text-slate-900">{r.model}</span>
              <span className="rounded bg-slate-200 px-2 py-0.5 text-xs text-slate-700">
                Đặt 1 lần đầu kỳ
              </span>
            </div>
            <div className="mt-3 grid grid-cols-2 gap-3">
              <div>
                <p className="text-xs text-slate-500">Tồn đầu kỳ giả định (I0)</p>
                <p className="text-lg font-semibold text-slate-900">
                  {number(r.initial_inventory, 0)} SP
                </p>
              </div>
              <div>
                <p className="text-xs text-slate-500">Gợi ý lượng nhập (Q)</p>
                <p className="text-lg font-bold text-[#0D9488]">{number(r.order_qty, 0)} SP</p>
              </div>
            </div>
          </div>
        ))}
      </div>

      <div className="rounded-lg border border-slate-200 p-4">
        <h3 className="mb-2 text-sm font-semibold text-slate-800">
          So sánh lượng tồn đầu và lượng đặt hàng đề xuất (SP)
        </h3>
        <div className="h-56 w-full min-w-0">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={chartData}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="model" />
              <YAxis />
              <Tooltip formatter={(v) => `${number(v, 0)} SP`} />
              <Legend />
              <Bar
                dataKey="initial_inventory"
                name="Tồn đầu (I0)"
                fill="#94A3B8"
                radius={[4, 4, 0, 0]}
              />
              <Bar dataKey="order_qty" name="Gợi ý nhập (Q)" fill="#0D9488" radius={[4, 4, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>
        <p className="mt-2 text-xs text-slate-500">
          Lượng đặt Q được tính từ đường dự báo và kịch bản {parameters.scenario_id} (Lead time{' '}
          {parameters.lead_time} ngày, Safety {parameters.safety_days} ngày), độc lập với doanh số
          thực tế tương lai.
        </p>
      </div>
    </div>
  );
}

const columns = [
  { key: 'model', label: 'Mô hình' },
  ...Object.entries({
    initial_inventory: 'Tồn đầu (SP)',
    order_qty: 'Lượng đặt (SP)',
    demand_proxy: 'Nhu cầu proxy (SP)',
    fulfilled: 'Đáp ứng (SP)',
    unmet: 'Thiếu (SP)',
    end_stock: 'Tồn cuối (SP)',
    stockout_days: 'Ngày thiếu hàng',
    fill_rate_pct: 'Fill rate (%)',
    holding_cost_total: 'Chi phí lưu kho',
    shortage_cost_total: 'Chi phí thiếu',
    total_cost: 'Tổng chi phí giả định',
  }).map(([key, label]) => ({
    key,
    label,
    format: key === 'fill_rate_pct' ? percent : number,
  })),
];

export default function Inventory() {
  const { api, selection, setScenario } = useApp();
  const { store_id, item_id, scenario_id } = selection;

  const scenarios = useRequest(
    'scenarios',
    useCallback((s) => api.scenarios(s), [api])
  );

  const ready =
    pairReady(selection) &&
    scenarios.status === 'success' &&
    scenarios.data.scenarios.some((x) => x.scenario_id === scenario_id);

  const simulation = useRequest(
    JSON.stringify(['inventory', store_id, item_id, scenario_id]),
    useCallback(
      (s) => api.simulate(store_id, item_id, scenario_id, s),
      [api, store_id, item_id, scenario_id]
    ),
    ready
  );

  return (
    <>
      <PageHeading
        owner="Frontend B"
        title="Mô phỏng tồn kho"
        description="Đặt hàng một lần đầu kỳ. Doanh số quan sát chỉ là proxy nhu cầu. Chi phí là đơn vị giả định, không phải VND hoặc USD."
      />

      <Panel title="Kịch bản nghiên cứu">
        <RequestState result={scenarios}>
          {(d) => {
            const active = d.scenarios.find((x) => x.scenario_id === scenario_id);
            return (
              <div className="flex flex-col gap-4 sm:flex-row sm:items-end sm:justify-between">
                <div className="w-full max-w-xs">
                  <label htmlFor="scenario" className="field-label">
                    Kịch bản
                  </label>
                  <select
                    id="scenario"
                    value={scenario_id}
                    onChange={(e) => setScenario(e.target.value)}
                  >
                    {d.scenarios.map((x) => (
                      <option key={x.scenario_id} value={x.scenario_id}>
                        {x.scenario_id}
                      </option>
                    ))}
                  </select>
                </div>

                {active && (
                  <div className="flex flex-wrap gap-2 text-xs text-slate-700">
                    <span className="rounded-md bg-slate-100 px-2.5 py-1.5">
                      Lead time: <strong>{active.lead_time}</strong> ngày
                    </span>
                    <span className="rounded-md bg-slate-100 px-2.5 py-1.5">
                      Safety: <strong>{active.safety_days}</strong> ngày
                    </span>
                    <span className="rounded-md bg-slate-100 px-2.5 py-1.5">
                      Holding: <strong>{number(active.holding_cost)}</strong> đv/SP/ngày
                    </span>
                    <span className="rounded-md bg-slate-100 px-2.5 py-1.5">
                      Shortage: <strong>{number(active.shortage_cost)}</strong> đv/SP thiếu
                    </span>
                  </div>
                )}
              </div>
            );
          }}
        </RequestState>
      </Panel>

      <Panel title="Gợi ý nhập hàng &amp; Kết quả mô phỏng hồi cứu">
        <RequestState
          result={simulation}
          idleMessage="Chọn cửa hàng, SKU và kịch bản hợp lệ"
        >
          {(d) => (
            <div className="space-y-6">
              <InventoryRecommendation results={d.results} parameters={d.parameters} />

              <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
                <div className="rounded-lg border border-slate-200 p-4">
                  <h3 className="mb-2 text-sm font-semibold text-slate-800">
                    Mức độ đáp ứng nhu cầu proxy (SP)
                  </h3>
                  <div className="h-64 w-full min-w-0">
                    <ResponsiveContainer width="100%" height="100%">
                      <BarChart data={d.results}>
                        <CartesianGrid strokeDasharray="3 3" />
                        <XAxis dataKey="model" />
                        <YAxis />
                        <Tooltip formatter={(v) => `${number(v)} SP`} />
                        <Legend />
                        <Bar dataKey="fulfilled" stackId="a" name="Đáp ứng (SP)" fill="#0D9488" />
                        <Bar dataKey="unmet" stackId="a" name="Thiếu hụt (SP)" fill="#E11D48" />
                      </BarChart>
                    </ResponsiveContainer>
                  </div>
                  <div className="mt-2 flex flex-wrap gap-4 text-xs text-slate-600">
                    {d.results.map((r) => (
                      <span key={r.model}>
                        {r.model}: Fill rate <strong>{percent(r.fill_rate_pct)}</strong> · Thiếu{' '}
                        <strong>{r.stockout_days}</strong>/28 ngày
                      </span>
                    ))}
                  </div>
                </div>

                <div className="rounded-lg border border-slate-200 p-4">
                  <h3 className="mb-2 text-sm font-semibold text-slate-800">
                    Cơ cấu chi phí giả định (đơn vị giả định)
                  </h3>
                  <div className="h-64 w-full min-w-0">
                    <ResponsiveContainer width="100%" height="100%">
                      <BarChart data={d.results}>
                        <CartesianGrid strokeDasharray="3 3" />
                        <XAxis dataKey="model" />
                        <YAxis />
                        <Tooltip formatter={(v) => number(v)} />
                        <Legend />
                        <Bar
                          dataKey="holding_cost_total"
                          stackId="cost"
                          name="Chi phí lưu kho"
                          fill="#2563EB"
                        />
                        <Bar
                          dataKey="shortage_cost_total"
                          stackId="cost"
                          name="Chi phí thiếu hàng"
                          fill="#F59E0B"
                        />
                      </BarChart>
                    </ResponsiveContainer>
                  </div>
                  <p className="mt-2 text-xs text-slate-500">
                    Chi phí chỉ dùng để so sánh tương đối giữa các kịch bản và mô hình (không phải
                    VND/USD).
                  </p>
                </div>
              </div>

              <DataTable rows={d.results} columns={columns} rowKey={(r) => r.model} />
            </div>
          )}
        </RequestState>
      </Panel>
    </>
  );
}
