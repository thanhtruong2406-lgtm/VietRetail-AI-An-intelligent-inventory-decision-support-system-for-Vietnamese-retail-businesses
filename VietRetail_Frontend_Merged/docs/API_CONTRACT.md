# VietRetail AI — API Contract V1.1

**Phiên bản hợp đồng:** 1.1.0 | **Ngày:** 02/12/2026 | **Trạng thái:** DRAFT — chờ trưởng nhóm phê duyệt.

Tài liệu này là quy định giao tiếp đề xuất giữa FastAPI và React. `openapi.json` là đặc tả máy đọc đi kèm, `examples.json` chỉ chứa ví dụ synthetic. Không sử dụng Mock V1 cũ để phát triển theo V1.1: cần cập nhật server và kiểm thử ở bước kế tiếp. Giữ nguyên prefix `/api/v1`; không nhầm version hợp đồng với Research Release V1.

## 1. Phạm vi cố định

| Mục | Quy định |
|---|---|
| Nguồn | Walmart M5, `sales_train_validation.csv`, `calendar.csv`, `sell_prices.csv` |
| Research release | `vietretail_research_v1_20261202` |
| Target | Số lượng bán quan sát; không phải nhu cầu tiềm ẩn đã xác minh |
| Origin | d_1885, 2016-03-27 |
| Horizon | 28 ngày, d_1886–d_1913, 2016-03-28–2016-04-24 |
| Model | `Mean28`, `LightGBM_B_Price` |
| Chế độ | Historical Replay; không dự báo thời gian thực |
| Tồn kho | Một lần đặt hàng đầu kỳ; 7 kịch bản có sẵn |
| Không thuộc phạm vi | Train lại, đổi feature, tối ưu mô hình, POS, nhập dữ liệu shop riêng, tự động đặt hàng, kịch bản tự do |

## 2. Giao tiếp và dữ liệu

- Backend `http://localhost:8000`, Frontend `http://localhost:5173` (hoặc 127.0.0.1); Backend cho phép CORS hai origin dev tương ứng. Frontend `.env`: `VITE_API_BASE_URL=http://localhost:8000/api/v1`. Vite phải chạy đúng port đã thống nhất hoặc cập nhật CORS có kiểm soát.
- HTTP GET/POST, `Content-Type: application/json` cho POST, snake_case, UTF-8, ngày ISO YYYY-MM-DD (không chuyển múi giờ). Số là JSON number hữu hạn; không NaN/Infinity; không làm tròn ở Backend trừ công thức nghiên cứu. ID là string phân biệt hoa thường; rỗng/toàn khoảng trắng bị từ chối; không tự sửa ID.
- Tất cả response nghiệp vụ bắt buộc có `data_mode` (`mock` hoặc `historical_replay`), `research_release`, `origin`, `horizon`, `start_date`, `end_date`. Metadata phải được khai báo rõ, không mặc định mock. Trong mock, release là phiên bản đích của contract, không phải nguồn số liệu. Không trộn hai chế độ trong cùng phiên làm việc; UI hiện nhãn nguồn. Health chỉ có `status`, `data_mode`, `contract_version`.
- Các response có đầy đủ trường, kể cả trường nullable; dùng `null` khi không xác định theo schema. Không đổi null thành 0. Dữ liệu không có cả kết quả: 404 `DATA_UNAVAILABLE` hoặc mã chuyên biệt. Dịch vụ chưa sẵn sàng: 503. Không trả success giả, không fallback sang mock.
- SKU được định danh theo cặp `store_id` + `item_id`. Danh mục toàn bộ 10 store, 3049 sản phẩm/store, 30490 chuỗi ở M5; mock có danh mục synthetic nhỏ. Không dùng `item_id` đơn lẻ để lấy forecast. Danh sách products trả toàn bộ của store, không phân trang ở V1.1; FE tìm kiếm trên danh sách.

## 3. Danh sách endpoint và trách nhiệm hiển thị

