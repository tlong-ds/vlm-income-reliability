# Workflow E1 cho nhóm

## Kết quả đã có

CLIP ViT-L/14 và SigLIP 2 B/16 đã chạy trên cùng **5.171 ảnh Dollar Street v4**. Từ 5.210 ID
đầu vào, bước xử lý trùng nội dung loại 39 ID, trong đó 27 thuộc nhóm trùng có xung đột hộ hoặc
nhãn. Đây là kết quả thăm dò theo Draft 2.

Thư mục dùng chung là `vlm-data/results/e1/c9bdfa100011/kaggle-v4/`. Các file trên Drive
mở trực tiếp. Bản Kaggle version 3 đã hoàn tất và có đủ kết quả của hai model.
[Kaggle Output](https://www.kaggle.com/code/ltl1603/dollar-street-e1-clip/output).

| Mở ở đâu | Nội dung |
|---|---|
| [Thư mục lượt chạy](https://drive.google.com/drive/folders/1bP0LZ1UxIbSNLWAI_12aV7YZhlEIbbq4) | `cohort_flow.json` đếm ảnh trước và sau xử lý trùng. `duplicate_content.csv` ghi ID bị loại và lý do. |
| [CLIP ViT-L/14](https://drive.google.com/drive/folders/1va3-ZJYRYQftKiR3rsaLAS8uZSjQX0DN) | `runs/clip_l14__dollarstreet__en3/` chứa `run.json`, `embeddings.npz`, `predictions.csv` và `metrics.json` của CLIP. |
| [SigLIP 2 B/16](https://drive.google.com/drive/folders/1Yv_5HuOyDRBIuNc36GNKXgfTd45RMzbj) | `runs/siglip2_b16__dollarstreet__en3/` chứa bốn file tương ứng của SigLIP 2. |
| [So sánh hai model](https://drive.google.com/drive/folders/1MQQqB_MkanjtuJjnBevN6MbF-0hmBzMw) | `analysis/paired-clip-siglip2/` chứa `gaps.csv`, `groups.csv`, `exclusions.csv`, `summary.csv`, `fit.json`, `report.md` và `risk_coverage.png`. Dùng cột `run` để chọn model trong bảng. |

## Việc làm ngay

| Người | Việc tiếp theo | Đầu ra cần bàn giao |
|---|---|---|
| [Long1](long1.md) | Bàn giao hai lượt chạy đã khớp ID, nguồn dữ liệu, tập lớp và prompts | Link từng model, link phân tích chung và thông tin truy vết. |
| [Hoà](hoa.md) | Đối chiếu 39 ID bị loại và kiểm tra kết quả trên các lớp chung | Bảng trước/sau xử lý trùng và bảng độ nhạy theo lớp. |
| [Tuấn](tuan.md) | Đọc bảng accuracy và AUROC_f từ `analysis/`, đối chiếu số hộ và CI | Bảng chênh lệch L1 − L4-test, kèm khoảng tin cậy và kết luận về error ranking. |
| [Trang](trang.md) | Lấy risk và coverage tại ngưỡng L4-calib của từng model | Bảng chuyển ngưỡng, hình và đoạn diễn giải. |

Hoà, Tuấn và Trang có thể làm song song từ bảng so sánh đã lưu. Mỗi người viết phương pháp và
kết quả cho phần mình phụ trách.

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
