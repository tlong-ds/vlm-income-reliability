# Đề xuất v3 · Bản tóm tắt

**When Does Confidence Fail? Socioeconomic Shifts in Zero-Shot VLMs**

Đồ án Computer Vision · Topic 14 · Long, Trang, Hoà, Tuấn

## Câu hỏi nghiên cứu

Một hệ thống nhận dạng ảnh có thể giữ lại các dự đoán đủ confidence và bỏ qua phần còn lại.
Khi điều kiện sống và hình thái vật thể thay đổi giữa các nhóm hộ, ngưỡng chọn ở một nhóm có
thể giữ lại một tỷ lệ dự đoán khác hoặc tạo ra nhiều lỗi hơn ở nhóm kia. Nghiên cứu tách ba
câu hỏi để diễn giải hiện tượng này.

1. **Xếp hạng lỗi.** Confidence phân biệt dự đoán đúng và sai đến đâu ở L1 so với L4-test?
   Ước lượng chênh lệch AUROC_f, báo accuracy và khoảng tin cậy theo hộ.
2. **Chuyển ngưỡng.** Khi áp dụng ngưỡng chọn trên L4-calib cho cả L4-test và L1, risk và coverage
   thay đổi bao nhiêu? So thêm risk tại các mức coverage tương đương.
3. **Độ nhạy.** Ước lượng thay đổi thế nào sau lọc ảnh có nhiều lớp ứng viên, rà nhãn,
  và kiểm soát thành phần lớp? Dùng thu nhập liên tục để bổ sung cho so sánh theo nhóm.

## Thiết kế E1

- **Dữ liệu.** Dollar Street, Draft 2 chọn 5.210 ID theo metadata và giữ 5.171 ảnh sau xử lý trùng, từ 396 hộ. L1 có 38 hộ.
  Các hộ L4 được chia thành L4-dev để fit tham số confidence khi cần, L4-calib để chọn ngưỡng
  và L4-test để đánh giá. L2–L3 phục vụ mô tả xu hướng.
- **Mô hình.** CLIP ViT-L/14 và SigLIP 2 B/16 dùng trọng số pretrained cố định, cùng ảnh, cùng
  lớp ứng viên và cùng prompt pool. Phép đo chính dùng điểm softmax lớn nhất (MSP). Ngưỡng
  nguồn được chọn với coverage mục tiêu 80% trên L4-calib.
- **Suy luận.** Báo chênh lệch L1 − L4-test cùng CI 95% bootstrap theo hộ và số dự đoán đúng/sai.
  Kiểm tra kết quả trên các lớp chung và tổng hợp AUROC_f trong lớp khi có đủ cả hai loại dự đoán.

## Kết quả và phạm vi kết luận

Bài nộp gồm bảng accuracy, AUROC_f, risk và coverage, hình risk–coverage, bảng thành phần dữ
liệu và mô tả phạm vi rà nhãn thực tế. Gate A đã bao gồm cả 38 hộ L1. E1 trên Draft 2 được trình bày
ở mức thăm dò. Số hộ L1, khác biệt địa lý và độ bất định của nhãn giới hạn mức
diễn giải. Nếu khoảng tin cậy còn phù hợp với cả mức giảm đáng kể và mức gần 0, kết luận là
chưa đủ bằng chứng để xác định mức suy giảm.

E1 đã chạy đủ hai checkpoint. CI của chênh lệch AUROC_f gộp nằm dưới 0 ở cả hai. Khi kết hợp rà nhãn và chuẩn
hoá theo lớp, cả hai chỉ còn sáu lớp có đủ dữ liệu. CI của CLIP chứa 0 và CI của SigLIP 2 nằm dưới 0.
Phân tích thu nhập liên tục đã dùng MSP trên 299 hộ đánh giá và cosine margin trên toàn bộ 396 hộ của cohort.

Pilot concept frequency cho hướng sau môn đã chạy trên ImageNet-1k và Let It Wag!. Cả hai đủ dữ liệu để tính
AUROC_f trong lớp. Trong thiết lập đã thử, chưa thấy giá trị dự báo tăng thêm của count ngoài accuracy theo lớp.

[Đề xuất v3 đầy đủ và tài liệu tham khảo](v3.md) ·
[Thiết kế và cách chạy E1](../../experiments/e1_core/README.md) ·
[Kế hoạch pilot concept frequency](concept_frequency_feasibility.md)