| Method | Endpoint (sau /api/v1) | Request | Response schema | Trang |
|---|---|---|---|---|
| GET | /health | Không | Health | App shell |
| GET | /overview | Không | Overview | Overview |
| GET | /stores | Không | StoresResponse | Bộ lọc chung |
| GET | /products | store_id | ProductsResponse | Bộ lọc chung |
| GET | /forecast | store_id, item_id | Forecast | Forecast |
| GET | /models/comparison | store_id?, item_id? | Comparison | Comparison, KPI Overview (scope all) |
| GET | /explain/global | Không | GlobalExplanation | Explainable AI |
| GET | /explain/local | store_id, item_id, date | LocalExplanation | Explainable AI |
| GET | /inventory/scenarios | Không | Scenarios | Inventory |
| POST | /inventory/simulate | JSON store_id, item_id, scenario_id (mặc định Base) | Simulation | Inventory |

`?` nghĩa là tùy chọn, bỏ hẳn query nếu không có giá trị (không truyền chuỗi null/undefined). Query URL-encode bằng URLSearchParams. Không truyền tùy chọn model/horizon/origin vào endpoint dự báo. GET không có body. POST simulation chỉ tính mô phỏng, không tạo đơn hàng hay thay đổi dữ liệu.

## 4. Response và quy tắc nghiệp vụ

### 4.1 Health, Overview, Stores, Products

- Health: `status=ok`, `data_mode`, `contract_version=1.1.0`. 200 khi service sẵn sàng theo chế độ công bố; 503 nếu tài nguyên cần thiết chưa sẵn sàng.
- Overview: `dataset`, `series_count`, `store_count`, `product_count` ngoài metadata; dataset mock = `SYNTHETIC_UI_FIXTURE`, thật = `Walmart M5`. Count là toàn danh mục, không lọc theo SKU. KPI hiệu suất tổng lấy comparison scope all, không hardcode.
- Stores: `stores[]` gồm `store_id`. Products: `products[]` gồm `item_id`, `store_id`, `cat_id`, `dept_id`. Thứ tự ID tăng dần, không trùng. Store không tồn tại 404. Sau khi đổi store, bỏ SKU cũ, lấy list mới rồi chọn SKU hợp lệ. Không tạo tên sản phẩm tiếng Việt giả từ mã M5.

### 4.2 Forecast

- `store_id`, `item_id`, `points[]` (đúng 28 phần tử, tăng dần và duy nhất theo date/day_number). Mỗi điểm: `date`, `day_number`, `actual_sales`, `mean28`, `lightgbm`.
- `actual_sales` là doanh số quan sát của holdout, không âm. Historical Replay M5 phải đầy đủ 28 actual; `null` chỉ hỗ trợ kiểm thử giao diện mock thiếu nhãn, không nội suy. Nếu kết quả thật không đầy đủ, trả DATA_UNAVAILABLE; không rút ngắn 28 ngày. Hai giá trị dự báo không âm, hữu hạn, không làm tròn tùy ý.
- Mean28 lấy trung bình d_1858–d_1885 và giữ cố định 28 ngày. LightGBM sử dụng booster `models/lightgbm/lightgbm_B_final_d1885.txt` cùng hàm `build_features_44` mục 4.4; không gọi `.fit()` trong Backend. Giữ mapping categorical, thứ tự feature, kiểu dữ liệu, quy tắc giá thiếu và clipping `max(raw,0)` giống notebook. Chỉ dùng lịch sử đến d_1885 và calendar có sẵn; actual holdout chỉ dùng để đánh giá hồi cứu.
- 22 feature: lag_28, lag_35, lag_56, rolling_mean_7, rolling_mean_28, rolling_std_28, day_of_week, month, is_weekend, event_flag_1, event_flag_2, snap, item_id, dept_id, cat_id, store_id, state_id, price_lag_28, price_lag_56, price_change_28_56, price_lag_28_missing, price_lag_56_missing. Thứ tự thực thi phải đối chiếu model và code gốc, không suy từ thứ tự biểu đồ SHAP.
- Nguồn chưa có bảng dự báo đầy đủ theo khóa; cần xuất hoặc tái suy luận không train, kiểm chứng với final test trước khi phục vụ. Khuyến nghị cache theo release/origin/store/item/date và lưu dữ liệu ứng dụng ngoài release.

### 4.3 Model Comparison

