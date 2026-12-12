# VietRetail AI — Frontend A + B (Merged)

**React 18 · Vite 6 · Tailwind CSS 3.4.19 · API Contract 1.1.0**

Bản ghép hai nhánh giao diện trong cùng một ứng dụng React. Frontend A được giữ làm nền tảng; ba trang nghiệp vụ hoàn chỉnh từ Frontend B được tích hợp vào nền tảng đó.

## 1. Các trang trong ứng dụng

| Route | Trang | Nguồn triển khai |
|---|---|---|
| `/` | Tổng quan | Frontend A |
| `/forecast` | Dự báo 28 ngày | Frontend A |
| `/comparison` | So sánh mô hình | Frontend B |
| `/explain` | Explainable AI — SHAP Global/Local | Frontend B |
| `/inventory` | Mô phỏng tồn kho | Frontend B |

Các trang dùng chung API Client, AppContext, bộ lọc Store/SKU, trạng thái loading/error/empty và API Contract 1.1.0. Frontend không tự tính lại metric, SHAP hoặc công thức tồn kho.

## 2. Cấu trúc gói

```text
VietRetail_Frontend_A/
├── frontend/
│   ├── src/
│   │   ├── api/             # API Client
│   │   ├── components/      # Filters, charts, states, shared UI
│   │   ├── context/         # AppContext và session mode
│   │   ├── hooks/           # Request lifecycle
│   │   ├── layouts/         # Dashboard shell của Frontend A
│   │   ├── pages/           # 5 trang A+B đã ghép
│   │   └── utils/           # Contract và selection rules
│   ├── tests/               # Unit và HTTP integration tests
│   ├── .env.example
│   ├── package.json
│   └── package-lock.json
├── mock-server/             # Mock API 1.1.0 để phát triển/kiểm thử UI
├── docs/                    # API Contract, OpenAPI, handover và checklist
└── README.md
```

Gói không chứa `node_modules`, `.env`, `.venv`, `dist`, dữ liệu Walmart M5, model hoặc source Backend thật. Bằng chứng Frontend A trước khi ghép được giữ trong hồ sơ gốc; không xem đó là nghiệm thu toàn bộ bản A+B.

## 3. Môi trường

- Node.js: `^20.19.0` hoặc `>=22.12.0`.
- npm: phiên bản tương thích với Node đang dùng.
- Python 3.13 được dùng trong hồ sơ kiểm thử Mock API ban đầu.

## 4. Chạy trên Windows (PowerShell)

Giải nén gói, mở PowerShell tại thư mục `VietRetail_Frontend_A`.

### Terminal 1 — Mock API

```powershell
cd mock-server
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m uvicorn mock_api:app --host 127.0.0.1 --port 8000
```

Giữ Terminal 1 mở. Kiểm tra `http://127.0.0.1:8000/api/v1/health`.

### Terminal 2 — Frontend

```powershell
cd frontend
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
node -v
npm ci
npm test
npm run test:integration
npm run build
npm run dev
```

Mở `http://127.0.0.1:5173/`.

`frontend/.env.example` mặc định:

```env
VITE_API_BASE_URL=http://localhost:8000/api/v1
```

Khi đổi API URL, cập nhật `.env` và khởi động lại Vite.

## 5. Chế độ dữ liệu

- `mock`: dữ liệu synthetic để kiểm thử giao diện. UI phải giữ nhãn **MOCK — Dữ liệu giả lập, không phải kết quả nghiên cứu**.
- `historical_replay`: tái hiện kết quả Walmart M5 trong phạm vi release đã khóa, origin `d_1885`, horizon 28 ngày, từ `2016-03-28` đến `2016-04-24`. Đây không phải dự báo thời gian thực và không chứng minh hiệu quả tại cửa hàng Việt Nam.

Frontend khóa chế độ theo phản hồi `/health`; không trộn dữ liệu mock và historical replay trong cùng phiên, không tự fallback sang mock khi API thật lỗi.

## 6. Kiểm thử và trạng thái xác minh của bản ghép

- `npm test`: **19/19 PASS** sau khi ghép ba trang Frontend B.
- Phân tích cú pháp: **18/18 file JS/JSX**, không có lỗi cú pháp.
- Kiểm tra import tương đối: không có module nội bộ bị thiếu.
- Kiểm tra named imports từ các module dùng chung: không có export bị thiếu.
- Build Vite: **chưa xác minh trong môi trường đóng gói hiện tại** do thư mục `node_modules` lấy từ máy Windows không có optional native binary Rollup dành cho Linux. Cần chạy `npm ci` rồi `npm run build` trên máy Windows theo hướng dẫn.
- Kiểm thử HTTP với Backend BE.07 thật: chưa thực hiện trong gói này. Mock integration test cần Mock API đang chạy; Backend BE.07 closure là runner có giới hạn, không được mặc định là server phục vụ liên tục.

Xem `docs/FRONTEND_AB_INTEGRATION.md` để biết chính xác các file được giữ/thay và các giới hạn nghiệm thu.

## 7. Nguyên tắc nghiên cứu

- Walmart M5 là benchmark quốc tế, không đại diện trực tiếp cho shop thời trang Việt Nam.
- Sales quan sát không đồng nghĩa với nhu cầu tiềm ẩn khi hết hàng.
- SHAP giải thích đóng góp trong mô hình, không chứng minh quan hệ nhân quả.
- Chi phí tồn kho là đơn vị giả định, không phải VND/USD hoặc chi phí vận hành thực tế.
- Không thay đổi notebook, model, release, metric hoặc công thức nghiên cứu trong quá trình hoàn thiện giao diện.
- Không deploy công khai trước khi hoàn tất BE.08, xác thực nguồn historical replay, cấu hình CORS và nghiệm thu end-to-end.
