# Change log

## 1.1.0 — 02/12/2026 — DRAFT
- Giữ 10 endpoint và /api/v1, giữ tên trường nghiệp vụ chính.
- Bắt buộc metadata; health thêm contract_version; SHAP Global thêm mean_signed_shap; khóa model SHAP đúng LightGBM B.
- Schema định số phần tử forecast, model, scenario, SHAP; chuẩn hóa 404/422/500/503; không chấp nhận field thừa trong body/response.
- Chốt null/scope, quy tắc frontend, công thức inventory chính xác theo notebook 5.3; đánh dấu Mock V1 cũ cần thay.
- Bổ sung OpenAPI examples synthetic, kiểm tra schema, Git do chủ repo cấp nhánh.
- Chờ trưởng nhóm phê duyệt. Không thay đổi Research Release V1.