- `scope` = all nếu bỏ cả hai tham số; store nếu chỉ có store_id; sku nếu có cả hai. Chỉ item_id trả 422 INVALID_SCOPE. Response echo `store_id`, `item_id` (null nếu không áp dụng), `metrics[]` đúng 2 model, thứ tự Mean28 rồi LightGBM_B_Price; key `model`, `mae`, `rmse`, `wape_pct`, `bias`.
- Với sai số e=pred-actual, MAE=mean(abs(e)), RMSE=sqrt(mean(e²)), Bias=mean(e), WAPE=100*sum(abs(e))/sum(actual); null nếu tổng actual=0. Không giới hạn WAPE ở 100%. So sánh trên cùng tập quan sát; nếu dữ liệu thiếu actual thì trả DATA_UNAVAILABLE cho phạm vi yêu cầu, không âm thầm bỏ dòng. Không lấy trung bình WAPE các SKU để làm WAPE toàn hệ thống.
- Scope all/store dùng hoặc đối chiếu `final_test_44.csv`, `final_test_by_store_44.csv`; scope sku tính từ forecast. UI ghi rõ scope, đơn vị sản phẩm và %, Bias dương dự báo thừa. Không tuyên bố LightGBM thắng mọi tiêu chí. Không hiển thị WRMSSE như metric đã có.

### 4.4 SHAP Global và Local

- Global: `model=LightGBM_B_Price`, `scope=all`, `sample_size`, `features[]` đúng 22 tên duy nhất, sắp xếp mean_abs_shap giảm dần, mỗi phần tử `feature`, `mean_abs_shap`, `mean_signed_shap`. Nguồn thật `shap_global_45.csv`, mẫu 1400 quan sát (10 store × 20 chuỗi × 7 ngày). Không đổi theo bộ lọc SKU; mock sample_size có thể khác.
- Local: request store/item/date nằm trong replay; response echo ba khóa, `model=LightGBM_B_Price`, `base_value`, `raw_prediction`, `prediction`, `contributions[]` đủ 22 tên duy nhất. Mỗi phần tử `feature`, `input_value` (number/string/null), `shap_value` có dấu. Giá thiếu ghi null; input categorical là mã hoặc nhãn phân loại, không phải số lượng bán. Sắp xếp theo trị tuyệt đối SHAP giảm dần (tie theo tên).
- Dùng booster `pred_contrib=True` đúng feature row. `base_value + sum(shap_value) ≈ raw_prediction`; `prediction=max(0,raw_prediction)` và khớp trường lightgbm ở forecast cùng ngày. Không cắt SHAP âm. Nếu raw âm thì UI ghi rõ bước clipping; biểu đồ đóng góp giải thích raw, không ép tổng về prediction sau clipping. SHAP không chứng minh nhân quả.
- `shap_local_45.csv` chỉ giải thích một case, không được dùng chung cho mọi SKU. Ngày ngoài replay: DATE_NOT_SUPPORTED; không có giải thích đúng khóa: EXPLANATION_UNAVAILABLE. Nghiệm thu đầy đủ yêu cầu Local theo mọi lựa chọn hợp lệ.

### 4.5 Inventory Scenarios và Simulation

| scenario_id | lead_time (ngày) | safety_days | shortage_cost (đv chi phí/SP thiếu) |
|---|---:|---:|---:|
| Base | 7 | 2 | 5 |
| Lead_0 | 0 | 2 | 5 |
| Lead_14 | 14 | 2 | 5 |
| Safety_0 | 7 | 0 | 5 |
| Safety_4 | 7 | 4 | 5 |
| Penalty_2 | 7 | 2 | 2 |
| Penalty_10 | 7 | 2 | 10 |

Mọi kịch bản có `holding_cost=0.1` đơn vị chi phí/sản phẩm/ngày. GET trả `scenarios[]` theo thứ tự trên, mỗi phần tử chứa scenario_id, lead_time, safety_days, holding_cost, shortage_cost. Không thêm tham số tự do; enum sai trả 422.

POST body ví dụ synthetic: `{"store_id":"DEMO_STORE_1","item_id":"DEMO_SKU_1","scenario_id":"Base"}`. Response: `store_id`, `item_id`, `parameters` (đúng scenario), `cost_unit=assumed_cost_unit`, `policy=single_order`, `results[]` đúng 2 model theo thứ tự Mean28, LightGBM_B_Price.

