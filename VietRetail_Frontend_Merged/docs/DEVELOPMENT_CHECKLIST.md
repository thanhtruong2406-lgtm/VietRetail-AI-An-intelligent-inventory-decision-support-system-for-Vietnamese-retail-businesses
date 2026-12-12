# Tiêu chí bàn giao và nghiệm thu phát triển

## Phân công (theo kế hoạch A/B đã thống nhất)

| Người | Phạm vi | Đầu ra |
|---|---|---|
| Frontend A | Overview, Forecast, DashboardLayout, Filters; phối hợp component chung | KPI, biểu đồ 28 ngày, bảng chi tiết, sidebar và bộ lọc responsive; nhãn chế độ dữ liệu |
| Frontend B | ModelComparison, ExplainableAI, Inventory | So sánh metric theo scope, thanh ngang SHAP Global, đóng góp có dấu/Waterfall Local, KPI và so sánh chi phí tồn kho |
| Backend / trưởng nhóm | API Client, AppContext, useRequest, Contract, Mock và backend thật | Giữ hợp đồng, cung cấp dữ liệu đúng nguồn, duyệt PR và thay đổi dùng chung |

Các file trang nằm ở frontend/src/pages; layout ở layouts; bộ lọc ở components. Không tạo project React thứ hai. Bổ sung UI không thay đổi semantics: SHAP không phải nhân quả, WAPE null khi tổng actual bằng 0, 0 khác null, bias dương là dự báo thừa, chi phí giả định. Không thêm nghiệp vụ ngoài phạm vi chưa duyệt.

## Checklist UI còn lại

- [ ] Chọn DEMO_STORE_2, kiểm tra catalog chỉ chứa SKU thuộc store (SKU_1 và SKU_3), Forecast/Local đổi theo khóa store + item.
- [ ] Chọn DEMO_STORE_1 / DEMO_SKU_2; kiểm tra actual = 0, WAPE null và fill rate null không bị đổi thành 0%.
- [ ] Comparison: đổi all/store/sku, đảm bảo không gửi item nếu không có store; metric đúng response API.
- [ ] SHAP Local: đổi ngày (ví dụ 29/03/2016), kiểm tra Forecast và Local đồng nhất, giữ dấu, phân biệt raw/prediction và clipping. Global không đổi theo bộ lọc.
- [ ] Inventory: thử Base, Lead_0, Lead_14 và các kịch bản còn lại; kết quả khớp API. Không tự tính lượng đặt hay chi phí trong UI.
- [ ] Kiểm tra cả 5 trang tại desktop và 390–400 px, cuộn hết bảng/biểu đồ; không có tràn toàn trang, thao tác được bộ lọc, không mất nội dung.
- [ ] Kiểm tra loading/error/empty/null và request cũ khi đổi filter nhanh; thử profile edge/offline riêng theo hướng dẫn bên dưới.
- [ ] Kiểm tra mất kết nối và Thử lại sau khởi động server (đã có bằng chứng Starter, cần tái kiểm tra sau khi sửa UI).
- [ ] Chạy npm ci, npm test, npm run test:integration, npm run build, npm audit; gửi log và ảnh của PR.

### Profile Mock (tùy chọn kiểm thử)

Dừng Mock trước khi đổi profile. Tại mock-server trong PowerShell: `$env:VIETRETAIL_MOCK_PROFILE = 'edge'` hoặc `'offline'`, rồi chạy Uvicorn như README. Trong Terminal frontend đặt `$env:TEST_MOCK_PROFILE = 'edge'` hoặc `'offline'` tương ứng trước `npm run test:integration`. Sau khi xong, dừng Mock, xóa biến bằng `Remove-Item Env:VIETRETAIL_MOCK_PROFILE -ErrorAction SilentlyContinue` và xóa TEST_MOCK_PROFILE tương tự ở Terminal frontend, chạy lại Mock normal. Offline profile trả HTTP 503, khác với dừng server (NETWORK_ERROR).

## Quy trình Git và nghiệm thu

Chủ repo tạo nhánh nền và cấp quyền. Sau khi gói được duyệt, tích hợp starter vào nhánh nền; giữ README nghiên cứu, notebook, Data/raw, models và release nguyên trạng. Hai nhánh Frontend A/B được tạo từ cùng một commit nền. Tên nhánh thật do chủ repo xác nhận; không commit .env, .venv, node_modules, dist hoặc dữ liệu raw. Mỗi người mở PR vào nhánh tích hợp, ghi phạm vi file, kết quả test, ảnh Desktop/Mobile, lỗi chưa xử lý. Shared code chỉ thay đổi sau khi thống nhất, có review. Sau merge chạy lại test, build và audit. Không coi nghiệm thu Starter là nghiệm thu ứng dụng cuối.

**Gate:** trưởng nhóm xác nhận gói bàn giao, sau đó thành viên xác nhận đã clone/cài và chạy được Mock + Frontend. Chỉ Backend thật có quyền cung cấp historical_replay; không sửa release nghiên cứu hoặc train lại trong giai đoạn này.
