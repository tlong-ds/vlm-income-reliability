# Long1 · Bàn giao lượt chạy E1 Dollar Street

## Hai lượt chạy E1 đã hoàn tất

CLIP ViT-L/14 và SigLIP 2 B/16 đã tạo embeddings trên GPU cho cùng **5.171 ảnh**, sau khi
loại 39 ID trong bước xử lý trùng nội dung. Kaggle version 3 đã hoàn tất phân tích chung trên CPU
từ embeddings đã lưu. [Kaggle Output](https://www.kaggle.com/code/ltl1603/dollar-street-e1-clip/output).

Thông tin bàn giao cho Hoà, Tuấn và Trang nằm tại
[`vlm-data/results/e1/c9bdfa100011/kaggle-v4/`](https://drive.google.com/drive/folders/1bP0LZ1UxIbSNLWAI_12aV7YZhlEIbbq4).

- Mở `cohort_flow.json` và `duplicate_content.csv` ở cấp gốc để đối chiếu số ảnh và lý do loại.
- Lấy `embeddings.npz`, `run.json`, `predictions.csv` và `metrics.json` từ thư mục của từng
  checkpoint. [CLIP ViT-L/14](https://drive.google.com/drive/folders/1va3-ZJYRYQftKiR3rsaLAS8uZSjQX0DN) ·
  [SigLIP 2 B/16](https://drive.google.com/drive/folders/1Yv_5HuOyDRBIuNc36GNKXgfTd45RMzbj).
- Dùng bảng và hình trong thư mục phân tích chung khi bàn giao. [So sánh hai model](https://drive.google.com/drive/folders/1MQQqB_MkanjtuJjnBevN6MbF-0hmBzMw).

Hai `run.json` ghi model ID và revision riêng. Bản Kaggle đã xác minh hai lượt khớp thứ tự
ID, SHA-256 của ảnh, hộ, nhãn, tập lớp và prompts theo snapshot `c9bdfa100011`.
Dùng các file này để truy vết khi nhóm trích kết quả hoặc tái lập phân tích.

[Notebook E1](../../../notebooks/e1_colab_kaggle.ipynb) · [Workflow cả nhóm](README.md)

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

Script kiểm tra SHA-256 của CSV nguồn và dùng class map cùng vai trò hộ từ repo. Nó tạo ảnh
xem trước để audit, tối đa 1.024 px cạnh dài. Inference sẽ đọc byte ảnh gốc.

| File đầu ra | Cách bàn giao |
|---|---|
| `reviewer_pack/queue.csv`, `review.csv`, `images/` | Gửi cùng một bộ cho Trang và Hoà. Mỗi người tạo bản chấm riêng từ `review.csv`. |
| `scope.csv` | ID trong lượt audit, có nhóm và household. Giữ riêng tới khi hai reviewer xong lượt độc lập. |
| `cohort.csv` | ID, household, lớp và cờ `multi_topic` cho toàn bộ tập E1. Hoà dùng để đối chiếu số ảnh/hộ và thành phần lớp. |
| `source.json` | Hash metadata, class map, bảng vai trò hộ và số ảnh theo nhóm. Gửi cùng tên phiên bản bộ audit. |

Bộ audit đầy đủ theo metadata Draft 2 có 415 ảnh L1, 686 ảnh L4-test và `cohort.csv` có 5.210 ID.
Khi rà nhãn cho lượt E1 hiện tại, chọn mẫu từ các ID giữ lại trong một trong hai `run.json` và
dùng cùng danh sách cho hai reviewer.
