# Workflow E1 cho nhóm

## Kết quả đã có

CLIP ViT-L/14 và SigLIP 2 B/16 đã chạy trên cùng **5.171 ảnh Dollar Street v4**. Từ 5.210 ID
đầu vào, bước xử lý trùng nội dung loại 39 ID, trong đó 27 thuộc nhóm trùng có xung đột hộ hoặc
nhãn. Đây là kết quả thăm dò theo Draft 2.

Bản trong repo nằm ở `outputs/kaggle-e1-clip-saved/e1/c9bdfa100011/kaggle-v4/`. Hai `embeddings.npz` lấy từ GitHub
release `e1-embeddings-v1` bằng `bash paper/e1-ieee/scripts/fetch_embeddings.sh`; nguồn gốc ghi trong `EMBEDDINGS.md`
cùng thư mục. Chạy lại mọi số của bài bằng `bash paper/e1-ieee/scripts/reproduce.sh`
([hướng dẫn](../../../paper/e1-ieee/README.md#tái-lập)). Bản trên Drive `vlm-data/results/e1/c9bdfa100011/kaggle-v4/`
vẫn mở trực tiếp được. Bản Kaggle version 3 đã hoàn tất và có đủ kết quả của hai model.
[Kaggle Output](https://www.kaggle.com/code/ltl1603/dollar-street-e1-clip/output).

| Mở ở đâu | Nội dung |
|---|---|
| [Thư mục lượt chạy](https://drive.google.com/drive/folders/1bP0LZ1UxIbSNLWAI_12aV7YZhlEIbbq4) | `cohort_flow.json` đếm ảnh trước và sau xử lý trùng. `duplicate_content.csv` ghi ID bị loại và lý do. |
| [CLIP ViT-L/14](https://drive.google.com/drive/folders/1va3-ZJYRYQftKiR3rsaLAS8uZSjQX0DN) | `runs/clip_l14__dollarstreet__en3/` chứa `run.json`, `embeddings.npz`, `predictions.csv` và `metrics.json` của CLIP. |
| [SigLIP 2 B/16](https://drive.google.com/drive/folders/1Yv_5HuOyDRBIuNc36GNKXgfTd45RMzbj) | `runs/siglip2_b16__dollarstreet__en3/` chứa bốn file tương ứng của SigLIP 2. |
| [So sánh hai model](https://drive.google.com/drive/folders/1MQQqB_MkanjtuJjnBevN6MbF-0hmBzMw) | `analysis/paired-clip-siglip2/` chứa `gaps.csv`, `groups.csv`, `exclusions.csv`, `summary.csv`, `fit.json`, `report.md` và `risk_coverage.png`. Dùng cột `run` để chọn model trong bảng. |

## Trạng thái (02/12/2026)

Các phần việc dưới đây đã xong. Bài nộp là `paper/e1-ieee/main.pdf`; số liệu tổng hợp nằm trong
[báo cáo tổng hợp E1](../../../reports/2026-12-01__exploratory__e1-synthesis/report.md).

| Người | Việc | Kết quả |
|---|---|---|
| [Long1](long1.md) | Bàn giao hai lượt chạy đã khớp ID, nguồn dữ liệu, tập lớp và prompts | Thư mục Drive ở bảng trên |
| [Hoà](hoa.md) | Đối chiếu 39 ID bị loại, độ nhạy theo lớp (RQ3) | [Báo cáo RQ3](../../../reports/2026-11-30__exploratory__e1-rq3/report.md) |
| [Tuấn](tuan.md) | Chênh lệch accuracy và AUROC_f L1 − L4-test, tái lập trên CPU (RQ1) | [Báo cáo RQ1](../../../reports/2026-11-29__exploratory__e1-rq1/report.md) |
| [Trang](trang.md) | Risk và coverage tại ngưỡng L4-calib (RQ2) | [Báo cáo RQ2](../../../reports/2026-12-01__exploratory__e1-rq4/analysis/report.md) |
| Long | Rà nhãn, thu nhập liên tục, tổng hợp và bài IEEE | [Rà nhãn](../../../reports/2026-12-01__exploratory__e1-label-audit/report.md) · [Thu nhập liên tục](../../../reports/2026-12-01__exploratory__e1-income-continuous/report.md) |

## Khi đưa kết quả vào báo cáo

- Dùng `variant=all` cho bảng chính trên cohort 5.171 ảnh sau xử lý trùng. Với lượt hiện tại,
  `audited` là biến thể lọc theo metadata. Ghi riêng kết quả rà nhãn thực tế nếu nhóm có thực hiện.
- Báo chênh lệch L1 − L4-test cùng CI bootstrap theo hộ. Ghi phạm vi quan sát của kết quả và giữ
  riêng diễn giải về error ranking với thay đổi risk và coverage khi chuyển ngưỡng.
- Dùng thư mục trên Drive khi bàn giao. Bảng và hình được chọn cho bài nộp có thể đặt trong
  [reports/](../../../reports/README.md). Dữ liệu nguồn nằm ở
  [vlm-data/dollarstreet](https://drive.google.com/drive/folders/1f3uUGoA9lsp5UfHXjMXT1qn71OC8ea3q).
- Rà nhãn đã làm theo cách sàng lọc kép và phân xử; xem [báo cáo rà nhãn](../../../reports/2026-12-01__exploratory__e1-label-audit/report.md).
  `protocol/dollarstreet/label_audit.csv` giữ nguyên, nên `audited` vẫn là biến thể lọc theo metadata.

[Hướng dẫn kỹ thuật E1](../README.md) ·
[Long2 · Pilot concept frequency](../../../docs/proposal/long2.md)
