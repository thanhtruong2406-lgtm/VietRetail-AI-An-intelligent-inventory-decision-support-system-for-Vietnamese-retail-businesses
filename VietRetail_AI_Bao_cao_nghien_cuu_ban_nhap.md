# VIETRETAIL AI
## Nghiên cứu dự báo doanh số và hỗ trợ quyết định tồn kho bằng học máy

**Bản nháp khoa học – ngày 02/12/2026**
**Trạng thái:** Đã đối chiếu kết quả thực nghiệm trong notebook `data_exploration(20261201-162711).ipynb` đến hết mục 4.3. Các chỉ số Final Test, SHAP và mô phỏng tồn kho cần bổ sung từ notebook tái lập mới nhất trước khi chốt báo cáo.

---

## Tóm tắt

Nghiên cứu VietRetail AI hướng đến xây dựng quy trình hỗ trợ dự báo doanh số và ra quyết định tồn kho cho các doanh nghiệp bán lẻ quy mô nhỏ và vừa. Trong giai đoạn thực nghiệm, nhóm sử dụng bộ dữ liệu Walmart M5 làm bộ dữ liệu chuẩn để kiểm tra quy trình phân tích, tiền xử lý, dự báo và đánh giá. Ba thành phần dữ liệu được sử dụng gồm lịch sử doanh số theo sản phẩm–cửa hàng, thông tin lịch và sự kiện, cùng giá bán theo tuần.

Nghiên cứu xây dựng bốn phương pháp dự báo cơ sở (Naive, SeasonalNaive7, SeasonalNaive28, Mean28) và mô hình LightGBM, sau đó so sánh trên hai cửa sổ backtesting, mỗi cửa sổ dài 28 ngày. Kết quả cho thấy Mean28 đạt WAPE trung bình 75,4724%, thấp hơn LightGBM không dùng giá (78,1151%) và cấu hình LightGBM có thêm đặc trưng giá lịch sử (78,1148%). Trong phạm vi hai lần backtesting này, chưa có bằng chứng cho thấy LightGBM cải thiện độ chính xác WAPE so với Mean28. Kết quả là cơ sở để thảo luận việc lựa chọn mô hình dựa trên thực nghiệm thay vì mặc định mô hình phức tạp sẽ tốt hơn.

Các bước giải thích mô hình bằng SHAP và mô phỏng quyết định tồn kho đã được đưa vào quy trình thực nghiệm. Tuy nhiên, kết luận định lượng cho các bước này cần được điền từ kết quả thực thi tương ứng trước khi công bố. Do Walmart M5 là dữ liệu bán lẻ tại Hoa Kỳ, nghiên cứu chưa thể khẳng định hiệu quả thực tế tại các cửa hàng thời trang Việt Nam nếu chưa kiểm chứng trên dữ liệu tại địa phương.

**Từ khóa:** Walmart M5; dự báo doanh số; LightGBM; WAPE; Feature Ablation; SHAP; mô phỏng tồn kho; khả năng tái lập.

## 1. Giới thiệu

Đối với hoạt động bán lẻ, quyết định nhập hàng cần cân bằng giữa rủi ro thiếu hàng và chi phí giữ tồn kho. Việc dự báo số lượng bán trong tương lai có thể hỗ trợ người quản lý lên kế hoạch nhập hàng, đặc biệt ở cấp độ từng sản phẩm tại từng cửa hàng. Tuy nhiên, doanh số bán lẻ thường có nhiều ngày bằng không, khác biệt đáng kể giữa sản phẩm và chịu ảnh hưởng của thời gian, sự kiện và giá bán.

Dự án VietRetail AI nghiên cứu một quy trình gồm chuẩn hóa dữ liệu, tạo đặc trưng theo thời gian, xây dựng mô hình dự báo, đánh giá sai số và sử dụng kết quả dự báo như đầu vào của bài toán mô phỏng tồn kho. Trọng tâm trước mắt là kiểm tra tính đúng đắn và khả năng tái lập của quy trình trên một bộ dữ liệu công khai, thay vì khẳng định đã có hệ thống hoạt động tại doanh nghiệp Việt Nam.

Mục tiêu nghiên cứu là (i) đánh giá mức độ phù hợp của các phương pháp dự báo cơ sở và LightGBM; (ii) kiểm tra ảnh hưởng của đặc trưng giá lịch sử và một phương án điều chỉnh độ phức tạp mô hình; (iii) chuẩn bị cơ chế diễn giải dự báo và đánh giá quyết định tồn kho dưới các giả định mô phỏng có công bố rõ ràng.

