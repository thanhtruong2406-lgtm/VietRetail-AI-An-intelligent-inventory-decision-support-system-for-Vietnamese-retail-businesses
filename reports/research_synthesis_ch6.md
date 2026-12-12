
# TỔNG HỢP KẾT QUẢ NGHIÊN CỨU VIETRETAIL AI

## 1. Tổng quan

Nghiên cứu xây dựng quy trình kết hợp
dự báo doanh số, Explainable AI
và mô phỏng quyết định tồn kho.

Dữ liệu thực nghiệm sử dụng Walmart M5,
ở cấp độ 30.490 chuỗi sản phẩm–cửa hàng.

Thí nghiệm sử dụng hai cửa sổ Backtesting
và một Final Test nội bộ dài 28 ngày.

Các kết quả dưới đây được sinh tự động
từ output của notebook.

## 2. Kết quả Backtesting

| Phương pháp | WAPE trung bình (%) |
| --- | --- |
| Mean28 | 75.4724 |
| LightGBM B_Price | 78.1148 |

**Nhận xét:** Mean28 có WAPE trung bình thấp hơn LightGBM B.

## 3. Kết quả Final Test

| Mô hình | MAE | RMSE | WAPE (%) | Bias |
| --- | --- | --- | --- | --- |
| Mean28 | 1.0411 | 2.2186 | 75.0943 | -0.0089 |
| LightGBM_B_Price | 1.0627 | 2.1584 | 76.6505 | 0.0193 |

Phương pháp có WAPE thấp hơn trên Final Test là Mean28.

Mức cải thiện WAPE tương đối của LightGBM
so với Mean28: -2.072%.

Giá trị dương thể hiện LightGBM có WAPE thấp hơn;
giá trị âm thể hiện LightGBM có WAPE cao hơn.

Final Test được dùng để đánh giá
các cấu hình đã khóa, không để tinh chỉnh lại mô hình.

## 4. Kết quả Explainable AI

Nghiên cứu sử dụng SHAP để phân tích
dự báo của LightGBM.

Năm đặc trưng có Mean Absolute SHAP cao nhất:

| Đặc trưng | Mean Absolute SHAP | Mean Signed SHAP |
| --- | --- | --- |
| rolling_mean_28 | 0.56972 | -0.07817 |
| rolling_mean_7 | 0.20873 | -0.07270 |
| item_id | 0.17262 | -0.00871 |
| day_of_week | 0.09454 | -0.04196 |
| lag_28 | 0.06318 | -0.02074 |

Đặc trưng xếp hạng đầu tiên: **rolling_mean_28**.

Kết quả SHAP mô tả hành vi mô hình
trong mẫu được phân tích, không chứng minh
mối quan hệ nhân quả.

## 5. Kết quả mô phỏng tồn kho

### 5.1. Kịch bản Base

| Mô hình | Tổng lượng đặt | Fill Rate (%) | Lượng thiếu giả định | Tồn cuối kỳ | Tổng chi phí giả định |
| --- | --- | --- | --- | --- | --- |
| Mean28 | 969,449.000 | 87.439 | 148,677.000 | 239,352.000 | 2,101,030.800 |
| LightGBM_B_Price | 963,021.000 | 86.964 | 154,292.000 | 238,539.000 | 2,116,638.800 |

**Nhận xét:** Mean28 có tổng chi phí giả định thấp hơn trong kịch bản Base.

Chênh lệch chi phí LightGBM - Mean28:
15,608.000 đơn vị chi phí giả định.

### 5.2. Phân tích độ nhạy

| Kịch bản | Chi phí Mean28 | Chi phí LightGBM | Chênh lệch chi phí | Chi phí thấp hơn |
| --- | --- | --- | --- | --- |
| Base | 2,101,030.800 | 2,116,638.800 | 15,608.000 | Mean28 |
| Lead_0 | 2,642,106.300 | 2,682,566.900 | 40,460.600 | Mean28 |
| Lead_14 | 2,578,908.300 | 2,571,145.000 | -7,763.300 | LightGBM_B_Price |
| Penalty_10 | 2,844,415.800 | 2,888,098.800 | 43,683.000 | Mean28 |
| Penalty_2 | 1,654,999.800 | 1,653,762.800 | -1,237.000 | LightGBM_B_Price |
| Safety_0 | 2,074,159.000 | 2,100,739.800 | 26,580.800 | Mean28 |
| Safety_4 | 2,174,434.700 | 2,175,894.800 | 1,460.100 | Mean28 |

Các kịch bản sử dụng tham số giả định
và không đại diện cho chi phí thực tế của Walmart.

Riêng thay đổi shortage penalty chỉ thay đổi
chi phí đánh giá, không tự động thay đổi
chính sách tính lượng đặt hàng.

## 6. Đóng góp nghiên cứu

Nghiên cứu thực hiện:

- Đánh giá tính toàn vẹn của dữ liệu.
- Thiết kế Backtesting theo thời gian.
- Xây dựng các mô hình Baseline và LightGBM.
- Kiểm tra Feature Ablation.
- Phân tích SHAP.
- Mô phỏng quyết định tồn kho theo các giả định.
- Đánh giá tác động của dự báo đến chi phí mô phỏng.

## 7. Giới hạn

- Walmart M5 không đại diện trực tiếp cho
  thị trường thời trang Việt Nam.
- Doanh số quan sát không đồng nhất
  với nhu cầu thực tế trong mọi trường hợp.
- Tồn kho ban đầu và chi phí được giả định.
- Mô phỏng chưa bao gồm tái đặt hàng liên tục.
- Các chỉ số chưa phải WRMSSE chính thức của M5.
- SHAP không chứng minh quan hệ nhân quả.
- Số cửa sổ Backtesting còn hạn chế.
- Final Test là khoảng kiểm tra nội bộ của nghiên cứu,
  không phải tập kiểm tra chính thức của cuộc thi M5.

## 8. Kết luận

Mean28 có WAPE trung bình thấp hơn LightGBM B.

Phương pháp có WAPE thấp hơn trên Final Test là Mean28.

Mean28 có tổng chi phí giả định thấp hơn trong kịch bản Base.

Nghiên cứu cho thấy quy trình kết nối
dự báo doanh số, giải thích mô hình
và mô phỏng quyết định tồn kho
có thể được triển khai ở cấp độ sản phẩm–cửa hàng.

Tuy nhiên, kết quả mô phỏng hiện tại
chưa chứng minh hiệu quả kinh tế khi vận hành thực tế.

Để ứng dụng tại doanh nghiệp thời trang Việt Nam,
cần thu thập và đánh giá thêm dữ liệu bán hàng,
tồn kho, đơn nhập, lead time và chi phí vận hành.
