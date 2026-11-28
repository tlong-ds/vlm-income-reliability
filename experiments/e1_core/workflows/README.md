# Workflow E1 cho nhóm

## Kết quả đã có

SigLIP 2 B/16 đã chạy trên Kaggle với Dollar Street v4. Có **5.210 ID đầu vào** và **5.171 ảnh
được phân tích** sau khi xử lý trùng nội dung. Đã loại 39 ID, trong đó 27 thuộc nhóm trùng có
xung đột hộ hoặc nhãn. Lượt này là kết quả thăm dò theo Draft 2.

Thư mục dùng chung là `vlm-data/results/e1/c9bdfa100011/kaggle-v4/`. Có thể mở trực tiếp các
tệp. CLIP ViT-L/14 là checkpoint tiếp theo nếu nhóm còn thời gian.
[Mở thư mục kết quả](https://drive.google.com/drive/folders/1bP0LZ1UxIbSNLWAI_12aV7YZhlEIbbq4).

| Mở ở đâu | Nội dung |
|---|---|
| [Thư mục lượt chạy](https://drive.google.com/drive/folders/1bP0LZ1UxIbSNLWAI_12aV7YZhlEIbbq4) | `cohort_flow.json` đếm ảnh trước và sau xử lý trùng. `duplicate_content.csv` ghi ID bị loại và lý do. |
| [analysis/](https://drive.google.com/drive/folders/1tPUfzkgFtXPFaSjRFTUcdpYzoyQSabO5) | `gaps.csv`, `groups.csv`, `exclusions.csv`, `summary.csv`, `fit.json`, báo cáo và hình. |
| [Run SigLIP 2](https://drive.google.com/drive/folders/1Yv_5HuOyDRBIuNc36GNKXgfTd45RMzbj) | `run.json`, `embeddings.npz`, `predictions.csv`, `metrics.json`. |
| [Biểu đồ chính](https://drive.google.com/file/d/1G4kh0tQwLisbflFM-PeUuVmdeSM1EMu1/view) | `siglip2_l1_l4_risk_coverage.png` so sánh L1 với L4-test ở biến thể `all` và đánh dấu cùng ngưỡng nguồn. |

## Việc làm ngay

| Người | Việc tiếp theo | Đầu ra cần bàn giao |
|---|---|---|
| [Long1](long1.md) | Chốt thông tin lượt SigLIP 2 và xác nhận ID, nguồn dữ liệu, checkpoint | Link run, link bảng chung và thông tin truy vết. Nếu chạy CLIP, dùng đúng 5.171 ID của SigLIP 2. |
| [Hoà](hoa.md) | Đối chiếu 39 ID bị loại và kiểm tra kết quả trên các lớp chung | Bảng trước/sau xử lý trùng và bảng độ nhạy theo lớp. |
| [Tuấn](tuan.md) | Đọc bảng accuracy và AUROC_f từ `analysis/`, đối chiếu số hộ và CI | Bảng chênh lệch L1 − L4-test, kèm khoảng tin cậy và kết luận về error ranking. |
| [Trang](trang.md) | Lấy risk và coverage tại ngưỡng L4-calib, dùng biểu đồ chính | Bảng chuyển ngưỡng, hình và đoạn diễn giải. |

Ba phần phân tích có thể làm song song từ kết quả SigLIP 2. Mỗi người viết phương pháp và kết quả
cho phần mình phụ trách. Nếu chỉ có một checkpoint, diễn giải trong phạm vi SigLIP 2.

## Khi đưa kết quả vào báo cáo

- Dùng `variant=all` cho bảng chính trên cohort 5.171 ảnh sau xử lý trùng. Với lượt hiện tại,
  `audited` là biến thể lọc theo metadata. Ghi riêng kết quả rà nhãn thực tế nếu nhóm có thực hiện.
- Báo chênh lệch L1 − L4-test cùng CI bootstrap theo hộ. Ghi phạm vi quan sát của kết quả và giữ
  riêng diễn giải về error ranking với thay đổi risk và coverage khi chuyển ngưỡng.
- Dùng thư mục trên Drive khi bàn giao. Bảng và hình được chọn cho bài nộp có thể đặt trong
  [reports/](../../../reports/README.md). Dữ liệu nguồn nằm ở
  [vlm-data/dollarstreet](https://drive.google.com/drive/folders/1f3uUGoA9lsp5UfHXjMXT1qn71OC8ea3q).
- Nếu rà nhãn bổ sung, Hoà và Trang chọn cùng một mẫu từ các ID đã giữ trước khi xem dự đoán.
  Ảnh xem trước và bản chấm có thể lưu trong `MyDrive/vlm-runs/e1/audit/`.

[Hướng dẫn kỹ thuật E1](../README.md) ·
[Long2 · Pilot concept frequency](../../../docs/proposal/long2.md)