## 2. Dữ liệu và tiền xử lý

### 2.1. Nguồn và cấu trúc dữ liệu

Dữ liệu được lấy từ bộ Walmart M5. Các bảng sử dụng gồm `sales_train_validation.csv`, `calendar.csv` và `sell_prices.csv`. Bảng doanh số chứa 30.490 chuỗi sản phẩm–cửa hàng với 1.913 ngày lịch sử (từ `d_1` đến `d_1913`). Bảng lịch có 1.969 ngày và bảng giá bán có 6.841.121 bản ghi sản phẩm–cửa hàng–tuần.

Doanh số theo ngày được xem là số lượng bán quan sát được. Đây không nhất thiết là nhu cầu thực tế, vì trong trường hợp hết hàng, lượng khách muốn mua nhưng không được đáp ứng có thể không được ghi nhận. Dữ liệu không cung cấp đầy đủ trạng thái tồn kho để xác định chắc chắn tình huống này.

### 2.2. Đánh giá chất lượng dữ liệu

Nghiên cứu kiểm tra tính đầy đủ, tính duy nhất của khóa, tính hợp lệ về mặt số học và khả năng kết hợp giữa các bảng. Doanh số bằng không được giữ lại như một giá trị quan sát hợp lệ; không tự động coi là dữ liệu bị thiếu. Với giá bán, nghiên cứu phân biệt bản ghi giá gốc và các trường hợp không tìm thấy giá khi liên kết với khung thời gian doanh số.

Ở phép đánh giá độ bao phủ theo tổ hợp sản phẩm–cửa hàng–tuần lịch sử, có 6.597.201 tổ hợp tìm được giá trong tổng số 8.354.260 tổ hợp, tương ứng khoảng 78,97%; có 1.757.059 tổ hợp không tìm được giá. Các tổ hợp không có giá không được thay bằng giá trị 0. Thông tin về sự kiện trong `calendar.csv` được xử lý theo ngữ nghĩa không có sự kiện được ghi nhận.

### 2.3. Chia dữ liệu theo thời gian

Nghiên cứu dùng chiến lược rolling-origin với ba giai đoạn có độ dài đánh giá 28 ngày:

| Giai đoạn | Dữ liệu lịch sử được phép dùng | Giai đoạn đánh giá |
|---|---|---|
| Backtest 1 | `d_1`–`d_1829` | `d_1830`–`d_1857` |
| Backtest 2 | `d_1`–`d_1857` | `d_1858`–`d_1885` |
| Final Test | `d_1`–`d_1885` | `d_1886`–`d_1913` |

Final Test được giữ riêng trong bước lựa chọn và tinh chỉnh mô hình. Mô hình không được sử dụng doanh số thật của các ngày cần dự báo để xây dựng đặc trưng. Các biến trễ doanh số sử dụng độ trễ ít nhất 28 ngày, phù hợp với yêu cầu dự báo đồng thời 28 ngày tiếp theo.

## 3. Phương pháp nghiên cứu

### 3.1. Phương pháp dự báo cơ sở

Bốn phương pháp được sử dụng là Naive (lặp lại giá trị gần nhất), SeasonalNaive7 (lặp theo chu kỳ 7 ngày), SeasonalNaive28 (lặp theo chu kỳ 28 ngày) và Mean28 (sử dụng trung bình 28 ngày lịch sử gần nhất). Các phương pháp này tạo mức tham chiếu để xác định liệu mô hình học máy có thực sự cải thiện kết quả hay không.

### 3.2. Mô hình LightGBM

LightGBM được huấn luyện trên 30.490 chuỗi sản phẩm–cửa hàng. Tại mỗi Backtest, nhóm sử dụng các ngày mục tiêu trong 168 ngày lịch sử gần nhất, lấy cách nhau 3 ngày để giảm tài nguyên tính toán. Mỗi lần huấn luyện gồm 1.707.440 quan sát, trong khi mỗi lần đánh giá dự báo trên 853.720 quan sát (30.490 chuỗi × 28 ngày).

