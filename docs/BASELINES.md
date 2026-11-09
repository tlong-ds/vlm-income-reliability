# Baseline và cách so sánh

Baseline là phương pháp tham chiếu. Phân biệt encoder nhận diện ảnh với selector quyết định giữ hay từ chối dự đoán. Các selector dưới đây là kế hoạch; runner hiện tại xuất score, prediction, margin, embedding ảnh/text và `logit_scale`/`logit_bias` để selector tự tính lại logits (xem [MODEL.md](MODEL.md)); selector thì chưa có.

| Baseline | Quy tắc | Vai trò |
|---|---|---|
| Luôn dự đoán | Chọn lớp có score cao nhất cho mọi ảnh. | Accuracy và lỗi nền tại coverage = 100%. Đã có trong runner. |
| Điểm cao nhất | Giữ dự đoán nếu max score đạt ngưỡng. | Selector đơn giản, cần kiểm tra khả năng phát hiện sai. |
| Margin | Giữ nếu khoảng cách giữa hai score đứng đầu đạt ngưỡng. | Kiểm tra sự phân biệt giữa hai lớp dễ nhầm. |
| Prompt agreement | Giữ nếu mức đồng thuận giữa các template đạt ngưỡng. | Đo tính ổn định theo prompt; không đồng nghĩa dự đoán đúng. |

Ví dụ minh hoạ: score bánh bèo = 0,32, bánh đúc = 0,31, bánh cuốn = 0,18. Luôn dự đoán chọn bánh bèo; max-score threshold 0,30 giữ kết quả; margin threshold 0,05 từ chối vì margin chỉ là 0,01. Các số này không phải kết quả thực nghiệm hoặc ngưỡng khuyến nghị.

## Chọn ngưỡng và đánh giá

- Chọn threshold/temperature trên dev; cố định trước test. Không dùng test để tối ưu prompt, selector hoặc ngưỡng.
- Coverage = số mẫu giữ lại / tổng số mẫu.
- Selective risk = số dự đoán sai được giữ / số mẫu giữ; không xác định nếu giữ 0 mẫu.
- So sánh risk ở coverage tương đương; đồng thời báo risk và coverage thực tế khi chuyển một ngưỡng cố định sang miền đích.
- Risk–coverage/AURC đo chất lượng xếp hạng trên test, không phải công cụ chọn ngưỡng triển khai bằng nhãn test. Khi triển khai, chốt cách xử lý ties và cách tích phân AURC.
- Báo accuracy toàn tập cùng AURC vì lỗi nền ảnh hưởng so sánh.

`cosine_margin` trong `predictions.csv` dùng cosine embedding chuẩn hoá cho cả CLIP và SigLIP2; logits `logit_scale · cosine (+ bias)` dựng lại bằng `load_run(...).logits()`. Cả hai không phải xác suất đã hiệu chuẩn hoặc mặc nhiên là confidence gốc trong paper. Phải đọc định nghĩa score trong paper trước khi tái lập.

Một tỷ lệ đồng thuận tự thiết kế không được gọi là PID. Muốn tái lập PID cần đúng công thức, pool prompt và protocol của [You Are What You Prompt](https://arxiv.org/abs/2608.18116). Selector thêm vào CLIP không chứng minh mô hình có khả năng nội tại “biết mình không biết”.
