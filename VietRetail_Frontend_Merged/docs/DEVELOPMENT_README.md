# VietRetail AI — Development Handover V1.1

**Ngày:** 02/12/2026 | **API Contract:** 1.1.0 (đã phê duyệt) | **Frontend Starter:** 1.1.0

Tài liệu gói nền tảng phát triển cho hai thành viên Frontend và người phụ trách Backend. Kết quả trên Windows: Mock 93/93 (1 cảnh báo deprecation), Frontend unit 19/19, integration normal 8/8, build thành công, npm audit báo 0 vulnerabilities tại lần kiểm tra. Năm trang hiển thị trên desktop; mất kết nối và phục hồi đã có bằng chứng; mobile và các tương tác chi tiết còn cần nghiệm thu. Đây là bản bàn giao đề xuất, chờ trưởng nhóm xác nhận, không phải sản phẩm cuối.

## 1. Môi trường

- Python 3.13 (Mock API), Node.js 22.23.5, npm 10.9.9 là môi trường Windows đã chạy thành công.
- React/React DOM 18.3.1, React Router DOM 7.18.7, Vite 6.4.6, Tailwind CSS 3.4.19, PostCSS 8.5.34, Recharts 2.15.4, Autoprefixer 10.4.21, @vitejs/plugin-react 4.4.1.
- Cài dependency bằng `npm ci`, giữ nguyên `package.json` và `package-lock.json`. Python pin dependency trực tiếp; chưa lock toàn bộ dependency gián tiếp. Cần kết nối mạng khi cài lần đầu.

## 2. Chạy trên Windows (PowerShell)

Mở thư mục gốc repository chứa `frontend/`, `mock-server/` và `docs/` trong VS Code. Dùng hai Terminal độc lập, đều bắt đầu ở thư mục gốc của gói. Nếu server Mock cũ đang chạy tại 8000, không mở thêm server cùng port; nên dừng bản cũ và chạy bản trong gói để tránh nhầm phiên bản.

Terminal 1 — Mock API:

```powershell
cd mock-server
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m uvicorn mock_api:app --host 127.0.0.1 --port 8000
```

Kiểm tra http://127.0.0.1:8000/api/v1/health hoặc Swagger http://127.0.0.1:8000/docs. Giữ Terminal 1 đang chạy.

Terminal 2 — Frontend:

```powershell
cd frontend
node -v
npm -v
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
npm ci
npm test
npm run test:integration
npm run build
npm audit
npm run dev
```

Mở http://127.0.0.1:5173/. Nếu VS Code chưa nhận Node sau cài đặt, mở PowerShell mới hoặc cập nhật PATH của phiên terminal. Nếu npm.ps1 bị chặn, dùng npm.cmd. Cả hai server chỉ dùng localhost; không đổi port, không mở ra mạng công cộng. `VITE_API_BASE_URL` trong `.env` mặc định http://localhost:8000/api/v1; restart Vite khi đổi. Không chạy `npm audit fix --force` tự động. Nếu audit phát hiện lỗ hổng mới, báo trưởng nhóm và kiểm thử lại sau thay đổi.

Kiểm thử Mock (Terminal thứ ba, từ thư mục gốc):

```powershell
cd mock-server
.\.venv\Scripts\python.exe -m pip install -r requirements-test.txt
.\.venv\Scripts\python.exe -m pytest -q
```

## 3. Tài liệu đọc trước khi lập trình

| File | Mục đích |
|---|---|
| docs/API_CONTRACT.md + docs/openapi.json | Hợp đồng 10 endpoint, schema và quy tắc nghiệp vụ |
| docs/APPROVAL.md | Phê duyệt hợp đồng; nhãn draft trong file lịch sử không còn là trạng thái hiện tại |
| docs/FRONTEND_HANDOVER.md | Phân công A/B, quy ước và Git |
| docs/DEVELOPMENT_CHECKLIST.md | Tiêu chí nghiệm thu, kiểm thử còn lại |
| verification/FRONTEND_TEST_REPORT.md | Tổng hợp bằng chứng Windows và giới hạn |
| docs/VIETRETAIL_WORK_RULES.md | Quy tắc nghiên cứu và quản lý thay đổi |
| docs/DEVELOPMENT_CHANGELOG.md (khi ghép repo) | Lịch sử cập nhật gói phát triển, không đổi contract |

## 4. Giới hạn và nguyên tắc

- Frontend A: Overview, Forecast, layout và bộ lọc. Frontend B: Comparison, Explainable AI, Inventory. Trưởng nhóm quản lý API, shared state và backend thật. Cùng một project React.
- MOCK là dữ liệu synthetic, không phải kết quả nghiên cứu. Khi chuyển sang historical_replay, nguồn phải là release nghiên cứu đã nghiệm thu, khoảng 28/03–24/04/2016; không phải realtime. M5 là benchmark quốc tế, không tự suy rộng sang cửa hàng Việt Nam.
- Không thay đổi API Contract, notebook, mô hình, số liệu hoặc tính lại nghiệp vụ trong UI. Không tự sinh dữ liệu thay thế khi API lỗi. Chi phí tồn kho là đơn vị giả định, không gắn VND/USD.
- Gói không chứa backend thật, dữ liệu M5, model đã train, node_modules, dist, .venv hay .env. Không ghi đè README nghiên cứu khi đưa vào GitHub. Tên nhánh do chủ repo và trưởng nhóm thống nhất. Không tự push GitHub từ gói này.
