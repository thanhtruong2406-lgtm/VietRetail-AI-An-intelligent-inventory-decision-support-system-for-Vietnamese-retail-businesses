# VIETRETAIL AI — PROJECT WORKING RULES

**Version:** 1.3 (APPROVED — Research Quality & Business Readiness)
**Ngày:** 23/10/2026
**Áp dụng:** Toàn bộ nghiên cứu, notebook, mã nguồn, báo cáo, dashboard và bài bảo vệ VietRetail AI.

## 1. Mục tiêu cố định

Nghiên cứu hệ thống **dự báo nhu cầu và hỗ trợ quyết định nhập hàng** cho shop thời trang Việt Nam, kết hợp forecasting, Explainable AI và mô phỏng tồn kho. Đánh giá bằng cả **sai số dự báo** lẫn **chi phí/mức phục vụ trong mô phỏng**.

- Walmart M5 là **benchmark quốc tế**, không đại diện mặc nhiên cho thị trường Việt Nam.
- Dữ liệu thời trang Việt Nam dùng làm case study/kiểm chứng theo đúng nguồn gốc: dữ liệu thực khác dữ liệu tổng hợp/mô phỏng.
- Phạm vi 8 tuần, nhóm 6 người; chưa mở rộng sang chatbot, CV, tự động đặt hàng hoặc deep learning nếu chưa được duyệt.

## 2. Vai trò và quyền quyết định

**Thanh (Project Owner):** phê duyệt mục tiêu, phạm vi, thay đổi lớn, đóng chương và nội dung báo cáo cuối. Chạy code trên máy, gửi kết quả thực tế để kiểm chứng.

**ChatGPT (Research/Technical Assistant):** đề xuất phương án, viết Markdown/code từng bước, giải thích cơ sở khoa học, xem kết quả, phát hiện sai sót và báo cáo rủi ro. **Không tự tuyên bố kết quả chạy, không tự đánh dấu hoàn thành, không tự đổi phạm vi.**

## 3. Quy tắc triển khai từng chương (Stage Gate)

Chỉ làm **một chương đang hoạt động** tại mỗi thời điểm. Mỗi chương gồm:

1. **Scope:** mục tiêu, đầu vào, đầu ra và câu hỏi nghiên cứu liên quan.
2. **Markdown:** mô tả lý thuyết, dữ liệu, giả định, công thức, phương pháp.
3. **Code:** ô Jupyter nhỏ, chú thích tiếng Việt, chạy được theo thứ tự từ trên xuống.
4. **Evidence:** bảng/biểu đồ/log kết quả thực chạy, không điền số tưởng tượng.
5. **Analysis:** nhận xét bám đúng bằng chứng và giới hạn.
6. **Review:** kiểm tra đường dẫn, thứ tự chạy, dữ liệu rò rỉ, tính tái lập và chất lượng diễn giải.
7. **Gate:** chỉ chuyển chương sau khi Thanh xác nhận "Chương X đạt — sang chương Y".

Nếu thiếu kết quả, **dừng ở bước cần bằng chứng** và yêu cầu output/screenshot/file, không giả định thành công.

## 4. Quy tắc dữ liệu và đạo đức nghiên cứu

- Lưu dữ liệu gốc dưới `Data/raw/`, không chỉnh sửa trực tiếp; dữ liệu biến đổi dưới `Data/processed/`.
- Ghi rõ **nguồn, thời gian tải, phiên bản, quyền sử dụng, schema và dữ liệu thực/tổng hợp**.
- Không công khai dữ liệu khách hàng hoặc doanh nghiệp chưa được phép. Ưu tiên dữ liệu đã ẩn danh; không đưa thông tin nhạy cảm vào GitHub.
- Không ghép tùy tiện M5 và dữ liệu thời trang Việt Nam thành một tập huấn luyện.
- Sales không đồng nghĩa tuyệt đối với demand khi có stockout; giá trị 0 không mặc nhiên là lỗi hoặc nhu cầu bằng 0.
- Tham số tồn kho thiếu trong M5 (lead time, holding/shortage cost, stockout, inventory history) phải được gắn nhãn **giả định mô phỏng**.

## 5. Quy tắc thực nghiệm khoa học

