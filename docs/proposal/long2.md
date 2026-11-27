# Long2 · Pilot concept frequency

Long phụ trách từ kiểm tra dữ liệu tới kết luận khả thi. Ưu tiên hoàn tất bàn giao run E1 đầu tiên
theo [Long1](../../experiments/e1_core/workflows/long1.md) trước khi dành GPU cho pilot. Câu hỏi là
concept frequency có giúp dự báo khả năng confidence phân biệt đúng–sai sau khi đã biết accuracy
theo lớp hay không. Xem [thiết kế và kiểm kê nguồn](concept_frequency_feasibility.md).

## 1. Chốt đầu vào

- Kiểm tra đọc được ảnh và nhãn trong `MyDrive/vlm-data/imagenet-val/` và bảng count trong
  `MyDrive/vlm-data/concept-frequency/`. Lưu mapping WNID ↔ tên concept ↔ count cùng revision và
  estimator. Báo riêng số lớp ghép được, thiếu, xung đột và count bằng 0.
- Bắt đầu với ImageNet validation và OpenCLIP ViT-B/32 `laion400m_e32`, khớp corpus LAION-400M
  của bảng count. Chốt checkpoint, preprocessing, prompts, score và cách lấy mẫu trước khi xem
  kết quả. Nếu chạy một mẫu ảnh, giữ đủ 1.000 lớp ứng viên khi dự đoán.

## 2. Chạy inference và kiểm tra support

- Chạy thử một lô nhỏ để đối chiếu ID, nhãn và chiều của confidence. Khi lô thử đạt, chạy cohort
  pilot đã chốt và lưu từng ảnh theo schema `dataset, image_id, true_class, predicted_class,
  correct, confidence`. Lưu cấu hình và phiên bản cạnh bảng dự đoán.
- Lập bảng số đúng/sai theo lớp và nhóm count, AUROC_f theo nhóm và số lớp có đủ hai loại kết
  quả để ước lượng AUROC_f trong lớp. Ghi số lớp còn đủ support sau khi tách ảnh để ước lượng
  accuracy và AUROC_f như hai phép đo riêng.

## 3. Kết luận khả thi

- Nếu support đủ, so sánh trên cùng các lớp giữ ngoài lúc fit giữa baseline dùng accuracy và
  mô hình thêm `log1p(count)`. Báo chênh lệch sai số dự báo ngoài mẫu, khoảng tin cậy theo
  concept và giới hạn do độ khó của lớp hoặc sai số ước lượng count.
- Bàn giao mapping, bảng dự đoán, bảng support và một bản tóm tắt nêu rõ có đủ căn cứ để mở rộng
  hay cần điều chỉnh thiết kế. Nếu dùng Let It Wag! làm lượt kiểm tra tiếp theo, xác thực mapping
  và kiểm tra độ nhạy theo estimator trước khi diễn giải hai benchmark.

Có thể giao coding agents chuẩn bị mapping, code inference và code phân tích song song dựa trên
cùng schema. Long chốt phiên bản đầu vào, đối chiếu các ID qua từng bước và tổng hợp kết quả.
