# E1 · Chuyển ngưỡng abstention (Trang)

Báo cáo này được sinh từ `fit.json`, `gaps.csv`, `summary.csv` và `groups.csv` bằng `experiments/e1_core/workflows/e1_abstention_threshold_transfer.py`. Phân tích dùng `variant=all`, `analysis=pooled`, score MSP; ngưỡng được chọn ở L4-calib và áp dụng cố định khi đọc các dòng `coverage_0.8_*`.

## Bảng chuyển ngưỡng

| Model | Ngưỡng MSP | L4-test coverage | L1 coverage | Δ coverage | CI 95% của Δ coverage | L4-test risk | L1 risk | Δ risk | CI 95% của Δ risk | n bootstrap |
|-|-:|-:|-:|-:|-|-:|-:|-:|-|-:|
| CLIP ViT-L/14 | 0.8473 | 0.798 | 0.460 | -0.338 | [-0.396, -0.275] | 0.011 | 0.157 | 0.146 | [0.094, 0.198] | 2000 |
| SigLIP 2 B/16 | 0.9215 | 0.796 | 0.434 | -0.363 | [-0.413, -0.307] | 0.015 | 0.178 | 0.163 | [0.107, 0.217] | 2000 |

Coverage giảm mạnh khi chuyển ngưỡng nguồn từ L4-calib sang L1: CLIP ViT-L/14 từ 0.798 xuống 0.460 (Δ=-0.338, CI [-0.396, -0.275]); SigLIP 2 B/16 từ 0.796 xuống 0.434 (Δ=-0.363, CI [-0.413, -0.307]).
Risk tăng trên L1 ở cùng ngưỡng: CLIP ViT-L/14 từ 0.011 lên 0.157 (Δ=0.146, CI [0.094, 0.198]); SigLIP 2 B/16 từ 0.015 lên 0.178 (Δ=0.163, CI [0.107, 0.217]).

## So sánh tại coverage tương đương

Bảng dưới hiển thị coverage thực đạt (có thể lệch nhẹ do cỡ mẫu hoặc đồng hạng) và risk ở các mốc yêu cầu 0,5; 0,7; 0,9.

| Model | Mốc | L4-test coverage | L4-test risk | L1 coverage | L1 risk |
|-|-:|-:|-:|-:|-:|
| CLIP ViT-L/14 | 0.5 | 0.500 | 0.000 | 0.499 | 0.179 |
| CLIP ViT-L/14 | 0.7 | 0.699 | 0.004 | 0.699 | 0.293 |
| CLIP ViT-L/14 | 0.9 | 0.900 | 0.028 | 0.899 | 0.399 |
| SigLIP 2 B/16 | 0.5 | 0.500 | 0.003 | 0.499 | 0.213 |
| SigLIP 2 B/16 | 0.7 | 0.699 | 0.002 | 0.699 | 0.334 |
| SigLIP 2 B/16 | 0.9 | 0.900 | 0.041 | 0.899 | 0.402 |

![Risk tại các mốc coverage, MSP, all/pooled; dải màu là CI 95% theo hộ](risk_coverage_grid.png)

## Đối chiếu accuracy và AUROC_f

Ở `all/pooled`, accuracy và AUROC_f đều giảm ở L1 so với L4-test; đây là bối cảnh cần giữ khi diễn giải risk tăng, vì thay đổi risk không chỉ là thay đổi coverage.

| Model | Metric | L4-test | L1 | Δ L1 − L4-test | CI 95% |
|-|-|-:|-:|-:|-|
| CLIP ViT-L/14 | accuracy | 0.922 | 0.569 | -0.353 | [-0.402, -0.303] |
| CLIP ViT-L/14 | auroc_f | 0.940 | 0.825 | -0.115 | [-0.161, -0.073] |
| SigLIP 2 B/16 | accuracy | 0.920 | 0.554 | -0.366 | [-0.415, -0.316] |
| SigLIP 2 B/16 | auroc_f | 0.915 | 0.791 | -0.125 | [-0.173, -0.071] |

## Giới hạn và nguồn hình

Support ảnh dùng trong bảng chính: CLIP ViT-L/14: L1 415 ảnh, L4-test 678 ảnh; SigLIP 2 B/16: L1 415 ảnh, L4-test 678 ảnh. CI là bootstrap theo hộ với ngưỡng đã cố định; bất định của bước chọn ngưỡng không nằm trong CI.

`risk_coverage.png` nguồn là hình của pipeline, gồm biến thể `audited` (lọc metadata) và các cohort L4, L1, L2, L3. Bảng chính ở trên vẫn giữ `variant=all` theo workflow.

![Risk–coverage nguồn](risk_coverage_source.png)
