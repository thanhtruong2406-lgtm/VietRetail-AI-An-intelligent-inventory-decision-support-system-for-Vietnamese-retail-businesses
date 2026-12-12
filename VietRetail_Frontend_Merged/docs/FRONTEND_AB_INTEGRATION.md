# Frontend A + B — Integration Record

## 1. Nguồn đầu vào

- `VietRetail_Frontend_A` trong gói `DoAnThucTe.rar` được dùng làm nền tảng.
- Source từ `VietRetail_Development_Handover_V1.1_FrontEnd_B.zip` được dùng cho ba trang nghiệp vụ.
- Backend contract đối chiếu: API Contract 1.1.0 trong hồ sơ BE.07.

## 2. Quyết định ghép

Giữ nguyên từ Frontend A:

- `src/App.jsx`
- `src/api/client.js`
- `src/context/AppContext.jsx`
- `src/hooks/useRequest.js`
- `src/utils/contract.js`
- `src/layouts/DashboardLayout.jsx`
- `src/components/*`
- `src/pages/Overview.jsx`
- `src/pages/Forecast.jsx`
- `package.json`, `package-lock.json`, Vite/Tailwind config và tests

Thay đúng ba trang placeholder bằng trang hoàn chỉnh từ Frontend B:

- `src/pages/ModelComparison.jsx`
- `src/pages/ExplainableAI.jsx`
- `src/pages/Inventory.jsx`

Không chép đè API Client, AppContext, layout, filters hoặc package files của Frontend A.

## 3. Kiểm tra tương thích

- `App.jsx`, API Client, AppContext, `utils/contract.js` giữa A và B có nội dung tương ứng giống nhau.
- `package.json` và `package-lock.json` giữa A và B giống nhau; giữ nguyên dependency React 18.3.1, React Router DOM 7.18.7, Recharts 2.15.4, Vite 6.4.6 và Tailwind CSS 3.4.19.
- OpenAPI Frontend và OpenAPI Backend cùng phiên bản `1.1.0`, có cùng 10 path và method.
- Ba trang B chỉ dùng API Client, AppContext, RequestState, Filters và shared components đã có trong Frontend A; không bổ sung endpoint hoặc công thức tính nghiệp vụ phía UI.

## 4. Kết quả kiểm tra bản ghép

| Kiểm tra | Kết quả |
|---|---|
| Frontend unit tests | 19/19 PASS |
| Parse JS/JSX | 18 file, 0 lỗi |
| Relative imports | 0 module nội bộ bị thiếu |
| Named imports từ module nội bộ | 0 export bị thiếu |
| Vite production build | Chưa xác minh trong môi trường Linux hiện tại |
| HTTP integration với Backend BE.07 thật | Chưa chạy |

Build chưa được xác minh vì `node_modules` trong archive được cài trên Windows và thiếu optional native package `@rollup/rollup-linux-x64-gnu` trong môi trường Linux kiểm tra. Đây là khác biệt dependency theo nền tảng, không phải bằng chứng build thành công hay lỗi source. Trên Windows, cài lại đúng dependency bằng `npm ci`, sau đó chạy `npm run build`.

## 5. Giới hạn Backend / BE.08

Gói `DoAnThucTe.rar` có Mock API trong `VietRetail_Frontend_A/mock-server`; không chứa source Backend AI độc lập. Backend BE.07 được bàn giao bằng gói riêng. Closure BE.07 ghi nhận runner kiểm thử có giới hạn và tự đóng; BE.08 mới là scope đề xuất cho frontend integration và lifecycle phục vụ UI.

Do đó, bản ghép này hoàn thiện cấu trúc Frontend A+B và giữ API Contract 1.1.0, nhưng chưa được nghiệm thu kết nối với một Backend historical-replay chạy liên tục. Không deploy công khai từ bản này.

## 6. Bước nghiệm thu tiếp theo

1. Trên Windows, chạy `npm ci`, `npm test`, `npm run test:integration`, `npm run build`.
2. Chạy Mock API để xác minh cả 5 trang, loading/error/empty và responsive.
3. Hoàn thiện lifecycle BE.08 được chủ dự án phê duyệt; không thay đổi contract hoặc mở rộng runtime BE.07 ngoài phạm vi.
4. Trỏ `VITE_API_BASE_URL` vào Backend historical-replay đã được nghiệm thu.
5. Đối chiếu forecast 28 ngày, comparison, SHAP và inventory theo đúng Store/SKU với release nghiên cứu trước khi đổi nhãn MOCK sang Historical Replay.
