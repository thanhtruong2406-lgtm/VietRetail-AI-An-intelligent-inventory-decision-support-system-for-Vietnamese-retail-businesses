# Frontend Handover — bản nền tảng V1.1

## Phạm vi và phân công

| Người | File chính | Công việc còn lại |
|---|---|---|
| Frontend A | `pages/Overview.jsx`, `pages/Forecast.jsx`, `layouts/DashboardLayout.jsx`, `components/Filters.jsx` | Thiết kế tổng quan, biểu đồ dự báo, layout, tìm kiếm SKU, responsive, accessibility |
| Frontend B | `pages/ModelComparison.jsx`, `pages/ExplainableAI.jsx`, `pages/Inventory.jsx` | Biểu đồ metric, SHAP global/local có dấu, so sánh mô phỏng và lượng nhập, responsive |
| Backend/Trưởng nhóm | API Contract, Mock Server, API Client, shared state | Kiểm soát hợp đồng, duyệt thay đổi dùng chung, backend thật |

Starter có trang khung và bảng kiểm tra dữ liệu, không phải giao diện hoàn chỉnh. Frontend A phụ trách sửa component chung theo thỏa thuận với B; không sửa client/context/hook chung nếu chưa thống nhất. Hai người cùng dùng một project React, không tạo project thứ hai.

## Quy ước

- React 18, Vite 6, JavaScript, Tailwind 3.4.19, Recharts, React Router DOM 7.18.7, Fetch API. Phiên bản pin trong package.json và package-lock.json đã nhận từ máy Windows; dùng npm ci. Node 22.23.5, npm 10.9.9 là cấu hình tham chiếu.
- Màu brand #0D9488, LightGBM #2563EB, actual #94A3B8, sidebar #0F172A, canvas #F8FAFC. Font Inter nếu máy có, fallback system-ui. Không tải font từ mạng là điều kiện chạy. Ưu tiên bố cục rõ, nhãn tiếng Việt và đơn vị rõ ràng.
- Các route: `/`, `/forecast`, `/comparison`, `/explain`, `/inventory`. Dùng `useApp()` lấy api, selection, setters; `useRequest()` + `RequestState` cho loading/error/retry. Key request phải chứa đầy đủ scope/ID/ngày/kịch bản; loader phải memoize. Không gọi fetch trực tiếp từ component mới.
- `store_id` + `item_id` là khóa. Khi đổi store, reset SKU và ngày, tải catalog mới. Global SHAP, overview, scenarios không phụ thuộc bộ lọc. Local SHAP phụ thuộc ngày; inventory phụ thuộc scenario. Comparison có scope riêng. Giữ null khác 0, WAPE không giới hạn 100%, bias dương là dự báo thừa.
- Không dùng mock fallback. Nhãn MOCK phải luôn rõ ràng; historical replay là dữ liệu M5 năm 2016, không phải dự báo trực tiếp. Không gắn nhãn VND/USD cho chi phí mô phỏng. SHAP giải thích raw prediction, không chứng minh nhân quả; khi raw âm, ghi rõ clipping về 0. Không biến mã M5 thành tên sản phẩm Việt Nam giả.

## GitHub

Repository do thành viên nghiên cứu quản lý: https://github.com/thanhtruong2406-lgtm/VietRetail-AI-An-intelligent-inventory-decision-support-system-for-Vietnamese-retail-businesses

Chủ repo tạo nhánh và cấp quyền; trưởng nhóm thống nhất tên nhánh thực tế. Sau khi trưởng nhóm duyệt gói, đưa starter lên nhánh nền chung trước khi tách nhánh A/B. Các thành viên clone repository bằng `git clone https://github.com/thanhtruong2406-lgtm/VietRetail-AI-An-intelligent-inventory-decision-support-system-for-Vietnamese-retail-businesses.git`, `git fetch origin`, `git switch <nhanh-duoc-giao>` (thay tên thật). Commit file trong phạm vi, push nhánh, tạo PR vào nhánh tích hợp do chủ repo chỉ định. Không đẩy .env, .venv, node_modules, dist, cache, raw M5. Không ghi đè README nghiên cứu; khi ghép gói, dùng docs/DEVELOPMENT_README.md thay cho README gốc của ZIP. Không ghi đè CHANGELOG.md gốc: dùng docs/DEVELOPMENT_CHANGELOG.md. Kiểm tra xung đột file trước khi copy, đặc biệt docs/ và .gitignore; chỉ merge quy tắc ignore còn thiếu. Không sửa Release V1. Không có thao tác GitHub từ gói này.

## Điều kiện bàn giao mỗi thành viên

Build không lỗi, trang gọi API thật (Mock khi phát triển), xử lý loading/error/null/empty, đổi SKU không hiển thị dữ liệu cũ, có ảnh desktop/mobile, PR ghi rõ file sửa và kết quả test. Các thay đổi schema phải được trưởng nhóm duyệt trước, cập nhật version/change log và mock đồng bộ.
