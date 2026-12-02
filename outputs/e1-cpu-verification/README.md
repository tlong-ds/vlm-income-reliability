# E1 · Tái lập phân tích trên CPU

Chạy lại phần kiểm tra của Tuấn trong `reports/2026-11-29__exploratory__e1-rq1/report.md`
(mục "Tái lập trên CPU") trên một máy khác, ngày 02/12/2026.

## Đối chiếu với gì

- **Bản gốc:** `vlm-data/results/e1/c9bdfa100011/kaggle-v4/analysis/paired-clip-siglip2/`
  (`gaps.csv`, `summary.csv`, `groups.csv`, `exclusions.csv`, `fit.json`): 1.080 + 1.280 + 24 + 4 = 2.388 dòng.
- **Run:** `vlm-data/results/e1/c9bdfa100011/kaggle-v4/runs/{siglip2_b16,clip_l14}__dollarstreet__en3`,
  chép về máy trước khi đọc. SHA-256 của cả 8 file run có trong `verification.json`.
- **Protocol:** `protocol/dollarstreet` (Draft 2) trong repo. Thứ tự run giống bản gốc: SigLIP 2 rồi CLIP.

## Lệnh

```bash
uv run --locked python experiments/e1_core/workflows/e1_cpu_verify.py \
  --original outputs/e1-cpu-verification/original \
  --run outputs/e1-cpu-verification/original/runs/siglip2_b16__dollarstreet__en3 \
  --run outputs/e1-cpu-verification/original/runs/clip_l14__dollarstreet__en3 \
  --output outputs/e1-cpu-verification
```

Script gọi `vlm-probe analyze` (đầu ra trong `cpu/`, log trong `analyze.log`) rồi so từng ô với bản gốc.
Ô chữ phải trùng khớp. Ô số được phép lệch tối đa `1e-10`.

## Môi trường

macOS arm64, Python 3.11.13, NumPy 2.4.6, SciPy 1.17.1. Phần mã phân tích (`src/`) trùng với commit
`722d8b1` mà Tuấn đã dùng, kể cả cây làm việc.

## Kết quả

| Kiểm tra | Kết quả |
|---|---|
| Hai run khớp thứ tự 5.171 ảnh, SHA-256 ảnh, nhãn, hộ, lớp và prompt | Khớp |
| Sáu mã băm protocol trong `fit.json` gốc so với protocol hiện tại | Khớp cả sáu |
| Ô chữ khác nhau | 0 |
| Ô số lệch quá `1e-10` | **246** (156 trong `gaps.csv`, 90 trong `summary.csv`; 0 trong `groups.csv` và `exclusions.csv`) |
| Sai số tuyệt đối lớn nhất | **0,0001895903**: `gaps.csv`, CLIP, `all`, L2 so với L4-test, MSP, cận trên CI của `risk_at_0.9` |
| Ô của so sánh chính L1 so với L4-test (accuracy, AUROC_f) | Không ô nào lệch |

Các ô lệch nằm ở AURC, AUGRC, AUROC_f và coverage/risk tại mức giữ lại cố định. Chúng chủ yếu thuộc các so sánh
phụ với L2 và L3. Sai số AUROC_f lớn nhất là 2,3e-5. `diffs.csv` liệt kê từng ô lệch.

**Kết luận:** khớp đúng báo cáo của Tuấn: cùng 246 ô, cùng ô lệch lớn nhất, cùng giá trị 0,0001895903.
Kết luận RQ1–RQ3 không đổi.

## Ghi chú về file

`original/` (bản chép của các file gốc trên Drive, kể cả hai run) chỉ có trên máy chạy, không đưa lại lên Drive.
Đường dẫn trong `cpu/fit.json` đã đổi thành đường dẫn tương đối theo gốc repo.