- Trước huấn luyện: chốt target, horizon, unit of analysis, cutoffs, baseline và metric.
- **Không random train/test split** cho chuỗi thời gian; sử dụng holdout theo thời gian và rolling-origin backtesting.
- Feature tại thời điểm dự báo chỉ dùng thông tin thực sự khả dụng lúc đó; không leakage từ future lag, rolling, giá/khuyến mãi tương lai.
- Có baseline (ít nhất Seasonal Naive), so sánh công bằng, phân tích nhóm SKU và ablation.
- Với M5, dùng WRMSSE chuẩn khi so sánh benchmark; thêm MAE/WAPE/Bias thích hợp. Không gọi chỉ số khác là WRMSSE.
- Báo cáo thất bại, kết quả âm và độ bất định trung thực; không chọn riêng kết quả đẹp.
- SHAP là giải thích **đầu ra mô hình**, không tự chứng minh nhân quả.
- So sánh forecast models dưới **cùng chính sách tồn kho** trước khi so sánh các chính sách khác nhau.
- Tất cả kịch bản mô phỏng phải công bố giả định, đơn vị, phương pháp tính và sensitivity analysis; không gọi tiết kiệm mô phỏng là ROI đã đạt ngoài doanh nghiệp.

## 5A. Quy tắc tối ưu hóa mô hình (Model Optimization)

**Mục tiêu:** cải thiện năng lực dự báo **ngoài mẫu**, độ ổn định, chi phí tính toán và giá trị quyết định tồn kho; không chạy tuning vô hạn hoặc tối ưu cho một điểm test.

### 5A.1. Thứ tự tối ưu bắt buộc

1. **Chốt baseline và giao thức:** lưu kết quả Seasonal Naive, Moving Average (khi phù hợp) và mô hình ML chưa tuning trên cùng rolling-origin validation.
2. **Chẩn đoán trước khi sửa:** phân tích lỗi theo horizon, nhóm SKU (smooth/intermittent/lumpy), cửa hàng, sản phẩm, giai đoạn; xác định underfitting, overfitting, bias hoặc leakage.
3. **Feature optimization:** thử lag/rolling/calendar/price/promotion theo các nhóm ablation đã định; chỉ dùng thông tin khả dụng lúc dự báo.
4. **Hyperparameter optimization:** Random Search hoặc Optuna với **ngân sách thử nghiệm cố định từ trước**, seed, không gian tìm kiếm và tiêu chí rõ ràng. Tránh Grid Search quá lớn khi tài nguyên hạn chế.
5. **Regularization và early stopping:** tối ưu độ tổng quát hóa (ví dụ LightGBM: num_leaves, max_depth, min_data_in_leaf, learning_rate, feature_fraction; XGBoost: max_depth, min_child_weight, subsample, colsample_bytree, reg_lambda).
6. **Efficiency optimization:** đo thời gian train/inference, RAM và kích thước model; chỉ đổi tăng độ phức tạp khi lợi ích vượt chi phí.
7. **Decision optimization:** sau khi chốt mô hình dự báo, tối ưu ngưỡng/quantile hoặc chính sách nhập hàng trên tập validation mô phỏng, không dùng tập test cuối.

### 5A.2. Chống overfitting và data leakage khi tuning

- Tách **train / validation / final test** theo thời gian; có thể dùng rolling-origin folds bên trong giai đoạn train/validation.
- Chọn feature, hyperparameter, ensemble weight, inventory-policy parameter **chỉ trên train/validation**. Final test chỉ dùng một lần để báo cáo sau khi khóa cấu hình.
- Nếu sửa phương pháp sau khi đã nhìn final test, phải ghi nhận rõ việc test không còn là holdout độc lập và thiết lập đánh giá mới khi có thể.
- Bất kỳ scaler, imputer, feature selector hay target encoding đều chỉ fit trên dữ liệu quá khứ của từng fold.
- Không tối ưu trên một SKU đẹp rồi khái quát cho mọi SKU; báo cáo mức thay đổi theo nhóm và khoảng thời gian.

### 5A.3. Các mục tiêu, metric và tiêu chí chọn mô hình

