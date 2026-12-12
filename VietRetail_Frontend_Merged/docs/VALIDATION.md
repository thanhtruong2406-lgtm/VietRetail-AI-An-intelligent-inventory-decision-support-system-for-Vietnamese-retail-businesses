# Kiểm tra bản đề xuất 1.1.0

- Đã đọc API Contract, OpenAPI và mock_api.py V1; đối chiếu notebook 4.4, 4.5, 5.3, final_test_config_44.json, final_test_44.csv, final_test_by_store_44.csv, inventory_scenarios.csv, inventory_base_by_series.csv, shap_global_45.csv, shap_local_45.csv, feature_dictionary.csv và reference_metrics.json.
- Đã kiểm tra 23 schema bằng JSON Schema Draft 2020-12, 40 ví dụ response (10 success và 30 error), 1 request simulation và 3 ví dụ biên bằng jsonschema.
- Ví dụ chuẩn: 28 điểm, SHAP cộng được về dự báo, bảo toàn hàng/nhu cầu và cộng chi phí cho 2 model.
- Chưa chạy OpenAPI specification validator chuyên dụng (không có trong môi trường), chưa chạy Mock V1.1, chưa chạy Backend thật, chưa tái tạo dự báo thực. Ví dụ biên là ví dụ riêng cho schema, không phải một bộ dữ liệu nghiên cứu nhất quán.
- Không sửa Release V1, không train, không push GitHub.
- Trạng thái: DRAFT, chờ trưởng nhóm duyệt.
