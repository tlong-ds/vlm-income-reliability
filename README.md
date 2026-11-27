# VLM Cultural Reliability

**Độ tin cậy của confidence khi chuyển giữa các nhóm thu nhập trên Dollar Street**

Nghiên cứu đánh giá hai mô hình thị giác–ngôn ngữ zero-shot, CLIP ViT-L/14 và SigLIP 2 B/16.
Câu hỏi chính là khi chuyển từ ảnh hộ thu nhập cao sang ảnh hộ thu nhập thấp, ngưỡng confidence
đã chọn còn hoạt động thế nào và confidence còn phân biệt được dự đoán đúng với dự đoán sai đến đâu.

## Thiết kế nghiên cứu

E1 dùng cùng ảnh và cùng tập lớp ứng viên cho hai checkpoint pretrained. Cohort Draft 2 gồm
**5.210 ảnh từ 396 hộ** theo metadata, trước khi kiểm tra tệp ảnh và rà nhãn. Nhóm thu nhập cao
được chia theo hộ để chọn tham số, chọn ngưỡng và đánh giá. So sánh chính là **L1 với L4-test**.

- **Accuracy** đo tỷ lệ dự đoán đúng trên mọi ảnh.
- **AUROC_f** đo khả năng confidence xếp dự đoán đúng cao hơn dự đoán sai.
- **Risk và coverage** đo tỷ lệ sai trong số dự đoán giữ lại và tỷ lệ dự đoán được giữ. Hai chỉ số
  này cho biết tác động khi áp dụng cùng một ngưỡng sang nhóm khác.

Báo cáo E1 dùng bootstrap theo hộ để ước lượng độ bất định, đồng thời kiểm tra độ nhạy với
thành phần lớp và các trường hợp nhãn có nhiều lớp ứng viên.

## Trạng thái bằng chứng

Repo lưu các lượt chạy thăm dò Gate A, trong đó các ngưỡng được chọn trên GeoDE châu Âu.
E1 dùng ngưỡng từ Dollar Street, có pipeline và notebook tái lập, hiện ở giai đoạn Draft 2.
Thư mục kết quả dành cho bảng và hình truy được về lượt chạy và phiên bản protocol.

## Bắt đầu

- [Đề xuất v3 tóm tắt](docs/proposal/v3_brief.md) trình bày câu hỏi, thiết kế và phạm vi kết luận.
- [Thí nghiệm E1](experiments/e1_core/README.md) mô tả cohort, cách chạy và cách đọc kết quả.
- [Kết quả và quy ước báo cáo](reports/README.md) hướng dẫn truy vết dữ liệu, cấu hình và đầu ra.
- [Tài liệu dự án](docs/README.md) dẫn tới protocol, nghiên cứu liên quan và tài liệu kỹ thuật.