- **M5:** ưu tiên WRMSSE chuẩn của benchmark, kèm MAE/WAPE/Bias và phân tích nhóm.
- **Dữ liệu thời trang Việt Nam:** metric chính phải được chốt trước (ví dụ WAPE/MAE theo SKU/horizon); chú ý mẫu số WAPE bằng 0 và nhu cầu gián đoạn.
- **Inventory:** so sánh tổng chi phí mô phỏng, fill rate, stockout và vốn cần nhập hàng dưới cùng kịch bản.
- **Hiệu quả tài nguyên:** thời gian huấn luyện, suy luận và RAM.
- Mô hình cuối không nhất thiết có metric duy nhất thấp nhất: lựa chọn theo **đa mục tiêu**, trình bày trade-off giữa sai số, độ ổn định, chi phí chạy và tác động kinh doanh.
- Không đưa ra một ngưỡng cải thiện tối thiểu tùy tiện. Nếu chênh lệch nhỏ/không ổn định, ưu tiên mô hình đơn giản và báo cáo kết quả trung thực.

### 5A.4. Nhật ký bắt buộc cho mỗi thí nghiệm

| Trường | Cần ghi |
|---|---|
| Experiment ID | Ví dụ EXP-001 |
| Hypothesis | Tại sao cải tiến này có thể hữu ích |
| Dataset / split / horizon | Phiên bản dữ liệu, cutoff, fold |
| Features / model / params | Cấu hình chính xác |
| Seed / runtime | Seed, thời gian, phần cứng nếu biết |
| Forecast metrics | Train, validation; final test chỉ sau khi khóa |
| Inventory metrics | Nếu thí nghiệm đánh giá quyết định |
| Kết luận | Cải thiện, không cải thiện, trade-off và bước tiếp |

### 5A.5. Điều kiện kết thúc tối ưu

Tối ưu được xem là hoàn thành khi đã: (a) so sánh được baseline và ít nhất một mô hình tuning; (b) lưu cấu hình tốt nhất trên validation; (c) làm ablation và phân tích lỗi; (d) đo tài nguyên; (e) khóa mô hình trước final test; (f) ghi nhận cả cải tiến lẫn thất bại; (g) Thanh duyệt kết quả. Không kéo dài tuning làm trễ XAI và mô phỏng tồn kho.

### 5A.6. Bắt buộc giảng giải nguyên lý trước khi tối ưu

**Mỗi kỹ thuật tối ưu phải được giải thích trước khi chạy code**, theo đúng mẫu sau:

1. **Vấn đề cần sửa:** dựa trên metric/biểu đồ nào thấy mô hình đang underfit, overfit, bias, sai theo horizon hay tốn tài nguyên?
2. **Nguyên lý:** giải thích trực giác và cơ chế thuật toán; khi có công thức quan trọng phải nêu rõ ký hiệu và ảnh hưởng của từng tham số.
3. **Tại sao chọn cách này:** cơ sở khoa học, khi nào phù hợp, ưu/nhược điểm, các lựa chọn khác và lý do không chọn chúng.
4. **Cách thực hiện:** thay đổi tham số hoặc feature nào, phạm vi thử nghiệm, code có chú thích và cách kiểm soát ngẫu nhiên/tài nguyên.
5. **Giả thuyết trước khi chạy:** kỳ vọng metric nào thay đổi theo hướng nào và trade-off có thể xảy ra; không cam kết cải thiện.
6. **Đo lường sau khi chạy:** bảng trước–sau cùng split/metric, thời gian/RAM, tính ổn định qua folds và tác động tồn kho nếu có.
7. **Giải thích kết quả:** vì sao có hoặc không có cải thiện, nguyên nhân khả dĩ, giới hạn và bước tiếp theo; phân biệt điều quan sát với suy luận.
8. **Câu hỏi phản biện:** tối thiểu 2 câu hỏi giảng viên có thể hỏi về cơ chế, lựa chọn hoặc độ tin cậy, kèm câu trả lời dựa trên thực nghiệm.

**Ví dụ chuẩn bắt buộc (không phải kết quả thí nghiệm):** Khi điều chỉnh `num_leaves` của LightGBM, phải giải thích rằng số lá lớn hơn tăng năng lực biểu diễn và có thể giảm training error nhưng làm tăng độ phức tạp, nguy cơ overfit và chi phí tính toán. Sau đó mới so sánh cấu hình trên rolling validation, không kết luận tham số lớn hơn luôn tốt hơn.

Không chấp nhận các giải thích kiểu "tăng tham số để mô hình chính xác hơn" mà thiếu cơ chế, bằng chứng và phân tích đánh đổi. Nếu Thanh chưa hiểu nguyên lý, tạm dừng tuning để giải thích hoặc làm ví dụ nhỏ trước.

## 5B. Chuẩn chất lượng nghiên cứu và tính ứng dụng

