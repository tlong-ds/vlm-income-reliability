# Long1 · Bàn giao lượt chạy E1 Dollar Street

## Lượt SigLIP 2 đã hoàn tất

Kaggle phiên bản 4 đã tạo embeddings cho **5.171 ảnh**, sau khi loại 39 ID trùng nội dung trên
5.210 ID từ class map Draft 2. Phân tích CPU và biểu đồ đã hoàn tất từ cùng embeddings.
[Mở lượt chạy Kaggle](https://www.kaggle.com/code/ltl1603/dollar-street-e1?scriptVersionId=374948729).

Thông tin bàn giao cho Hoà, Tuấn và Trang nằm tại
[`vlm-data/results/e1/c9bdfa100011/kaggle-v4/`](https://drive.google.com/drive/folders/1bP0LZ1UxIbSNLWAI_12aV7YZhlEIbbq4).
Các tệp cần gửi gồm `cohort_flow.json`, `duplicate_content.csv`, thư mục
[run SigLIP 2](https://drive.google.com/drive/folders/1Yv_5HuOyDRBIuNc36GNKXgfTd45RMzbj) và
[analysis/](https://drive.google.com/drive/folders/1tPUfzkgFtXPFaSjRFTUcdpYzoyQSabO5).
Dùng `run.json` để đối chiếu checkpoint, revision, SHA-256 và thứ tự ID.

## Nếu chạy thêm CLIP ViT-L/14

1. Giữ cùng snapshot protocol `c9bdfa100011`, nguồn Dollar Street v4, tập lớp và prompt pool.
   Dùng `run.json` của SigLIP 2 làm danh sách 5.171 ID theo thứ tự. Giữ quyết định trong
   `duplicate_content.csv` để hai lượt có cùng cohort.
2. Chạy `clip_l14` trên GPU và đối chiếu thứ tự ID, class IDs và household trước khi đưa vào
   `analyze` chung. Khi chạy Matplotlib trong notebook, dùng `MPLBACKEND=Agg` cho tiến trình phân tích.
3. Bàn giao `embeddings.npz`, `run.json`, `predictions.csv` và `metrics.json` trong
   `runs/clip_l14__dollarstreet__en3/`. Lưu phân tích hai checkpoint vào thư mục riêng có tên rõ
   ràng để nhóm vẫn truy được bảng chỉ dùng SigLIP 2.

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
Khi rà nhãn để phân tích lượt SigLIP 2 hiện tại, chọn mẫu từ các ID giữ lại trong `run.json` và
dùng cùng danh sách cho hai reviewer.