| Trường trong results | Ý nghĩa |
|---|---|
| model | ID phương pháp |
| initial_inventory | Tồn đầu kỳ giả định, số nguyên |
| order_qty | Lượng đặt đầu kỳ, số nguyên không âm |
| demand_proxy | Tổng actual 28 ngày, chỉ là proxy |
| fulfilled / unmet | Tổng đáp ứng / thiếu giả định |
| end_stock | Tồn cuối kỳ |
| stockout_days | Số ngày unmet > 0, từ 0 đến 28 |
| fill_rate_pct | 100 × fulfilled/demand_proxy, null nếu bằng 0 |
| holding_cost_total | Tổng chi phí giữ hàng |
| shortage_cost_total | Tổng chi phí thiếu |
| total_cost | Tổng hai chi phí |

**Công thức bắt buộc từ notebook mục 5.3:**

```text
I0 = ceil(7 * mean(actual_d1858_to_d1885))
f = maximum(forecast, 0)
F_before = sum(f[0:L])
F_after = sum(f[L:28])
SS = safety_days * mean(f)
expected_at_arrival = max(I0 - F_before, 0)
Q = ceil(max(F_after + SS - expected_at_arrival, 0))
```

L là lead time. Với index ngày 0–27: nhận Q vào đầu ngày index L (tức ngày thứ L+1), phục vụ min(tồn, actual), thiếu = actual - phục vụ, giảm tồn theo phục vụ, tính holding trên tồn cuối ngày, đếm ngày thiếu. Shortage cost = tổng thiếu × penalty. Không bù nhu cầu thiếu về sau. Kiểm tra I0+Q=fulfilled+end_stock; demand_proxy=fulfilled+unmet. Q độc lập với actual holdout. Hai model dùng cùng I0, actual và scenario. Công thức Q của Mock V1 cũ khác ở bước tồn dự kiến khi hàng đến; không tái sử dụng công thức đó.

`inventory_base_by_series.csv` thiếu item_id, không lookup theo store hoặc đoán thứ tự; xuất lại/calculate đúng cặp từ pipeline. `inventory_scenarios.csv` là tổng hợp toàn bộ chuỗi, không phải SKU. Không gọi chi phí giả định là VND/USD, tiết kiệm thực hay ROI. UI phân biệt lượng đặt đề xuất từ forecast với kết quả mô phỏng hồi cứu (fill rate, unmet, cost).

## 5. Error contract

Mọi lỗi JSON có cấu trúc duy nhất `{"detail":{"code":"SKU_NOT_FOUND","message":"Không tìm thấy SKU tại cửa hàng"}}`. Không trả mảng lỗi validation mặc định FastAPI; cần exception handler cho RequestValidationError và lỗi nội bộ. Không lộ stack trace, đường dẫn máy, secret.

| HTTP | Code | Ý nghĩa |
|---:|---|---|
| 404 | STORE_NOT_FOUND | Store không tồn tại |
| 404 | SKU_NOT_FOUND | SKU không thuộc store |
| 404 | DATE_NOT_SUPPORTED | Ngày hợp lệ về định dạng nhưng ngoài replay |
| 404 | EXPLANATION_UNAVAILABLE | Thiếu SHAP đúng khóa |
| 404 | DATA_UNAVAILABLE | Thiếu kết quả nghiệp vụ cần thiết |
| 422 | VALIDATION_ERROR | Thiếu tham số, sai kiểu/ngày/enum, ID rỗng |
| 422 | INVALID_SCOPE | Chỉ truyền item_id khi so sánh |
| 500 | INTERNAL_ERROR | Lỗi xử lý bất ngờ |
| 503 | SERVICE_UNAVAILABLE | Tài nguyên/dịch vụ chưa sẵn sàng |

FE phân biệt lỗi HTTP với lỗi mạng/timeout; hiển thị loading/error/empty, retry thủ công; không dựng KPI bằng 0 khi request lỗi. Không lấy dữ liệu mock thay thế. OpenAPI mô tả response cho 10 endpoint trong phạm vi này; lỗi router ngoài contract không thuộc đặc tả.

## 6. Quy tắc tích hợp Frontend