### 5B.1. Research Traceability — Bắt buộc

- Mọi nhận định định lượng trong báo cáo phải dẫn đến **dataset/version → mã thí nghiệm → cấu hình → split → bảng/biểu đồ output**.
- Không ghi kết luận không thể kiểm chứng hoặc sử dụng số liệu minh họa như số liệu thực.
- Tập dữ liệu, mô hình và biểu đồ được trích dẫn thống nhất bằng ID; bảng kết quả cuối không được sao chép số thủ công mà không đối soát với notebook.

### 5B.2. Scientific Validation — Bắt buộc

- Đánh giá theo thời gian và báo cáo mức biến thiên/khoảng tin cậy khi dữ liệu đủ điều kiện; không chọn riêng fold đẹp.
- So sánh cùng đơn vị phân tích, horizon, tập quan sát và điều kiện mô phỏng.
- Phân tích nhóm sản phẩm, failure cases và trade-off; phân biệt ý nghĩa thống kê với ý nghĩa kinh doanh.
- Nêu rõ giả thuyết trước thí nghiệm và tiêu chí đánh giá; kết quả phủ định giả thuyết cũng phải được báo cáo.

### 5B.3. Business Reality Check — Bắt buộc

- Trước mỗi chức năng hoặc khuyến nghị nhập hàng, trả lời: ai sử dụng, quyết định nào thay đổi, dữ liệu đầu vào có sẵn tại thời điểm ra quyết định không?
- Mô hình tồn kho phải làm rõ: ngân sách, lead time, hàng trên đường, MOQ/quy cách đóng gói (nếu có dữ liệu), chi phí và mục tiêu phục vụ.
- Các điều kiện không có dữ liệu thực phải được ghi nhãn **giả định** và kiểm tra độ nhạy; không gọi kết quả mô phỏng là mức tiết kiệm đã xác nhận.
- Đề xuất nào không khả thi trong hạn mức vốn hoặc quy tắc đặt hàng phải bị loại hoặc điều chỉnh trước khi hiển thị trên dashboard.

### 5B.4. Reproducibility — Bắt buộc

- Mỗi thí nghiệm ghi data version, code revision/commit, package versions, seed, feature set, train/validation/test cutoffs, hyperparameters và cách tính metric.
- Notebook phải **Restart & Run All** thành công hoặc ghi rõ môi trường/phụ thuộc chưa thể tái lập; kết quả cuối được lưu có tổ chức.
- Dùng đường dẫn tương đối/cấu hình tập trung; không hardcode đường dẫn tuyệt đối theo máy cá nhân vào các module nghiên cứu.

### 5B.5. Decision & Failure Log — Bắt buộc

- Lưu cả thử nghiệm thành công lẫn thất bại, lý do chọn/loại mô hình và thay đổi các quyết định nghiên cứu quan trọng.
- Mỗi quyết định phải có ngày, người duyệt, evidence ID, trade-off và ảnh hưởng đến phạm vi/tiến độ.
- Không xóa kết quả bất lợi, không báo cáo cherry-picking; nếu phát hiện sai sót, sửa và chú thích phiên bản thay vì che giấu.

### 5B.6. Deployment & Monitoring — Mở rộng, không chặn nghiệm thu

- Thiết kế sơ bộ lịch cập nhật dự báo, chính sách retraining, giám sát drift/sai số và fallback khi mô hình hoặc dữ liệu lỗi.
- Ước tính khả năng vận hành cho shop nhỏ (nhân lực, hạ tầng, chi phí), nhưng **không yêu cầu** kết nối POS trực tiếp, triển khai production hay đo hiệu quả thực tế nếu chưa có doanh nghiệp hợp tác.
- Phần mở rộng chỉ bắt đầu sau khi forecasting, XAI và inventory simulation bắt buộc đã đạt yêu cầu.

## 6. Tiêu chuẩn code, notebook và báo cáo

- Notebook trong `notebooks/`, mã tái sử dụng ở `src/`, biểu đồ/bảng cho báo cáo ở `reports/`.
- Mỗi notebook có thứ tự rõ, tiêu đề đánh số, mục tiêu, code, kết quả, nhận xét và kết luận; phong cách giống notebook M5 mẫu mà Thanh đã chọn.
- Tái sử dụng biến đã khai báo; tên biến rõ nghĩa; không lặp import/đọc dữ liệu nặng không cần thiết.
- Chạy **Restart & Run All** trước khi chốt chương; ghi môi trường/thư viện/seed và các lỗi còn tồn tại.
- Tách rõ **số liệu đo được**, **giả định**, **ví dụ minh họa** và **ý kiến suy luận**.
- Có trích dẫn nguồn cho kiến thức/dataset/thuật toán; không bịa citation hay số liệu.