Cấu hình ban đầu gồm 180 cây, learning rate 0,06, `num_leaves=31`, `min_child_samples=80`, `reg_lambda=1,0` và `random_state=2026`. Mô hình đầu tiên dùng 17 đặc trưng, gồm sáu biến lịch sử doanh số, sáu biến lịch và năm biến định danh phân loại.

### 3.3. Thử nghiệm bổ sung giá và regularization

Thí nghiệm ablation so sánh ba cấu hình. Cấu hình A không có biến giá, dùng 17 đặc trưng. Cấu hình B giữ nguyên siêu tham số A nhưng bổ sung năm biến giá lịch sử, nâng tổng lên 22 đặc trưng. Cấu hình C cũng sử dụng 22 đặc trưng nhưng giảm `num_leaves` xuống 15, tăng `min_child_samples` lên 150 và `reg_lambda` lên 5,0. Mục tiêu là kiểm tra việc bổ sung giá và tăng mức điều chuẩn có cải thiện WAPE trong điều kiện thực nghiệm cố định hay không.

### 3.4. Chỉ số đánh giá

Nghiên cứu sử dụng MAE, RMSE và WAPE. WAPE được tính bằng:

\[
\mathrm{WAPE}=\frac{\sum_{i=1}^{N}|y_i-\hat{y}_i|}{\sum_{i=1}^{N}|y_i|}\times 100\%.
\]

WAPE càng thấp càng tốt khi mẫu đánh giá có tổng doanh số thực tế dương. Các giá trị WAPE trung bình được trình bày bên dưới là **trung bình số học của hai kết quả Backtest**, không phải WAPE gộp từ toàn bộ hai cửa sổ.

## 4. Kết quả thực nghiệm và thảo luận

### 4.1. So sánh các phương pháp dự báo cơ sở

| Phương pháp | WAPE trung bình (%) | MAE trung bình | RMSE trung bình |
|---|---:|---:|---:|
| **Mean28** | **75,4724** | **1,0395** | **2,3181** |
| SeasonalNaive7 | 87,4895 | 1,2050 | 2,7674 |
| SeasonalNaive28 | 90,8547 | 1,2514 | 2,9249 |
| Naive | 100,6696 | 1,3866 | 3,1388 |

Mean28 có WAPE trung bình thấp nhất trong bốn phương pháp cơ sở. Vì vậy, nhóm lựa chọn Mean28 làm đối chứng chính trong các thí nghiệm LightGBM.

### 4.2. LightGBM so với Mean28

| Giai đoạn | Mean28 WAPE (%) | LightGBM A WAPE (%) |
|---|---:|---:|
| Backtest 1 | 75,0324 | 77,6678 |
| Backtest 2 | 75,9124 | 78,5623 |
| **Trung bình** | **75,4724** | **78,1151** |

LightGBM A chưa vượt Mean28 về WAPE trong cả hai cửa sổ. Sai số WAPE trung bình của LightGBM A cao hơn Mean28 khoảng 2,6427 điểm phần trăm, tương đương mức tăng tương đối xấp xỉ 3,50%. Điều này cho thấy tính phức tạp của mô hình không bảo đảm cải thiện độ chính xác dự báo trên thiết kế thực nghiệm hiện tại.

### 4.3. Kết quả Feature Ablation

| Cấu hình | Đặc trưng | WAPE trung bình (%) | RMSE trung bình |
|---|---:|---:|---:|
| A – No Price | 17 | 78,1151 | 2,3353 |
| B – Price | 22 | **78,1148** | **2,3346** |
| C – Price + Regularization | 22 | 78,4845 | 2,3433 |

Trong ba cấu hình LightGBM, B có WAPE trung bình thấp nhất. Tuy nhiên, B chỉ thấp hơn A khoảng 0,0003 điểm phần trăm, một khác biệt rất nhỏ về mặt mô tả. Không có đủ cơ sở để diễn giải đây là cải thiện đáng kể hoặc có ý nghĩa thống kê. Cấu hình C có WAPE cao hơn B, cho thấy phương án regularization đã thử chưa mang lại hiệu quả tích cực trong hai cửa sổ đánh giá.

**Quyết định thực nghiệm:** Có thể dùng B làm cấu hình LightGBM được chọn để phân tích sâu hơn, đồng thời tiếp tục giữ Mean28 làm đối chứng chính. Không nên giới thiệu B là mô hình dự báo tốt nhất nếu xét tất cả phương pháp.

### 4.4. Final Test

