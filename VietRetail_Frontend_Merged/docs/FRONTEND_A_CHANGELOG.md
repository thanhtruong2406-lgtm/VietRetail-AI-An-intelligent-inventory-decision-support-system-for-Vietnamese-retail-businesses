# Bàn giao Frontend A — 03/12/2026

Phạm vi: layout, điều hướng, bộ lọc, Tổng quan và Dự báo. Phát triển tiếp từ Development Handover V1.1; giữ React/Vite/Tailwind/Recharts và API Contract 1.1.0.

## Thay đổi so với starter

| File | Nội dung |
|---|---|
| `frontend/src/layouts/DashboardLayout.jsx` | Sidebar có nhóm chức năng, thu gọn desktop, menu mobile, Escape, skip link, banner mode và khoảng lịch sử |
| `frontend/src/components/Filters.jsx` | Tìm SKU, xóa từ khóa, số kết quả, trạng thái không tìm thấy, giữ lựa chọn đang phân tích, bố cục responsive và DateFilter |
| `frontend/src/pages/Overview.jsx` | Thẻ danh mục/horizon, thẻ metric từng model, biểu đồ MAE/RMSE và bảng scope all, giải thích đơn vị |
| `frontend/src/pages/Forecast.jsx` | Biểu đồ tương tác, bật/tắt chuỗi, chọn ngày, thẻ thông tin và bảng 28 dòng, actual null và kiểm tra số điểm |
| `frontend/src/components/Common.jsx` | Heading/Panel linh hoạt, bảng có caption, highlight, chọn ngày bằng nút bàn phím, empty state |
| `frontend/src/components/States.jsx` | Loading, lỗi có hướng dẫn theo code và nút retry, empty state |
| `frontend/src/components/MetricCard.jsx` | Component mới cho thẻ KPI |
| `frontend/src/components/ForecastTooltip.jsx` | Component mới hiển thị ngày, đơn vị và actual thiếu |
| `frontend/src/components/Icons.jsx` | Icon SVG dùng chung, không thêm dependency |
| `frontend/src/index.css` | Style panel, control, button, focus và trạng thái disabled |
| `frontend/tailwind.config.js` | Token actual và bóng card |
| `frontend/index.html` | Ngôn ngữ tiếng Việt, title và theme color |

## Bổ sung ở lượt hoàn thiện bàn giao

- Khôi phục `mock-server/requirements-test.txt` từ Handover; nội dung giống bản gốc, sửa thiếu sót đóng gói.
- `Overview.jsx`: đổi nhãn kỹ thuật thành mô tả phạm vi/danh mục dễ đọc; định dạng trục số vi-VN.
- `Forecast.jsx`: dùng `filterNull={false}` để tooltip vẫn nhận ngày actual null khi ẩn hai chuỗi dự báo; chỉnh mô tả chọn ngày và định dạng trục số vi-VN.
- `Filters.jsx`: rút gọn nhãn tìm SKU.
- Bổ sung báo cáo kiểm thử, ảnh, log ngày 03/12/2026, script QA riêng và script đóng gói.
- README/CHANGELOG của bản Frontend A dẫn tới hồ sơ mới; bằng chứng Starter được giữ nguyên và không coi là kết quả hiện tại.

Danh sách máy đọc và hash file được tạo khi đóng gói ở `verification/frontend-a/changed-files.csv` và `delivery-manifest.csv`. So sánh lấy gói Handover làm mốc, không suy từ Git vì folder này không phải checkout Git.

## Những phần giữ nguyên

API Contract/OpenAPI, Mock chuẩn, API client, AppContext, useRequest, helper nghiệp vụ, package.json/package-lock.json, các test nền và ba trang của B không thay đổi so với Handover. Không tạo project React mới, không train mô hình, không tính lại metric/forecast/SHAP/chi phí trong UI.

Biểu đồ MAE/RMSE trên Overview chỉ trực quan hóa response scope all, thuộc phạm vi Tổng quan. Link sang SHAP và So sánh dùng chức năng sẵn có; không thay phần triển khai của B.

## Chạy và bàn giao

Chạy Mock 8000 và frontend 5173 theo README. Tạo `.env` từ `.env.example` và cài `npm ci`; Python tạo `.venv` mới rồi cài requirements. Không sử dụng `.venv` từ máy khác.

Bản ZIP bỏ `node_modules`, `dist`, `.venv`, `.env`, cache, Git và file điều khiển QA tạm. Giữ lockfile, `.env.example`, requirements, source, tài liệu và bằng chứng kiểm thử.

Kết quả chi tiết và giới hạn: [Báo cáo Frontend A](../verification/frontend-a/FRONTEND_A_TEST_REPORT.md). Bản này hoàn thiện để gửi review với dữ liệu Mock; chưa phải nghiệm thu backend AI thật hoặc phê duyệt cuối của trưởng nhóm.
