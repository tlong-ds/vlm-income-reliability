# E1 · Tách phần do accuracy và phần do xếp hạng (E-AURC)

> Đáp ứng ưu tiên 1 của thầy: phân biệt thất bại khi chuyển ngưỡng với suy giảm khả năng xếp hạng lỗi của
> confidence. Script: `experiments/e1_core/workflows/e1_eaurc.py`. Hai run Kaggle v4, protocol Draft 2, biến thể
> `all`, MSP với nhiệt độ đã fit, gộp lớp, bootstrap 2.000 lượt theo hộ (seed 0).

## Cách tách

AURC là diện tích dưới đường risk–coverage. Với một nhóm ảnh có tỷ lệ sai cho trước, AURC nhỏ nhất có thể
(AURC\*) đạt được khi confidence xếp **mọi** dự đoán đúng trên mọi dự đoán sai. Giá trị này chỉ phụ thuộc
tỷ lệ sai. Phần dư E-AURC = AURC − AURC\* (Geifman, Uziel và El-Yaniv, ICLR 2019) là phần do xếp hạng chưa hoàn
hảo. Vì vậy:

ΔAURC (L1 − L4-test) = ΔAURC\* (do accuracy) + ΔE-AURC (do xếp hạng)

AURC dùng đúng định nghĩa của pipeline (`vlm_probe.reliability.aurc`) và khớp `gaps.csv`; AURC\* đưa một thứ tự
hoàn hảo, không có hạng bằng nhau, vào cùng hàm đó.

## Kết quả (L1 − L4-test)

| Mô hình | AURC L4-test → L1 | ΔAURC | Phần do accuracy | Phần do xếp hạng | Tỷ lệ do xếp hạng |
|---|---|---|---|---|---|
| CLIP | 0,008 → 0,188 | +0,180 [0,144; 0,217] | +0,108 [0,084; 0,134] | +0,072 [0,054; 0,092] | **40%** [34%; 46%] |
| SigLIP 2 | 0,012 → 0,221 | +0,209 [0,170; 0,251] | +0,116 [0,091; 0,144] | +0,093 [0,069; 0,118] | **45%** [37%; 52%] |

Theo bậc thu nhập (phần do xếp hạng; tỷ lệ trên ΔAURC):

| | L3 | L2 | L1 |
|---|---|---|---|
| CLIP | +0,014 [0,009; 0,019]; 61% | +0,049 [0,038; 0,061]; 58% | +0,072; 40% |
| SigLIP 2 | +0,010 [0,001; 0,018]; 61% | +0,046 [0,032; 0,061]; 58% | +0,093; 45% |

Bảng đầy đủ: `eaurc.csv`.

## Đọc kết quả

- **Cả hai phần đều lớn và đều khác 0.** Ở L1, khoảng 55–60% mức tăng AURC đến từ accuracy thấp hơn, 40–45% đến
  từ xếp hạng kém hơn. Nghĩa là risk tăng ở L1 không chỉ do mô hình sai nhiều hơn: kể cả khi giữ nguyên số lỗi,
  confidence xếp chúng kém hơn.
- **Ở L2 và L3, phần do xếp hạng chiếm tỷ lệ lớn hơn** (khoảng 60%), vì accuracy giảm ít hơn trong khi xếp hạng
  đã kém đi.
- **Lưu ý khi đọc.** E-AURC cũng lớn lên khi số lỗi tăng, kể cả với cùng chất lượng xếp hạng (xếp ngẫu nhiên thì
  E-AURC = tỷ lệ sai − AURC\*). Vì vậy đây là phép tách mô tả, không phải quy kết nhân quả. Kiểm tra phụ: chia
  E-AURC cho mức của một thứ tự ngẫu nhiên, L1 vẫn xa thứ tự hoàn hảo hơn L4-test 3,5 lần với CLIP (0,24 so với
  0,068) và 2,9 lần với SigLIP 2 (0,31 so với 0,11). Kết quả này khớp với ΔAUROC_f.