**Chờ điền số liệu từ notebook `data_exploration_reproduced.ipynb`.** Bổ sung MAE, RMSE, WAPE của Mean28 và LightGBM B trên `d_1886`–`d_1913`, kèm phân tích theo cửa hàng và theo nhóm ngày nếu có. Chỉ báo cáo sau khi bảo đảm cấu hình mô hình đã được quyết định bằng Backtest, không lựa chọn lại mô hình dựa trên Final Test.

### 4.5. SHAP

**Chờ điền kết quả trực tiếp từ lần chạy SHAP.** Trình bày những đặc trưng quan trọng nhất, kiểm tra tính cộng được của phần đóng góp SHAP và một số ví dụ giải thích cục bộ. SHAP mô tả sự đóng góp đối với dự báo của mô hình, không chứng minh quan hệ nhân quả giữa đặc trưng và doanh số.

### 4.6. Mô phỏng quyết định tồn kho

**Chờ điền chỉ số thực nghiệm từ Chương 5.** Báo cáo rõ chính sách đặt hàng, tồn kho đầu kỳ, lead time, safety stock, quy tắc nhận hàng, chi phí giữ hàng và chi phí thiếu hàng. Phân biệt kết quả dự báo với kết quả của chính sách tồn kho; một mô hình WAPE thấp hơn không mặc nhiên có tổng chi phí tồn kho thấp hơn trong mọi kịch bản.

Nếu dùng doanh số quan sát làm đại diện cho nhu cầu, cần nêu đây là **proxy demand**, không phải nhu cầu thật chưa bị kiểm duyệt bởi tồn kho. Các chi phí mô phỏng không được gọi là chi phí thực tế bằng VND nếu chưa quy đổi và xác nhận với doanh nghiệp.

## 5. Hạn chế và hướng phát triển

Thứ nhất, nghiên cứu mới thực hiện hai cửa sổ Backtest, chưa có cơ sở để kết luận khác biệt sai số có ý nghĩa thống kê hoặc ổn định ở nhiều mùa vụ. Thứ hai, LightGBM mới được thử với một số cấu hình có kiểm soát, không phải tìm kiếm tối ưu trên không gian siêu tham số. Thứ ba, Walmart M5 là dữ liệu bán lẻ tại Hoa Kỳ, chưa đủ bằng chứng về khả năng chuyển giao sang ngành thời trang Việt Nam. Thứ tư, doanh số thực tế không phải lúc nào cũng phản ánh trọn vẹn nhu cầu do vấn đề thiếu hàng. Thứ năm, phần mô phỏng tồn kho dựa trên các giả định cần được công bố và kiểm định độ nhạy, không thể xem là thử nghiệm vận hành thực tế.

Hướng phát triển tiếp theo là kiểm tra trên dữ liệu cửa hàng tại Việt Nam; bổ sung thông tin tồn kho, chi phí nhập hàng, giá vốn, chương trình khuyến mãi và thời gian giao hàng thực tế; đồng thời mở rộng số cửa sổ backtesting và đánh giá các chính sách tồn kho trong nhiều tình huống vận hành.

## 6. Khả năng tái lập

Theo biên bản `reproducibility_results.csv` do người thực hiện kiểm tra trên máy cục bộ, tám hạng mục được báo cáo PASS: môi trường Python/thư viện, SHA-256 dữ liệu gốc, Baseline 4.1, LightGBM 4.2, Ablation 4.3, Final Test 4.4, SHAP 4.5 và Inventory Chương 5. Đây là bằng chứng về tính nhất quán của lần chạy theo các tiêu chí đã lập trình; không thay thế đánh giá tính hợp lệ khoa học hoặc hiệu quả triển khai thực tế. Cần lưu notebook kết quả, phiên bản thư viện, cấu hình, bảng số liệu và file đối chiếu trước khi nộp báo cáo.

## 7. Việc cần hoàn thiện trước khi nộp

Đối chiếu số liệu Final Test, SHAP và mô phỏng tồn kho với notebook đã thực thi; xác minh các kiểm tra Data Quality 7.6–7.8; đưa vào biểu đồ thực tế; bổ sung trích dẫn tài liệu gốc Walmart M5 và LightGBM; cập nhật danh sách tác giả, tên đơn vị và đúng biểu mẫu báo cáo được yêu cầu. Không sử dụng bản nháp này làm báo cáo cuối cùng nếu các mục chờ xác minh chưa được xử lý.
