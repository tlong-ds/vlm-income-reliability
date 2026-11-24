# E1 — core mini-research

RQ1: AUROC_f(L1) − AUROC_f(L4) sau label audit, class control và household-cluster inference.
RQ2: threshold chọn ở L4 có giữ risk/coverage ở L1 không. RQ3: phần nào của gap đổi sau audit
và class control. Checkpoint: CLIP ViT-L/14 (`configs/clip_l14.json`) và SigLIP 2 B/16
(`configs/siglip2_b16.json`), cùng ảnh và class ID.

## Các bước

1. **Protocol** (CPU, máy nào cũng được): sinh bảng hộ và thống kê topic.
   ```bash
   uv run vlm-probe dollarstreet-protocol --metadata data/raw/dollarstreet/images_v2.csv \
     --imagenet-map data/raw/dollarstreet/dataset_dollarstreet/topics_to_imagenet_classes_map.json
   ```
2. **Audit class map** (2 người): điền `keep`, `reason`, sửa `en` trong
   `protocol/dollarstreet/class_map.csv`; dùng `topic_stats.csv` để xem số hộ đúng/sai khả dĩ
   theo mức. Audit nhãn ảnh vào `label_audit.csv`, không xem dự đoán.
3. **Manifest** (nơi có ảnh Dollar Street):
   ```bash
   uv run vlm-probe dollarstreet-manifest --metadata <images_v2.csv> --images <thư mục chứa assets/> \
     --output data/dollarstreet
   uv run vlm-probe validate data/dollarstreet/manifest.csv
   ```
4. **Freeze**: tag `protocol-v1` (xem [protocol/README.md](../../protocol/README.md)).
5. **Inference** (GPU, Colab/Kaggle), một lần mỗi checkpoint, mọi ảnh:
   ```bash
   uv run vlm-probe run --config configs/clip_l14.json --manifest data/dollarstreet/manifest.csv \
     --prompts protocol/prompts/dollarstreet.json --cache-dir <Drive>/vlm-cache \
     --output <Drive>/runs/clip_l14__dollarstreet__en3 --device cuda
   uv run vlm-probe run --config configs/siglip2_b16.json --manifest data/dollarstreet/manifest.csv \
     --prompts protocol/prompts/dollarstreet.json --cache-dir <Drive>/vlm-cache \
     --output <Drive>/runs/siglip2_b16__dollarstreet__en3 --device cuda
   ```
6. **Phân tích** (CPU, khoảng 1–2 phút mỗi checkpoint với 2.000 resample):
   ```bash
   uv run vlm-probe analyze --run <Drive>/runs/clip_l14__dollarstreet__en3 \
     --run <Drive>/runs/siglip2_b16__dollarstreet__en3 --output <Drive>/e1/protocol-v1
   ```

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
