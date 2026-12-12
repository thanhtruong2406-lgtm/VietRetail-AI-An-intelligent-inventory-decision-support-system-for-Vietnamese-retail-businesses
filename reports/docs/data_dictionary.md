# DATA DICTIONARY – VIETRETAIL AI

## 1. Mục đích

Tài liệu mô tả cấu trúc dữ liệu Walmart M5
và các đặc trưng được sử dụng trong LightGBM B_Price.

## 2. Dữ liệu gốc

| Bảng | Trường | Kiểu dữ liệu | Mô tả |
| --- | --- | --- | --- |
| Sales | id | Chuỗi | Định danh chuỗi sản phẩm–cửa hàng |
| Sales | item_id | Chuỗi | Mã sản phẩm |
| Sales | dept_id | Chuỗi | Mã department |
| Sales | cat_id | Chuỗi | Mã category |
| Sales | store_id | Chuỗi | Mã cửa hàng |
| Sales | state_id | Chuỗi | Mã tiểu bang |
| Sales | d_1 ... d_1913 | Số nguyên | Số lượng bán theo ngày; 1.913 cột lịch sử |
| Calendar | date | Ngày | Ngày theo lịch |
| Calendar | wm_yr_wk | Số nguyên | Mã tuần Walmart |
| Calendar | weekday | Chuỗi | Tên thứ trong tuần |
| Calendar | wday | Số nguyên | Thứ trong tuần theo quy ước M5 |
| Calendar | month | Số nguyên | Tháng |
| Calendar | year | Số nguyên | Năm |
| Calendar | d | Chuỗi | Khóa ngày d_1, d_2, ... |
| Calendar | event_name_1 | Chuỗi/NaN | Tên sự kiện thứ nhất; NaN khi không ghi nhận |
| Calendar | event_type_1 | Chuỗi/NaN | Loại sự kiện thứ nhất |
| Calendar | event_name_2 | Chuỗi/NaN | Tên sự kiện thứ hai |
| Calendar | event_type_2 | Chuỗi/NaN | Loại sự kiện thứ hai |
| Calendar | snap_CA | Nhị phân | Cờ SNAP tại California |
| Calendar | snap_TX | Nhị phân | Cờ SNAP tại Texas |
| Calendar | snap_WI | Nhị phân | Cờ SNAP tại Wisconsin |
| Sell Prices | store_id | Chuỗi | Mã cửa hàng |
| Sell Prices | item_id | Chuỗi | Mã sản phẩm |
| Sell Prices | wm_yr_wk | Số nguyên | Mã tuần giá |
| Sell Prices | sell_price | Số thực/NaN | Giá bán theo sản phẩm–cửa hàng–tuần |

## 3. Bộ đặc trưng dự báo

| Đặc trưng | Nhóm | Cách tính / Ý nghĩa |
| --- | --- | --- |
| lag_28 | Sales History | Doanh số tại t-28 |
| lag_35 | Sales History | Doanh số tại t-35 |
| lag_56 | Sales History | Doanh số tại t-56 |
| rolling_mean_7 | Sales History | Trung bình doanh số từ t-34 đến t-28 |
| rolling_mean_28 | Sales History | Trung bình doanh số từ t-55 đến t-28 |
| rolling_std_28 | Sales History | Độ lệch chuẩn mẫu doanh số từ t-55 đến t-28 |
| day_of_week | Calendar | Thứ trong tuần: thứ Hai = 0, Chủ nhật = 6 |
| month | Calendar | Tháng của ngày dự báo |
| is_weekend | Calendar | 1 nếu thứ Bảy hoặc Chủ nhật; ngược lại 0 |
| event_flag_1 | Calendar | 1 nếu có event_name_1, ngược lại 0 |
| event_flag_2 | Calendar | 1 nếu có event_name_2, ngược lại 0 |
| snap | Calendar | Cờ SNAP tương ứng với tiểu bang của cửa hàng |
| item_id | Categorical | Mã sản phẩm được mã hóa phân loại |
| dept_id | Categorical | Mã department được mã hóa phân loại |
| cat_id | Categorical | Mã category được mã hóa phân loại |
| store_id | Categorical | Mã cửa hàng được mã hóa phân loại |
| state_id | Categorical | Mã tiểu bang được mã hóa phân loại |
| price_lag_28 | Price | Giá ghi nhận tại ngày t-28 |
| price_lag_56 | Price | Giá ghi nhận tại ngày t-56 |
| price_change_28_56 | Price | (price_lag_28 - price_lag_56) / price_lag_56; NaN nếu không đủ giá hợp lệ |
| price_lag_28_missing | Price | 1 nếu price_lag_28 thiếu, ngược lại 0 |
| price_lag_56_missing | Price | 1 nếu price_lag_56 thiếu, ngược lại 0 |

## 4. Khóa liên kết

- Sales và Calendar: `d`.
- Calendar và Sell Prices:
  `store_id`, `item_id`, `wm_yr_wk`,
  sau khi kết hợp thông tin tương ứng.
- Khóa duy nhất của Sell Prices:
  `(store_id, item_id, wm_yr_wk)`.
- Khóa quan sát sau chuyển đổi Long:
  `(id, d)`.

## 5. Quy tắc xử lý dữ liệu

- Không chỉnh sửa các CSV gốc.
- Không loại bỏ doanh số bằng 0 chỉ vì giá trị bằng 0.
- Giá không có bản ghi được giữ là NaN.
- Không thay giá thiếu bằng giá bán bằng 0.
- Các lag doanh số sử dụng độ trễ tối thiểu 28 ngày.
- Các đặc trưng giá dùng thông tin giá lịch sử.
- Mã categorical là mã phân loại, không mang quan hệ
  thứ tự hoặc khoảng cách số học.
- Những đặc trưng lịch tương lai được sử dụng trên
  giả định thông tin đó được biết tại thời điểm dự báo.

## 6. Giới hạn

Dữ liệu mô tả doanh số quan sát được,
không đầy đủ nhu cầu không được đáp ứng do hết hàng.

Giá bán không phải giá nhập hoặc chi phí tồn kho.

Dữ liệu Walmart M5 chưa đại diện trực tiếp
cho cửa hàng thời trang Việt Nam.

## 7. Trạng thái đối chiếu

Đã xác minh cấu trúc ba tệp dữ liệu gốc.

Đối chiếu với đặc trưng mô hình:
ĐẠT.
