# Long1 · Bàn giao lượt chạy E1 Dollar Street

**Đầu ra chính** là ít nhất một run GPU đủ ID, truy được nguồn ảnh, class map và checkpoint. Dùng
ZIP Dollar Street v4 ở `MyDrive/vlm-data/dollarstreet/the-dollar-street-dataset.zip`.
Mỗi lượt chạy dùng một checkpoint pretrained cố định để tạo embeddings và dự đoán zero-shot.

## Chạy checkpoint đầu tiên

1. Xác nhận với Hoà class map Draft 2, manifest dự kiến 5.210 ID, prompt pool và vai trò hộ. Chốt
   cùng Tuấn MSP là score chính và coverage mục tiêu 80% trên L4-calib. Ghi các lựa chọn trước khi
   xem kết quả target. Lượt chạy Draft 2 có trạng thái exploratory.
2. Mở [notebook E1](../../../notebooks/e1_colab_kaggle.ipynb) trên Colab GPU. Dùng `GITHUB_TOKEN`
   có quyền đọc repo private và mount Drive. Giữ `REPO_REF` theo commit chứa đúng cấu hình đã chốt.
   Trong Cell 3 đặt `MODELS = ['siglip2_b16']` để dễ bàn giao một run hoàn chỉnh sớm. Kiểm tra
   `EXPECTED_IDS` theo manifest và thông tin `COMMIT` / `SOURCE_KIND` trong notebook.
3. Chạy hết tập E1, gồm ảnh có `multi_topic` và ảnh nằm ngoài mẫu rà nhãn. Notebook trích ảnh gốc
   từ ZIP vào ổ tạm. Kiểm tra số ID, checkpoint revision và hash nguồn trong `run.json`. Gửi Tuấn
   thư mục run chứa `embeddings.npz`, `run.json`, `predictions.csv`, `metrics.json`. Gửi thêm
   đường dẫn `analysis/` nếu notebook đã phân tích. Tuấn có thể bắt đầu ngay từ run này.
4. Nếu còn thời gian, chạy CLIP ViT-L/14 với `MODELS = ['clip_l14']` trong cùng notebook, cùng
   `REPO_REF`, nguồn ảnh, lớp ứng viên và cách chia lô. Khi thử trong phiên khác, giữ cách chia
   lô để tránh khác thứ tự ID. Xác nhận hai run có cùng thứ tự ID, class IDs và household trước
   khi phân tích chung.

Run và báo cáo nằm dưới `MyDrive/vlm-runs/e1/<commit>/<nguồn>/`. Khi có bảng rà nhãn bổ sung, giữ
đầu vào inference cố định và dùng lại embeddings để phân tích CPU.

## Công cụ chuẩn bị bộ audit đầy đủ khi có thời gian

Mở [notebook chuẩn bị audit](../../../notebooks/e1_prepare_audit_colab.ipynb) trên Colab và chọn
runtime **CPU**. Chạy các cell theo thứ tự. Ở cell upload, chọn gói `e1-audit-code.tar.gz` chứa
mã và snapshot protocol của nhóm.

Nếu cần tạo lại gói từ phiên bản protocol đang dùng, chạy tại thư mục gốc repo:

```bash
mkdir -p outputs
tar --exclude='__pycache__' -czf outputs/e1-audit-code.tar.gz \
  src/vlm_probe protocol/dollarstreet experiments/e1_core/workflows/e1_audit.py
```

Bộ mặc định được tạo ở `MyDrive/vlm-runs/e1/audit/draft2/`. Đặt lại `AUDIT_NAME` trong notebook
khi chuẩn bị bộ mới theo class map cập nhật.

Script kiểm tra SHA-256 của CSV trong ZIP và dùng class map cùng vai trò hộ từ repo. Nó tạo ảnh
xem trước để audit, tối đa 1.024 px cạnh dài. Inference sẽ đọc byte ảnh gốc.

| File đầu ra | Cách bàn giao |
|---|---|
| `reviewer_pack/queue.csv`, `review.csv`, `images/` | Gửi cùng một bộ cho Trang và Hoà. Mỗi người tạo bản chấm riêng từ `review.csv`. |
| `scope.csv` | ID trong lượt audit, có nhóm và household. Giữ riêng tới khi hai reviewer xong lượt độc lập. |
| `cohort.csv` | ID, household, lớp và cờ `multi_topic` cho toàn bộ tập E1. Hoà dùng để đối chiếu số ảnh/hộ và thành phần lớp. |
| `source.json` | Hash metadata, class map, bảng vai trò hộ và số ảnh theo nhóm. Gửi cùng tên phiên bản bộ audit. |

Với draft hiện tại, kiểm tra `source.json` có 415 ảnh L1 và 686 ảnh L4-test, và `cohort.csv` có
5.210 ID. Nếu class map thay đổi, thống kê lại và ghi chênh lệch có lý do. Khi nhóm chọn phạm vi
audit nhỏ hơn, giữ danh sách ID đã chốt và dùng cùng danh sách cho hai reviewer.
