# Đọc code

Toàn bộ code nằm trong `src/vlm_probe/`. Hai tầng: **inference** (GPU, một lần mỗi checkpoint)
và **phân tích** (CPU, chạy lại bao nhiêu lần cũng được trên embedding đã lưu).

| File | Làm gì |
|---|---|
| `prompts.py` | Prompt pool (ngôn ngữ → template, từ file JSON hoặc mặc định), hàng prompt và điều kiện (từng template + ensemble mỗi ngôn ngữ) |
| `model.py` | `Encoder`: tải CLIP/SigLIP 2 đúng revision, embedding ảnh/text chuẩn hoá L2, `logit_scale`, `logit_bias`, logits forward pass |
| `data.py` | Đọc và kiểm tra manifest (nhãn, split tuỳ chọn, hash, ảnh trùng); dữ liệu smoke CIFAR |
| `run.py` | `run()` mã hoá một dataset với một model và ghi thư mục run; `load_run()` đọc lại; cache ảnh |
| `datasets/dollarstreet.py` | `images_v2.csv` → mức thu nhập theo hộ, vai trò hộ, thống kê topic, class map nháp, manifest |
| `scores.py` | Logits ensemble từ run; msp, entropy, margin, agreement, PID; fit temperature và PID trên nguồn |
| `reliability.py` | Risk–coverage, AUROC_f, AUGRC, AURC, threshold theo coverage/risk, class-standardized AUROC_f |
| `bootstrap.py` | Draw bootstrap theo hộ, khoảng tin cậy percentile |
| `analysis.py` | E1: ghép run với protocol, fit trên L4-dev/calib, đánh giá L4-test và L1–L3, gap + CI, report |
| `metrics.py` | Accuracy, macro F1, so sánh cặp điều kiện (dùng trong `metrics.json` của run) |
| `cli.py` | Lệnh `vlm-probe ...`, chỉ chuyển tham số vào các hàm trên |

## Một run (`run.py` → `run`)

1. Đọc manifest; lọc theo `--split` nếu có, mặc định lấy mọi dòng.
2. Dựng hàng prompt từ pool (dừng nếu lớp thiếu tên ở ngôn ngữ pool cần).
3. Mã hoá ảnh (qua cache nếu có `--cache-dir`) → `image` N × D; mã hoá prompt → `text` P × C × D.
4. `check_logits`: `logit_scale · cosine + logit_bias` phải bằng logits của model trên 4 ảnh đầu.
5. Mỗi điều kiện: trung bình embedding các template, chuẩn hoá lại, cosine với ảnh, argmax.
6. Ghi bốn file vào `<output>.partial` rồi đổi tên thành `<output>`.

## Một lần phân tích (`analysis.py` → `analyze`)

1. Đọc protocol: `protocol.json` (mục `analysis`), `households.csv`, `label_audit.csv`, prompt pool.
2. Mỗi run: kiểm tra pool và class map khớp protocol, ghép hộ → mức/vai trò, tính logits ensemble.
3. Draw bootstrap theo hộ cho từng nhóm, một lần, dùng chung cho mọi score và mọi run.
4. Mỗi biến thể (`all`, `audited`): temperature + PID trên L4-dev, threshold trên L4-calib, metric
   trên L4-test và từng mức đích, gap đích − nguồn kèm CI; `audited` thêm class control.
5. Ghi `summary.csv`, `gaps.csv`, `groups.csv`, `exclusions.csv`, `fit.json`, `report.md`, hình.

## Test

`test_run.py` chạy `run()` với encoder giả và một pipeline manifest → run → analyze.
`test_reliability.py` đối chiếu AUROC_f với scikit-learn và đẳng thức AUGRC–AUROC_f.
`test_scores.py`, `test_analysis.py`, `test_dollarstreet.py`, `test_protocol.py` cho các phần còn lại.

```bash
uv run pytest -q
uv run ruff check src tests
```
