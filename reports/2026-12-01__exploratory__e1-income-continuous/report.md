# E1 · Thu nhập liên tục thay cho mức L1–L4

> Kế hoạch: [Bổ sung thu nhập liên tục](../../experiments/e1_core/README.md#bổ-sung-thu-nhập-liên-tục).
> Script: `experiments/e1_core/workflows/e1_income_continuous.py`. Biến thể `all`, MSP với nhiệt độ fit trên
> L4-dev, CI bootstrap 2.000 lượt theo hộ (seed 0).

## Mô hình chính (299 hộ đánh giá: L1–L3 và L4-test; 3.805 ảnh)

Hồi quy logistic: `correct ~ conf + inc + conf × inc + hiệu ứng cố định theo lớp`. `conf` là MSP chuẩn hoá;
`inc` là log2(mức tiêu dùng tháng trên một người trưởng thành tương đương, tính bằng USD điều chỉnh sức mua),
sau khi trừ trung bình log2 của các hộ đánh giá.

| Hệ số | CLIP ViT-L/14 | SigLIP 2 B/16 |
|---|---|---|
| conf (tại thu nhập trung bình) | 1,287 [1,192; 1,413] | 1,162 [1,063; 1,284] |
| log2(thu nhập) | 0,420 [0,355; 0,495] | 0,382 [0,311; 0,459] |
| **conf × log2(thu nhập)** | **0,163 [0,106; 0,225]** | **0,153 [0,091; 0,218]** |
| log2(thu nhập), mô hình không có conf | 0,435 [0,379; 0,501] | 0,429 [0,368; 0,494] |

Hệ số tương tác cho biết độ dốc giữa MSP chuẩn hoá và log-odds dự đoán đúng thay đổi bao nhiêu khi thu nhập
tăng gấp đôi, giữ các hiệu ứng lớp cố định. Đây là bằng chứng bổ sung về mối liên hệ giữa score và correctness
trên cohort đánh giá bằng biến thu nhập liên tục.

## Thăm dò: mọi hộ (396 hộ, 5.171 ảnh), score cosine margin

Tương tác bằng +0,321 [0,233; 0,415] (CLIP) và +0,273 [0,157; 0,383] (SigLIP 2).

## Năm nhóm thu nhập bằng số hộ (`bins.csv`, `income_bins.png`)

| Nhóm | Thu nhập tháng (USD điều chỉnh sức mua trên một người trưởng thành tương đương) | Hộ | Ảnh | Accuracy CLIP / SigLIP 2 | AUROC_f CLIP / SigLIP 2 |
|---|---|---:|---:|---|---|
| 1 | 27–84 | 60 | 659 | 0,604 / 0,599 | 0,829 / 0,802 |
| 2 | 84–207 | 60 | 755 | 0,747 / 0,738 | 0,806 / 0,828 |
| 3 | 209–397 | 59 | 745 | 0,800 / 0,838 | 0,874 / 0,881 |
| 4 | 398–827 | 60 | 794 | 0,860 / 0,869 | 0,888 / 0,872 |
| 5 | 832–10.090 | 60 | 852 | 0,921 / 0,919 | 0,940 / 0,921 |

Hồi quy dùng L2 rất yếu (C = 1.000) để hệ số của lớp không phân kỳ khi một lần lấy mẫu có lớp chỉ toàn đúng hoặc
toàn sai.

AUROC_f nhìn chung cao hơn ở các nhóm thu nhập cao, với dao động giữa vài nhóm liền kề. [Định nghĩa biến Dollar Street, §4.2](https://proceedings.neurips.cc/paper_files/paper/2022/file/5474d9d43c0519aa176276ff2c1ca528-Paper-Datasets_and_Benchmarks.pdf#page=5)
