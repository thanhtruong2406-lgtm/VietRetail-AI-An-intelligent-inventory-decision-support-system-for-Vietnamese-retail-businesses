# DATA QUALITY FINAL REPORT – VIETRETAIL AI

## 1. Mục tiêu

Tài liệu tổng hợp chất lượng dữ liệu Walmart M5,
phục vụ nghiên cứu dự báo doanh số
và hỗ trợ quyết định tồn kho.

## 2. Kết quả kiểm tra dữ liệu gốc

| Nhóm | Chỉ số | Giá trị |
| --- | --- | --- |
| Sales | Số chuỗi | 30,490.0000 |
| Sales | Số quan sát doanh số | 58,327,370.0000 |
| Sales | Số doanh số bằng 0 | 39,777,094.0000 |
| Sales | Tỷ lệ doanh số bằng 0 (%) | 68.1963 |
| Sales | Giá trị thiếu | 0.0000 |
| Sales | Giá trị âm | 0.0000 |
| Sales | Giá trị không nguyên | 0.0000 |
| Sales | Tổng doanh số | 65,695,409.0000 |
| Calendar | Số dòng | 1,969.0000 |
| Sell Prices | Số bản ghi | 6,841,121.0000 |
| Sell Prices | Giá trị thiếu gốc | 0.0000 |
| Sell Prices | Giá không hợp lệ | 0.0000 |
| Sell Prices | Bản ghi giá thuộc tuần Sales | 6,597,201.0000 |

## 3. Tình trạng trường sự kiện

| Trường | Số giá trị thiếu | Tỷ lệ thiếu (%) |
| --- | --- | --- |
| event_name_1 | 1807 | 91.7725 |
| event_type_1 | 1807 | 91.7725 |
| event_name_2 | 1964 | 99.7461 |
| event_type_2 | 1964 | 99.7461 |

Giá trị thiếu ở các trường sự kiện
được diễn giải theo ngữ nghĩa không có
sự kiện được ghi nhận.

## 4. Trước và sau tiền xử lý trên mẫu

| Chỉ số | Trước | Sau |
| --- | --- | --- |
| Số dòng | 16,800.0000 | 16,800.0000 |
| Tổng doanh số | 29,162.0000 | 29,162.0000 |
| Giá bán thiếu sau JOIN | 0.0000 | 0.0000 |
| event_name_1 thiếu | 15,100.0000 | 0.0000 |
| event_name_2 thiếu | 16,800.0000 | 0.0000 |

Phép kiểm tra này chỉ áp dụng cho mẫu
100 chuỗi sản phẩm–cửa hàng.

## 5. Tính nhất quán Feature Engineering

| Đặc trưng | Số quan sát | Số sai lệch | Sai lệch tuyệt đối lớn nhất | Kết quả |
| --- | --- | --- | --- | --- |
| lag_28 | 600 | 0 | 0.0000 | PASS |
| lag_35 | 600 | 0 | 0.0000 | PASS |
| lag_56 | 600 | 0 | 0.0000 | PASS |
| rolling_mean_7 | 600 | 0 | 0.0000 | PASS |
| rolling_mean_28 | 600 | 0 | 0.0000 | PASS |
| rolling_std_28 | 600 | 0 | 0.0000 | PASS |
| day_of_week | 600 | 0 | 0.0000 | PASS |
| month | 600 | 0 | 0.0000 | PASS |
| is_weekend | 600 | 0 | 0.0000 | PASS |
| event_flag_1 | 600 | 0 | 0.0000 | PASS |
| event_flag_2 | 600 | 0 | 0.0000 | PASS |
| snap | 600 | 0 | 0.0000 | PASS |
| price_lag_28 | 600 | 0 | 0.0000 | PASS |
| price_lag_28_missing | 600 | 0 | 0.0000 | PASS |

Phép đối chiếu thực hiện trên cùng
mã chuỗi và ngày mục tiêu.

## 6. Các giới hạn dữ liệu

- Doanh số bằng 0 không chứng minh không có nhu cầu.
- Giá thiếu sau JOIN không có nghĩa giá bằng 0.
- Không có bản ghi giá không chứng minh chắc chắn
  sản phẩm chưa được bán.
- Dữ liệu chưa có đầy đủ tồn kho thực tế.
- Chi phí tồn kho của Chương 5 là tham số giả định.
- Walmart M5 không đại diện trực tiếp
  cho cửa hàng thời trang Việt Nam.

## 7. Kết luận kiểm tra

Data Quality gốc: PASS.

Pipeline Consistency trên mẫu:
PASS.

Phạm vi đối chiếu đặc trưng:
14 đặc trưng trên
600 quan sát.

Đã kiểm tra giá lịch sử trong so sánh:
Có.

Các kết quả trên là kiểm tra kỹ thuật
trong phạm vi được mô tả,
không thay thế việc kiểm chứng hiệu quả
tại doanh nghiệp Việt Nam.
