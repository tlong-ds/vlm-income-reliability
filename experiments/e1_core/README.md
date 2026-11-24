# E1 — core mini-research

RQ1: AUROC_f(L1) − AUROC_f(L4) sau label audit, class control và household-cluster inference.
RQ2: threshold chọn ở L4 có giữ risk/coverage ở L1 không. RQ3: phần nào của gap đổi sau audit
và class control. Checkpoint: CLIP ViT-L/14 (`configs/clip_l14.json`) và SigLIP 2 B/16
(`configs/siglip2_b16.json`), cùng ảnh và class ID.

## Chạy

**Colab/Kaggle (đường chính):** [notebooks/e1_colab_kaggle.ipynb](../../notebooks/e1_colab_kaggle.ipynb).
Notebook tải `images_v2.csv` (kiểm tra hash), tải ảnh gốc của các topic giữ lại từ HF (khoảng 18 GB
cho 19 topic hiện tại), tạo manifest, chạy hai checkpoint trên GPU, chạy `analyze` và đóng gói bảng
kết quả. Thiếu đĩa thì tự chia 4 lô và gộp bằng `merge-runs`.

Các lệnh tương đương (máy nào có GPU và đủ đĩa):

```bash
uv sync --locked --extra fetch
uv run vlm-probe dollarstreet-fetch --metadata <images_v2.csv> --images <ảnh>        # --topics a,b để chia lô
uv run vlm-probe dollarstreet-manifest --metadata <images_v2.csv> --images <ảnh> --output <manifest> --allow-missing
uv run vlm-probe run --config configs/clip_l14.json --manifest <manifest>/manifest.csv \
  --prompts protocol/prompts/dollarstreet.json --cache-dir <cache> --output <runs>/clip_l14__dollarstreet__en3 --device cuda
uv run vlm-probe run --config configs/siglip2_b16.json --manifest <manifest>/manifest.csv \
  --prompts protocol/prompts/dollarstreet.json --cache-dir <cache> --output <runs>/siglip2_b16__dollarstreet__en3 --device cuda
uv run vlm-probe analyze --run <runs>/clip_l14__dollarstreet__en3 --run <runs>/siglip2_b16__dollarstreet__en3 \
  --output <kết quả>
```

Chia lô: chạy fetch → manifest → run cho từng nhóm topic (xoá ảnh giữa các lô), rồi
`vlm-probe merge-runs --part <run lô 1> --part <run lô 2> ... --output <run gộp>` cho mỗi checkpoint.

## Trước khi chạy xác nhận

1. Hai người audit `protocol/dollarstreet/class_map.csv` (hiện chép 19 topic của Gate A) và
   `label_audit.csv`, không xem dự đoán.
2. Nhóm xác nhận các giá trị tạm trong [protocol/CHANGELOG.md](../../protocol/CHANGELOG.md).
3. Tag `protocol-v1` ([protocol/README.md](../../protocol/README.md)), rồi chạy lại notebook.
   Mọi kết quả trước tag là exploratory.

## Bảng proposal → output của `analyze`

| Proposal | Ở đâu |
|---|---|
| T1 fixed-threshold L4→L1: retained risk/coverage | `gaps.csv`, `metric` = `<kind>_<value>_risk` / `_coverage`; mục RQ2 của `report.md` |
| T2 AUROC_f gap (chính), AUGRC, accuracy | `gaps.csv`, `analysis=pooled`, `metric` = `auroc_f`, `augrc`, `accuracy` |
| T3 class-controlled | `gaps.csv`, `analysis` = `common_classes` hoặc `class_standardized` (lớp đủ đúng–sai ở cả hai nhóm; số lớp ở cột `classes`) |
| T4 label-audit sensitivity | `variant` = `all` vs `audited`; tỉ lệ loại theo mức ở `exclusions.csv` |
| T5 household-bootstrap CI, cross-checkpoint | `ci_low`/`ci_high`/`valid_resamples` mọi bảng; một `run` mỗi checkpoint, draw dùng chung |
| Số hộ, số đúng/sai theo nhóm | `groups.csv` |
| Temperature, PID, threshold đã fit | `fit.json` |
| Matched-coverage risk | `summary.csv` / `gaps.csv`, `metric` = `risk_at_<c>` và `coverage_at_<c>` (coverage thực đạt) |

## Chưa có

- Phân tích trong cùng nước (within-country): cần quyết định ngưỡng số hộ trước.
- CI cho chênh lệch gap giữa hai checkpoint (hiện báo gap từng checkpoint với cùng draw).
- CI không gồm bất định của bước chọn threshold trên L4-calib.
