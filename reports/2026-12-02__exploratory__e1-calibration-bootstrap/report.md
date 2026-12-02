# E1 · Khoảng tin cậy có tính độ bất định của bước fit

> Đáp ứng ưu tiên 3 của thầy (độ tin cậy thống kê) và gỡ một hạn chế đã nêu trong bài.
> Script: `experiments/e1_core/workflows/e1_calibration_bootstrap.py`. Dữ liệu: hai run Kaggle v4,
> protocol Draft 2, biến thể `all`, MSP, gộp lớp.
>
> Cột `fixed_ci_*` lấy từ `gaps.csv` của lượt `analyze` chạy lại trên CPU (`outputs/e1-cpu-verification/cpu/`).
> Dùng `gaps.csv` gốc từ Kaggle thì 4 ô lệch tối đa 6e-5 (cận CI L3/L2 và `width_ratio`), không đổi số nào trong bài.
>
> ```bash
> runs=outputs/kaggle-e1-clip-saved/e1/c9bdfa100011/kaggle-v4/runs
> uv run --locked python experiments/e1_core/workflows/e1_calibration_bootstrap.py \
>   --run $runs/siglip2_b16__dollarstreet__en3 --run $runs/clip_l14__dollarstreet__en3 \
>   --fixed outputs/e1-cpu-verification/cpu/gaps.csv --output <thư mục mới>
> ```

## Câu hỏi

Bootstrap của pipeline lấy mẫu lại hộ ở các nhóm được so sánh, nhưng giữ cố định nhiệt độ (fit trên L4-dev)
và ngưỡng (fit trên L4-calib). Vì vậy CI chưa phản ánh việc nhiệt độ và ngưỡng cũng chỉ được ước lượng từ
49 và 48 hộ. Ở đây mỗi lượt bootstrap:
1. Lấy mẫu lại hộ ở cả L4-dev, L4-calib, L4-test, L1, L2 và L3.
2. Fit lại nhiệt độ trên L4-dev đã lấy mẫu, dùng lưới của protocol.
3. Fit lại cả ba ngưỡng đã chốt (coverage 80%, coverage 50%, risk 20%) trên L4-calib đã lấy mẫu.
4. Tính lại chênh lệch giữa mỗi nhóm và L4-test.

Dùng 2.000 lượt, seed 0, các lượt rút chung cho hai mô hình.

## Kết quả (L1 − L4-test)

| Mô hình | Chỉ số | Δ | CI cũ (giữ cố định) | CI mới (fit lại) | Độ rộng mới / cũ |
|---|---|---:|---|---|---:|
| CLIP | Accuracy | −0,353 | [−0,402; −0,303] | [−0,400; −0,305] | 0,97 |
| CLIP | AUROC_f | −0,115 | [−0,161; −0,073] | [−0,162; −0,072] | 1,02 |
| CLIP | Coverage, ngưỡng 80% | −0,338 | [−0,396; −0,275] | [−0,393; −0,255] | 1,15 |
| CLIP | Risk, ngưỡng 80% | +0,146 | [0,094; 0,198] | [0,098; 0,219] | 1,17 |
| CLIP | Risk, quy tắc risk 20% | +0,343 | [0,289; 0,395] | [0,287; 0,391] | 0,98 |
| SigLIP 2 | Accuracy | −0,366 | [−0,415; −0,316] | [−0,417; −0,315] | 1,04 |
| SigLIP 2 | AUROC_f | −0,125 | [−0,173; −0,071] | [−0,179; −0,071] | 1,05 |
| SigLIP 2 | Coverage, ngưỡng 80% | −0,363 | [−0,413; −0,307] | [−0,419; −0,308] | 1,05 |
| SigLIP 2 | Risk, ngưỡng 80% | +0,163 | [0,107; 0,217] | [0,107; 0,227] | 1,10 |
| SigLIP 2 | Risk, quy tắc risk 20% | +0,357 | [0,308; 0,405] | [0,304; 0,405] | 1,04 |

Bảng đầy đủ (thêm L2, L3, coverage và risk ở cả ba quy tắc): `calibration_bootstrap.csv`.

## Đọc kết quả

- **Không kết luận nào đổi.** Với các so sánh chính, CI rộng thêm tối đa 17% và vẫn loại 0.
- **Nhiệt độ khá ổn định.** CLIP chọn T = 1,0 ở 85% số lượt; SigLIP 2 chọn T = 0,75 ở 73% số lượt, còn lại là 1,0
  (`calibration_fits.json`).
- **Ngưỡng là phần bất định nhất.** Ngưỡng coverage 80% dao động 0,80–0,94 (CLIP) và 0,82–0,95 (SigLIP 2)
  theo khoảng 95%. Vì vậy coverage của quy tắc risk 20% có CI rộng gấp 1,8–2,1 lần.
- **Một CI chạm 0.** Ở quy tắc chặt (coverage 50%), Δrisk của SigLIP 2 có CI [−0,003; 0,080]: chưa đủ bằng
  chứng rằng risk L1 cao hơn L4-test ở mức ngưỡng này. Bài không kết luận gì về chênh lệch đó, chỉ báo mức
  risk và coverage.
- AUROC_f gần như không đổi vì nhiệt độ chỉ dao động giữa hai giá trị liền kề của lưới.
