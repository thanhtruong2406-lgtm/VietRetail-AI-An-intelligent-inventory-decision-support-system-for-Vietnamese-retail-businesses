# Báo cáo kiểm thử Mock API 1.1.0

Ngày 02/12/2026 — kết quả kiểm thử độc lập trong môi trường thực thi của trợ lý.

## Kết quả

- `python -m pytest -q --junitxml=../test-results.xml`: **93 passed**, 0 failed, 0 skipped (2.81 giây ở lần ghi nhận đầu tiên).
- Uvicorn qua HTTP loopback: 10/10 endpoint nghiệp vụ trả 200 với request hợp lệ; `/docs`, `/openapi.json` trả 200; CORS preflight thành công. Chi tiết `http-smoke-test.txt`. Port tạm được dùng tránh xung đột; hướng dẫn người dùng đặt 8000.
- `test-results.xml`: tên từng trường hợp và thời gian chạy. Không coi 93 là số endpoint.

## Phạm vi

| Nhóm | Kiểm tra | Kết quả |
|---|---|---|
| Contract | 10 endpoint, schema response theo từng status, metadata, OpenAPI frozen, route/method/request thực tế | PASS |
| Catalog | 2 store, 3 item, 4 chuỗi; khóa store+item; thứ tự và count | PASS |
| Forecast | 4 chuỗi × 28 ngày, đúng thứ tự, Mean28 lấy từ lịch sử, forecast không âm | PASS |
| Comparison | all, store, sku; MAE, RMSE, WAPE, Bias; WAPE null khi actual tổng bằng 0 | PASS |
| SHAP | 112 case Local ở 4 chuỗi × 28 ngày; 22 feature, sort, additivity, clipping, price null; Global 28 mẫu đối chiếu Local | PASS |
| Inventory | 28 case SKU–scenario × 2 model = 56 kết quả, đối chiếu sổ tồn từng ngày; 7 scenario, default Base, bảo toàn hàng và nhu cầu | PASS |
| Inventory regression | I0=30, f=10/ngày, L=7, SS=20: Q=230, không phải 270; actual thay đổi không ảnh hưởng Q | PASS |
| HTTP errors | 404/422, ID rỗng/sai/case, scope, ngày, JSON sai, enum, trường ngoài schema; thiếu actual/SHAP; 503 cho 10 endpoint; 500 không lộ nội bộ | PASS |
| CORS | 2 origin được phép, origin khác bị từ chối, 500 vẫn có header cho origin hợp lệ | PASS |
| Server | Chạy Uvicorn, gọi HTTP thực (không chỉ TestClient) | PASS |

## Môi trường

Python 3.13.5, Linux; fastapi 0.128.2, uvicorn 0.48.0, pydantic 2.13.5, jsonschema 4.26.0, httpx 0.28.1, pytest 9.0.2. Chưa thử cài mới trong môi trường Windows/Python 3.12; dependencies trực tiếp được pin, chưa khóa toàn bộ dependency bắc cầu.

## Quyết định thực hiện

Dùng 4 cặp synthetic, gồm item trùng ở 2 store để kiểm tra khóa kết hợp. Có 3 profile normal/edge/offline qua biến môi trường; không thêm endpoint hoặc tham số vào Contract. Tạo SHAP synthetic có tính cộng và đồng nhất giữa Local/Global/Forecast; không chạy mô hình. Sử dụng OpenAPI frozen, không dựa vào OpenAPI sinh tự động để thay đổi đặc tả. Các ví dụ trong bản duyệt chỉ là ví dụ schema, không phải fixture runtime.

## Giới hạn và Gate

- Không chạy huấn luyện hoặc tính SHAP thật, không truy cập dữ liệu M5, không thay đổi notebook hay kết quả nghiên cứu, không push GitHub.
- Chưa có frontend, chưa kiểm tra browser thực tế, mất kết nối/hiển thị lỗi trên React, cài mới trên máy nhóm, chưa kiểm định OpenAPI bằng công cụ chuyên dụng. JSON Schema đã dùng để đối chiếu response runtime, không phải chứng nhận OpenAPI toàn diện.
- Đây là mock đạt kiểm thử trong phạm vi nêu trên, không phải nghiệm thu Backend AI. Chờ trưởng nhóm chạy lại/duyệt Mock API trước khi chuyển sang Frontend Starter.
