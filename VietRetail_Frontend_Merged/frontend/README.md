# Frontend VietRetail AI — Starter 1.1.0

Nếu dùng gói ZIP độc lập, đọc `../README.md`. Nếu đã ghép vào repository nghiên cứu, xem `../docs/DEVELOPMENT_README.md` hoặc tài liệu khởi chạy được trưởng nhóm đặt tại thư mục docs.

Từ thư mục frontend, sau khi Mock API normal chạy tại 127.0.0.1:8000:

```powershell
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
npm ci
npm test
npm run test:integration
npm run build
npm audit
npm run dev
```

Mở http://127.0.0.1:5173/. Node 22.23.5/npm 10.9.9 là cấu hình tham chiếu; giữ lockfile. Xem `../docs/FRONTEND_HANDOVER.md` và `../docs/DEVELOPMENT_CHECKLIST.md`. Không dùng số liệu tự tạo thay cho API; không sửa shared code hoặc schema khi chưa thống nhất. Frontend Starter chưa phải giao diện hoàn chỉnh.