- Một project React + Vite + JS + Tailwind CSS 3.4.19 + Recharts (đề xuất đã trao đổi; khóa dependency ở bước Starter). A: layout, bộ lọc, API client, Overview, Forecast. B: Comparison, SHAP, Inventory. Một shared state store_id/item_id/date/scenario_id; date chọn trong forecast; mặc định scenario Base. Overview và Global không phụ thuộc SKU; Comparison có selector scope (mặc định SKU khi đã chọn); khi chưa chọn đủ khóa không gọi endpoint SKU.
- Thay store/SKU phải xóa dữ liệu cũ; hủy hoặc bỏ qua response cũ khi đổi bộ lọc. Không render kết quả của request trước với tiêu đề SKU mới. Đổi date chỉ cập nhật local; đổi scenario chỉ cập nhật inventory; Global giữ nguyên. Không tính lại dự báo/SHAP/cost/metric trên FE.
- Nhãn tiếng Việt, ID model giữ nguyên, số định dạng vi-VN, % không nhân 100 lần nữa. Chart actual null tạo khoảng trống, null KPI hiện “Không xác định”. Giao diện desktop/mobile; banner mock hoặc tái hiện lịch sử M5 rõ ràng. Không lấy ảnh chart tĩnh thay cho dữ liệu tương tác.

## 7. Nghiệm thu và kiểm soát thay đổi

1. Contract, OpenAPI, Mock và Backend thật khớp tên trường, kiểu, request, status và lỗi. Kiểm thử 10 endpoint, ID sai, scope sai, ngày/enum sai, null, raw âm, mất kết nối và service chưa sẵn sàng.
2. Backend xác minh đúng 30490 cặp, 28 ngày/cặp, 853720 quan sát/model; khóa không trùng; actual đối chiếu M5. Dự báo và metric toàn hệ thống/store khớp release; tolerance phải ghi nhận theo dtype/môi trường và được duyệt, không nới để che sai lệch.
3. Đối chiếu SHAP 22 feature và additivity, kiểm tra case gốc, clipping; mô phỏng toàn bộ 7 scenario × 2 model, bảo toàn và tổng hợp khớp `inventory_scenarios.csv`. Ghi kết quả so sánh, không chỉ kiểm tra schema.
4. FE đổi lựa chọn đúng, không hiển thị stale, không nhầm scope; chạy thật cả frontend/backend, không DEMO_*; nhãn mô phỏng và giới hạn nguồn rõ ràng.
5. Giữ nguyên Release V1. GitHub do thành viên sở hữu repository quản lý và tạo nhánh; gói contract sau duyệt đặt tại `docs/` trong nhánh được cấp. Không push trực tiếp main. Repo: https://github.com/thanhtruong2406-lgtm/VietRetail-AI-An-intelligent-inventory-decision-support-system-for-Vietnamese-retail-businesses . Chưa kiểm tra quyền/nhánh từ xa; không cần giải quyết Git ở bước contract.
6. Mọi thay đổi sau phê duyệt có change log, lý do, tác động FE/BE, cập nhật OpenAPI + mock + test cùng commit; trưởng nhóm duyệt trước. Giữ `/api/v1` cho thay đổi tương thích; thay đổi phá vỡ tương thích sau bàn giao phải có kế hoạch nâng version/di chuyển. V1.1 hiện vẫn là bản đề xuất trước bàn giao.

## 8. Cơ sở đối chiếu và điểm còn chờ

- Notebook `notebooks/data_exploration.ipynb` mục 4.4 (forecast), 4.5 (SHAP), 5.3 (inventory); `reports/tables/final_test_config_44.json`, `final_test_44.csv`, `final_test_by_store_44.csv`, `shap_global_45.csv`, `shap_local_45.csv`, `inventory_scenarios.csv`, `inventory_base_by_series.csv`; `reports/docs/feature_dictionary.csv`; `reports/audit/reference_metrics.json`.
- Work Rules V1.3: không thay đổi research release, không leakage, không biến kết quả mô phỏng thành hiệu quả thực tế.
- Đặc tả schema và ví dụ đã kiểm tra tĩnh; chưa có Mock V1.1, chưa chạy Backend thật, chưa chứng minh tái tạo prediction/SHAP/inventory theo SKU. Việc này là điều kiện nghiệm thu sau, không phải kết quả đã xác nhận.
