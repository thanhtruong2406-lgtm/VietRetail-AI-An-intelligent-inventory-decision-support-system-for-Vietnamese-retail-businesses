[README.md](https://github.com/user-attachments/files/35696344/README.md)
# VietRetail AI

**Explainable Sales Forecasting & Inventory Decision Support**  
*Hệ thống nghiên cứu hỗ trợ dự báo doanh số và ra quyết định tồn kho, định hướng ứng dụng cho doanh nghiệp bán lẻ vừa và nhỏ tại Việt Nam.*

> **Trạng thái:** Đã hoàn thành và tái lập phần thực nghiệm AI trên dữ liệu Walmart M5. **Backend, dashboard và kiểm thử tích hợp chưa được triển khai** trong phiên bản nghiên cứu này.

## 1. Giới thiệu

Các cửa hàng bán lẻ cần ước lượng lượng hàng sẽ bán và quyết định nhập thêm bao nhiêu để cân bằng giữa thiếu hàng và tồn kho dư thừa. VietRetail AI thử nghiệm một quy trình gồm:

1. **Dự báo doanh số:** so sánh các baseline với LightGBM theo chuỗi sản phẩm–cửa hàng.
2. **Giải thích dự báo:** phân tích đóng góp của đặc trưng bằng SHAP đối với LightGBM.
3. **Hỗ trợ quyết định tồn kho:** đưa dự báo vào mô phỏng nhập hàng, đánh giá mức đáp ứng và chi phí theo các giả định.
4. **Trực quan hóa kết quả (đang phát triển):** xây dựng dashboard phục vụ người dùng không chuyên kỹ thuật.

**Phạm vi hiện tại:** nghiên cứu trên bộ dữ liệu Walmart M5, **không phải** thử nghiệm vận hành thực tế ở các cửa hàng thời trang Việt Nam. Các dự báo trong nghiên cứu là **doanh số quan sát được**, chưa phải nhu cầu tiềm ẩn khi hết hàng.

## 2. Kết quả thực nghiệm

Các chỉ số dưới đây được lấy từ notebook tái lập `reports/audit/data_exploration_reproduced.ipynb` (30.490 chuỗi sản phẩm–cửa hàng, chân trời dự báo 28 ngày).

### Backtesting – WAPE trung bình hai kỳ

| Phương pháp | WAPE ↓ |
|---|---:|
| Mean28 (baseline) | **75,4724%** |
| LightGBM A – Không có giá | 78,1151% |
| LightGBM B – Giá lịch sử | 78,1148% |
| LightGBM C – Giá + regularization | 78,4845% |

### Final Test – `d_1886` đến `d_1913`

| Phương pháp | WAPE ↓ |
|---|---:|
| **Mean28** | **75,0943%** |
| LightGBM B | 76,6505% |

- **Mean28 có WAPE thấp hơn** LightGBM B trên Final Test.
- LightGBM có **RMSE thấp hơn** Mean28 trong phép đánh giá này; do đó thứ hạng còn phụ thuộc chỉ số.
- Cấu hình B có WAPE gần tương đương cấu hình A trong backtesting; chưa có bằng chứng cho thấy nhóm đặc trưng giá tạo ra cải thiện đáng kể.

### Explainable AI và mô phỏng tồn kho

- Phân tích SHAP sử dụng **1.400 quan sát**, **22 đặc trưng** và đại diện **10 cửa hàng**. Đặc trưng có độ quan trọng toàn cục cao nhất là `rolling_mean_28`.
- Mô phỏng tồn kho chạy trên **30.490 chuỗi**, thời hạn **28 ngày**, với **7 kịch bản** thay đổi tham số.
- Ở kịch bản **Base**, tổng chi phí mô phỏng của Mean28 là **2.101.030,80 đơn vị chi phí**, so với **2.116.638,80** của LightGBM B.
- Đây là **chi phí giả định trong mô phỏng, không phải VND và không phải chi phí thực tế của Walmart**.

**Kết luận chính:** mô hình phức tạp hơn không nhất thiết đạt WAPE thấp hơn hoặc chi phí tồn kho giả định thấp hơn. Dự án đánh giá cả dự báo, khả năng giải thích và tác động đến quyết định tồn kho, thay vì chỉ tối ưu một chỉ số ML.

## 3. Cấu trúc repository

```text
.
├── notebooks/
│   └── data_exploration.ipynb          # Notebook nghiên cứu được đưa lên repo
├── reports/
│   ├── audit/
│   │   └── data_exploration_reproduced.ipynb  # Notebook đã chạy lại với output
│   ├── docs/                           # Data dictionary / báo cáo chất lượng (nếu có)
│   └── figures/                        # Biểu đồ nghiên cứu (nếu có)
├── M5_Forecasting.ipynb                # Notebook cũ ở root, cần rà soát trước khi dùng
└── .gitignore
```

Một số kết quả cũng được notebook xuất ra `reports/tables/`, `reports/figures/`, `reports/audit/` khi chạy. Các tệp này có thể khác nhau tùy phiên bản đã commit; kiểm tra nội dung thực tế của repository trước khi sử dụng.

**Lưu ý:** `reports/audit/data_exploration_reproduced.ipynb` là bản đã được kiểm tra đầu ra đến mục **7.4**. Các công việc Data Dictionary/Final Data Quality ở mục 7.5–7.8 có thể nằm trong các tệp `reports/docs/` hoặc trong phiên bản notebook cập nhật riêng, không được mặc định là đã có trong notebook tái lập này.

## 4. Dữ liệu Walmart M5

Nguồn: [Kaggle – M5 Forecasting Accuracy](https://www.kaggle.com/competitions/m5-forecasting-accuracy/data). Việc tải dữ liệu có thể yêu cầu đăng nhập và chấp nhận điều khoản cuộc thi.

Sau khi tải, đặt các tệp vào đúng cấu trúc sau, **không commit lên GitHub**:

```text
Data/
└── raw/
    └── m5-forecasting-accuracy/
        ├── calendar.csv
        ├── sell_prices.csv
        ├── sales_train_validation.csv
        └── sales_train_evaluation.csv
```

Lý do không lưu CSV gốc trên repository: chúng có dung lượng lớn, trong đó nhiều tệp vượt giới hạn **100 MiB** của GitHub. `.gitignore` phải bỏ qua `Data/` và lịch sử commit được push không được chứa các CSV lớn này.

### Quy tắc sử dụng dữ liệu

- Không thay doanh số `0` bằng giá trị thiếu. `0` là doanh số quan sát được; không chứng minh chắc chắn rằng không có nhu cầu.
- Không thay giá bán không được ghi nhận thành `0`.
- Chia train/backtest/final test theo **thứ tự thời gian**; tránh đưa nhãn tương lai vào đặc trưng.
- Chỉ sử dụng thông tin có thể biết tại thời điểm dự báo đối với các biến lịch, lịch sử doanh số và giá.

## 5. Môi trường và cách xem kết quả

Môi trường tái lập đã ghi nhận **Python 3.12** và **LightGBM 4.6.0** trên Windows. Các phiên bản thư viện chính trong biên bản thực nghiệm gồm NumPy 2.1.3, pandas 2.2.3, scikit-learn 1.7.2 và Matplotlib 3.9.2.

Có thể tạo môi trường để đọc và chạy notebook:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install numpy==2.1.3 pandas==2.2.3 scipy==1.16.2 scikit-learn==1.7.2 lightgbm==4.6.0 matplotlib==3.9.2 jupyter nbconvert ipykernel
```

> Trường hợp PowerShell chặn `Activate.ps1`, có thể dùng trực tiếp `.\.venv\Scripts\python.exe` thay cho `python` mà không cần thay đổi chính sách thực thi.

**Chỉ xem kết quả:** mở `reports/audit/data_exploration_reproduced.ipynb` trong VS Code/Jupyter. Notebook này đã chứa các output từ lần chạy tái lập.

**Muốn thực thi lại toàn bộ:** notebook sử dụng đường dẫn tương đối `../Data/raw/m5-forecasting-accuracy`, tính từ thư mục làm việc `notebooks/`. Do vậy hãy đặt bản notebook đầy đủ trong `notebooks/` trước khi chạy, đồng thời chuẩn bị dữ liệu M5 theo Mục 4:

```powershell
# Chạy tại thư mục gốc của repository
Copy-Item .\reports\audit\data_exploration_reproduced.ipynb .\notebooks\research_full.ipynb
cd .\notebooks
python -m jupyter notebook research_full.ipynb
```

Trong Jupyter chọn đúng kernel Python 3.12 rồi **Run All**. Quá trình chạy toàn bộ có thể tốn tài nguyên do huấn luyện trên nhiều chuỗi và tính SHA-256 cho các CSV lớn. Nếu chạy lại trong môi trường mới mà chưa có `reference_metrics.json`, bước tạo tham chiếu đầu tiên **không tự chứng minh** kết quả khớp với bản đã nghiệm thu; hãy so sánh với số liệu trong README và biên bản thực nghiệm đã lưu.

## 6. Quy trình nghiên cứu

1. **Data Understanding:** tìm hiểu Sales, Calendar và Sell Prices, xác định khóa liên kết.
2. **Data Quality:** kiểm tra completeness, uniqueness, validity và consistency.
3. **Preprocessing:** tách thời gian, xử lý thông tin sự kiện, xây dựng đặc trưng không rò rỉ tương lai.
4. **Forecasting:** Mean28, các baseline theo mùa vụ và LightGBM.
5. **Feature Ablation:** so sánh cấu hình có/không có giá và regularization.
6. **Final Test:** đánh giá độc lập trên `d_1886`–`d_1913`.
7. **Explainability:** giải thích LightGBM bằng đóng góp SHAP.
8. **Inventory Simulation:** mô phỏng nhập hàng và phân tích độ nhạy tham số.
9. **Audit & Reproducibility:** kiểm tra chéo và so sánh kết quả giữa các lần chạy.

Các phép kiểm tra trong notebook đã ghi nhận **15/15 mục kiểm tra chéo PASS** và **8/8 nhóm kiểm tra tái lập PASS**. Đây là nghiệm thu kỹ thuật trong phạm vi thiết kế, **không phải** kiểm chứng hiệu quả khi triển khai ở doanh nghiệp Việt Nam.

## 7. Phân chia công việc và kế hoạch phát triển

| Hạng mục | Trạng thái | Phạm vi |
|---|---|---|
| AI Research & Data | Hoàn thành thực nghiệm | Dataset, EDA, preprocessing, forecasting, SHAP, inventory simulation |
| Reproducibility & Báo cáo | Đã có kết quả | Notebook tái lập, bảng kiểm tra, báo cáo nghiên cứu |
| Backend/API | **Chưa triển khai** | Truy xuất kết quả dự báo, SHAP, thông số mô phỏng qua API |
| Frontend Dashboard | **Chưa triển khai** | Tổng quan, chọn SKU/cửa hàng, biểu đồ dự báo và tồn kho |
| Tích hợp & kiểm thử E2E | **Chưa triển khai** | Kiểm tra dữ liệu hiển thị khớp với kết quả nghiên cứu |
| Thử nghiệm tại cửa hàng Việt Nam | **Chưa thực hiện** | Cần dữ liệu bán hàng và tồn kho thực tế |

**Hợp đồng dữ liệu đề xuất cho nhóm phát triển:** `store_id`, `item_id` hoặc `id` chuỗi, ngày dự báo, hai chuỗi dự báo Mean28/LightGBM, thông tin SHAP tương ứng với LightGBM, tham số tồn kho và các chỉ số mô phỏng. Cần tách biệt **dữ liệu đã tính sẵn** và **khả năng dự báo/tính SHAP trực tiếp**; repository hiện tại chưa cung cấp API hay model service đã đóng gói.

### Định hướng API (chưa tồn tại)

- `GET /api/stores` – lấy danh sách cửa hàng.
- `GET /api/products?store_id=...` – lấy SKU của cửa hàng.
- `GET /api/forecast` – trả dự báo hoặc kết quả lưu sẵn theo SKU/cửa hàng.
- `GET /api/explain` – cung cấp giải thích đã tính cho trường hợp hỗ trợ.
- `POST /api/inventory/simulate` – thực hiện mô phỏng với tham số hợp lệ.

## 8. Giới hạn và đạo đức báo cáo kết quả

- **Domain gap:** Walmart M5 là dữ liệu bán lẻ ở Hoa Kỳ, không đại diện trực tiếp cho cửa hàng thời trang Việt Nam.
- **Observed sales ≠ latent demand:** thiếu dữ liệu về hết hàng và nhu cầu bị mất.
- **SHAP không phải quan hệ nhân quả:** giá trị SHAP phản ánh đóng góp trong mô hình LightGBM.
- **Mô phỏng không phải vận hành thật:** lượng tồn đầu kỳ, lead time và chi phí là giả định; không diễn giải thành lợi nhuận hay tiền VND.
- **Hai kỳ backtesting và một Final Test** không đủ để khẳng định một phương pháp vượt trội trong mọi hoàn cảnh.

## 9. Hợp tác phát triển

Để phát triển phần ứng dụng mà không ảnh hưởng phần nghiên cứu đã khóa:

```bash
git switch -c development
# Thực hiện thay đổi và commit trên nhánh development
# Sau đó tạo Pull Request vào main để review
```

Không thêm dữ liệu M5 gốc hoặc các file nhạy cảm vào repository. Không thay đổi kết quả thực nghiệm đã nghiệm thu nếu không lưu lại phiên bản và nêu rõ lý do.

---

**Project:** VietRetail AI  
**Research benchmark:** Walmart M5 Forecasting Accuracy  
**Repository:** [VietRetail AI trên GitHub](https://github.com/thanhtruong2406-lgtm/VietRetail-AI-An-intelligent-inventory-decision-support-system-for-Vietnamese-retail-businesses)
