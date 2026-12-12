# Development Handover — Change log

## Frontend A — 03/12/2026

Hoàn thiện layout/bộ lọc/Overview/Forecast, bổ sung hồ sơ bàn giao và kiểm thử mới. Xem [FRONTEND_A_CHANGELOG](docs/FRONTEND_A_CHANGELOG.md) và [báo cáo kiểm thử](verification/frontend-a/FRONTEND_A_TEST_REPORT.md). Phần V1.1 bên dưới giữ nguyên lịch sử starter.

## V1.1 — 02/12/2026 (đề xuất bàn giao)

- Giữ nguyên API Contract 1.1.0 và các tài liệu hợp đồng gốc; không đổi schema, endpoint hoặc release nghiên cứu.
- Giữ nguyên mã nguồn Starter và Mock từ ZIP ban đầu. Thay đúng hai file cấu hình được người dùng gửi: React Router DOM 6 → 7.18.7, Vite 6.3.5 → 6.4.6, PostCSS → 8.5.34, bổ sung lockfile v3.
- Ghi nhận kết quả Windows do người dùng cung cấp, 27/27 Frontend test sau cập nhật, build thành công, audit báo 0. Không coi log lịch sử là kết quả mới.
- Chuyển hướng dẫn cài đặt sang npm ci, cập nhật phân công, checklist và quy tắc Git; không tự tạo nhánh hoặc push.
- Bổ sung tài liệu quy tắc dự án và kiểm tra tính nguyên vẹn gói. Không thay đổi dữ liệu, notebook, mô hình hay kết quả nghiên cứu.

Chờ trưởng nhóm duyệt gói bàn giao. Các vấn đề chưa xác nhận được ghi trong verification/FRONTEND_TEST_REPORT.md.