## 7. Kiểm soát thay đổi (Change Control)

Mọi yêu cầu ngoài kế hoạch phải được mô tả ngắn theo mẫu:

| Trường | Nội dung |
|---|---|
| CR-ID | CR-001, CR-002... |
| Đề xuất | Thay đổi gì và vì sao |
| Tác động | Thời gian, dữ liệu, giả thuyết, phạm vi, rủi ro |
| Lựa chọn | Chấp nhận / Hoãn / Từ chối |
| Người duyệt | Thanh |

Không thêm mô hình, dataset, dashboard feature hay đổi mục tiêu chỉ vì "trông hay hơn" khi chưa có CR được duyệt.

## 8. Báo cáo tiến độ bắt buộc

Đầu mỗi phiên làm việc, trợ lý trình bày ngắn:

> **Đang ở:** chương/mục nào.
> **Đã xác nhận:** kết quả nào đã có bằng chứng.
> **Việc duy nhất tiếp theo:** một tác vụ đủ nhỏ để chạy/kiểm tra.
> **Điều kiện qua bước:** output nào cần gửi hoặc tiêu chí nào cần đạt.

Cuối mỗi chương cập nhật:

| Chương | Trạng thái | Bằng chứng | Vấn đề tồn đọng | Duyệt |
|---|---|---|---|---|
| 1. Data Understanding | Đã làm, chờ xác nhận cuối | `data_exploration.ipynb` + output | Kiểm tra Restart & Run All; bổ sung cấu trúc/nhận xét nếu cần | Chờ Thanh |
| 2. Data Quality Assessment | Chưa bắt đầu | — | — | — |

Các chương về sau: EDA, Preprocessing, Feature Engineering, Forecasting, Backtesting, XAI, Inventory Simulation và Business Evaluation.

## 9. Định nghĩa hoàn thành (Definition of Done)

Một bước chỉ được đánh dấu **DONE** khi:

- [ ] Có mục tiêu, đầu vào và đầu ra cụ thể.
- [ ] Code chạy đúng, không có lỗi chưa giải quyết.
- [ ] Có bằng chứng output thực và kiểm tra hợp lý.
- [ ] Có diễn giải không vượt quá bằng chứng.
- [ ] Có ít nhất một kiểm tra rủi ro tương ứng (quality/leakage/assumption).
- [ ] Thanh đã duyệt bước hoặc chương.

## 10. Quy tắc ưu tiên khi có mâu thuẫn

1. Yêu cầu mới nhất được Thanh **xác nhận rõ**.
2. Quy tắc nghiên cứu và tính trung thực dữ liệu ở tài liệu này.
3. Phạm vi/kế hoạch đã duyệt.
4. Đề xuất kỹ thuật của trợ lý.

Nếu có mâu thuẫn hoặc thiếu thông tin ảnh hưởng kết quả, dừng và hỏi. **Không âm thầm suy đoán.**

---

**Phê duyệt:** Thanh đã chấp thuận bổ sung 6 quy tắc chất lượng nghiên cứu và tính ứng dụng để chốt **Work Rules v1.3**. Phiên bản này là chuẩn làm việc hiện tại; thay đổi tiếp theo phải ghi vào Change Log và được Thanh chấp thuận.

### Change Log

| Phiên bản | Ngày | Nội dung | Trạng thái |
|---|---|---|---|
| 1.0 | 23/10/2026 | Tạo quy tắc làm việc và chuẩn kiểm soát nghiên cứu | Draft |
| 1.1 | 23/10/2026 | Thêm quy trình tối ưu hóa mô hình, chống leakage, nhật ký thí nghiệm và điều kiện dừng | Chờ duyệt |
| 1.2 | 23/10/2026 | Bắt buộc giải thích cơ chế, lý do, cách triển khai, giả thuyết, kết quả và câu hỏi phản biện cho từng kỹ thuật tối ưu | Chờ duyệt |
| 1.3 | 23/10/2026 | Thêm traceability, scientific validation, business reality check, reproducibility, decision/failure log và deployment monitoring (mở rộng) | Đã duyệt |
