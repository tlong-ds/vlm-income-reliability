# Workflow E1 cho nhóm

Mục tiêu là hoàn tất E1 trên Dollar Street cho môn CV. Hai checkpoint dự kiến là SigLIP 2 B/16
và CLIP ViT-L/14. Cả hai chạy zero-shot với trọng số pretrained giữ nguyên. Chạy SigLIP trước
để có kết quả sớm và dùng cùng cohort, cấu hình đánh giá cho CLIP nếu kịp.

## Phân công theo đầu ra

| Người | Việc bắt đầu ngay | Đầu ra người đó chịu trách nhiệm |
|---|---|---|
| [Long1](long1.md) | Chốt đầu vào với nhóm và chạy ngay một checkpoint trên toàn bộ E1 | Run GPU tái lập được, cùng embeddings, `run.json` và nhật ký đủ ID. Bổ sung checkpoint thứ hai nếu còn thời gian. |
| [Hoà](hoa.md) | Kiểm tra cohort, household split, class map và cờ `multi_topic` bằng metadata | **Độ nhạy theo lớp và dữ liệu.** Bảng thành phần dữ liệu và AUROC_f trước/sau lọc, trên lớp chung và sau chuẩn hoá theo lớp. |
| [Tuấn](tuan.md) | Kiểm thử `analyze` trên CPU và chuẩn bị bảng accuracy/AUROC_f | **Error ranking và độ bất định.** Chạy phân tích chung, bàn giao cả thư mục kết quả và sở hữu bảng accuracy, AUROC_f, số đúng/sai và CI theo hộ. |
| [Trang](trang.md) | Chuẩn bị code hoặc notebook đọc bảng kết quả và dựng hình | **Threshold transfer.** Truy ngưỡng MSP đã chọn trên L4-calib, đo risk và coverage khi áp dụng sang L1, so sánh tại coverage tương đương và bàn giao bảng, hình, diễn giải. |

[Long2](../../../docs/proposal/long2.md) là pilot concept frequency do Long tự phụ trách. Long
ưu tiên bàn giao run E1 đầu tiên theo Long1, sau đó có thể bắt đầu pilot trong khi nhóm phân tích E1.

## Các mốc bàn giao

1. **Chốt cấu hình lượt chạy.** Giữ class map Draft 2 và 5.210 ID, vai trò hộ, prompt pool, MSP và
   mức coverage mục tiêu 80% trên L4-calib. Xác nhận từ metadata chính thức và ghi revision. So
   sánh chính là L1 với L4-test. ZIP Dollar Street v4 đã có ở [Drive dữ liệu nguồn](https://drive.google.com/drive/folders/10zlDjvcBhFfBERNdStCqwuYlS70zmCRp).
2. **Có kết quả đầu tiên.** Long1 chạy đủ 5.210 ảnh với SigLIP 2 B/16 rồi gửi run cho Tuấn. Tuấn
   chia sẻ thư mục `analyze` cho cả nhóm, dùng lại kết quả từ notebook nếu đã chạy đúng revision.
   Hoà, Tuấn và Trang dựng ba đầu ra trên CPU từ cùng kết quả. Đầu ra nộp tối thiểu là một
   checkpoint hoàn chỉnh, một bảng chính, một hình risk–coverage và phần giới hạn. CLIP ViT-L/14
   dùng cùng đầu vào nếu kịp. Với một checkpoint, giới hạn kết luận trong checkpoint đó.
3. **Rà nhãn bổ sung theo thời gian còn lại.** Bảng chính dùng `all`, tức nhãn từ class map hiện
   tại. Nếu nhóm còn thời gian, Trang và Hoà có thể chọn trước một mẫu nhỏ theo nhóm/lớp, rà độc
   lập và báo số ảnh đã xem. Ví dụ, dùng 20 ảnh mỗi nhóm L1 và L4-test để mô tả các dạng lỗi.
   Giới hạn kết luận rà nhãn trong mẫu đã xem. Rà toàn bộ 1.101 ảnh là phần mở rộng sau lượt nộp.
4. **Chốt bài nộp.** Mỗi người viết đoạn phương pháp và kết quả cho phần mình phụ trách. Ghép
   các bảng và hình trong một lượt review chung. Dùng nhãn `exploratory` khi chạy Draft 2. Nếu
   `label_audit.csv` chỉ có header, cột `audited` trong output phản ánh lọc `multi_topic` theo metadata. Gọi
   đúng là **lọc theo metadata** trong báo cáo. Để lại continuous income, phân tích trong cùng
   nước và concept frequency sau khi có bảng chính. Chi tiết phân tích ở [README E1](../README.md).

## File để ở đâu

| Nơi lưu | File và vai trò |
|---|---|
| `MyDrive/vlm-data/` | Các bộ dữ liệu nguồn, gồm ZIP Dollar Street v4. |
| `MyDrive/vlm-runs/e1/audit/<tên-bộ-audit>/` | Ảnh xem trước, CSV bàn giao, hai bản chấm và phiên bản audit đang xử lý. |
| `MyDrive/vlm-runs/e1/<commit>/<nguồn>/` | Run đã hoàn tất, embeddings và kết quả `analyze`. |
| [`protocol/`](../../../protocol/README.md) | Quy tắc đánh giá, class map, vai trò hộ và quyết định loại ảnh đã được nhóm duyệt. |
| [`reports/`](../../../reports/README.md) | Bảng, hình, báo cáo nhỏ và đường dẫn tới run gốc. |

Ghi đường dẫn hoặc tên phiên bản vào mỗi lần bàn giao. Chia sẻ ảnh audit trong phạm vi workspace
của nhóm và chỉ commit CSV quyết định cùng bảng/hình phù hợp với điều khoản dữ liệu.
