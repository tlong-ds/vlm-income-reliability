# Pilot concept frequency · ImageNet-1k × OpenCLIP ViT-B/32 (LAION-400M)

> **Câu hỏi.** Concept frequency trong pretraining có giúp dự báo khả năng confidence phân biệt dự
> đoán đúng–sai (AUROC_f trong lớp) **sau khi đã biết accuracy theo lớp** hay không?
> Đây là pilot thăm dò cho hướng bài báo sau môn, không thuộc bài nộp E1.
> Thiết kế chốt trước khi chạy: [`config.json`](../../experiments/concept_frequency/config.json) ·
> [README và các điểm lệch](../../experiments/concept_frequency/README.md).

## Kết luận ngắn

- **Tái lập đúng thiết lập của tác giả.** Accuracy 60,24% trên 50.000 ảnh, so với 60,238% công bố.
  Accuracy theo lớp tương quan 0,9998 với bảng công bố, 954/1.000 lớp trùng khớp hoàn toàn.
- **Không thấy giá trị dự báo tăng thêm của frequency.** Thêm `log1p(count)` vào mô hình chỉ dùng accuracy
  không làm giảm sai số dự báo ngoài mẫu: ΔMSE = −0,000007, CI 95% [−0,000075; 0,000056], tức chưa
  tới ±0,5% của MSE nền. Kết quả không đổi qua cả bốn phân tích độ nhạy.
- **AUROC_f trong lớp có tín hiệu dự báo được, nhưng tín hiệu đó đi qua accuracy.** Riêng accuracy
  giải thích 39% phương sai ngoài mẫu. Độ tin cậy chia đôi của AUROC_f giữa hai nửa ảnh là r = 0,61.
- **Theo tiêu chí quyết định trong đề cương:** dữ liệu, support và thiết kế đều đạt (a)–(c). Câu trả lời trên
  ImageNet với checkpoint này là **không**. Chưa nên cam kết bài báo theo câu hỏi hiện tại nếu không
  đổi thiết kế (xem mục 5).

## 1. Thiết lập

| Mục | Giá trị |
|---|---|
| Dữ liệu | ImageNet-1k validation, 50.000 ảnh, 50 ảnh/lớp, 1.000 lớp ứng viên. JPEG gốc ILSVRC2012 lấy từ dữ liệu cuộc thi Kaggle |
| Checkpoint | OpenCLIP `ViT-B-32` + `laion400m_e32`, giống `zero_shot_eval.py` của tác giả @ `11ef009` |
| Prompts | 80 template OpenAI, tên lớp theo danh sách của tác giả |
| Count | LAION-400M `integrated_tlemmatized_i0.7` (chính, 184 lớp có count = 0), `rampp0.7` (độ nhạy, 33 lớp có count = 0) |
| Score | MSP (chính), margin cosine (độ nhạy) |
| Tách ảnh | Mỗi lớp: 25 ảnh A để ước lượng accuracy, 25 ảnh B để tính AUROC_f trong lớp, seed 0 |
| Mô hình so sánh | OLS `auroc_B ~ acc_A` so với `auroc_B ~ acc_A + log1p(count)`, CV 10-fold theo lớp, cùng fold cho hai mô hình |
| Suy luận | CI bootstrap 2.000 lượt theo lớp cho ΔMSE ngoài mẫu và hệ số của `log1p(count)` |
| Chạy | Kaggle T4, torch 2.11, open_clip 3.2.0 (`ltl1603/concept-frequency-pilot-imagenet`, version 5); phân tích trên CPU |

## 2. Support theo nhóm count

Bốn nhóm gần tứ phân vị theo count, các lớp có count bằng nhau nằm cùng nhóm. Cách chia trùng với
bảng support dự kiến trong đề cương.

| Count | Lớp | Đúng | Sai | Accuracy | Lớp đủ đúng và sai (50 ảnh) | Lớp dùng được ở nửa B | AUROC_f gộp [CI 95%] | AUROC_f trung bình trong lớp |
|---|---:|---:|---:|---:|---:|---:|---|---:|
| 0–5 | 254 | 7.090 | 5.610 | 55,8% | 249 | 245 | 0,805 [0,786; 0,822] | 0,767 |
| 6–358 | 246 | 7.095 | 5.205 | 57,7% | 245 | 243 | 0,797 [0,778; 0,813] | 0,765 |
| 362–4.256 | 250 | 7.795 | 4.705 | 62,4% | 247 | 243 | 0,819 [0,803; 0,834] | 0,791 |
| 4.308–500.147 | 250 | 8.140 | 4.360 | 65,1% | 249 | 247 | 0,826 [0,812; 0,840] | 0,808 |

Accuracy và AUROC_f trung bình trong lớp đều tăng nhẹ theo count. Tuy vậy, AUROC_f gộp chỉ mang tính mô tả,
vì thang score có thể khác nhau giữa các lớp. Count tương quan yếu với accuracy (Spearman 0,15), còn
accuracy tương quan mạnh với AUROC_f trong lớp (0,72).

Có 22 lớp bị loại khỏi phân tích chính vì nửa B không có đủ cả dự đoán đúng lẫn sai: 9 / 3 / 7 / 3 lớp
theo bốn nhóm count. Phần lớn là lớp toàn đúng (14) hoặc toàn sai (8), không dồn vào nhóm count nào.

## 3. Giá trị dự báo tăng thêm (kết quả chính)

| Thiết lập | Lớp | MSE nền | MSE thêm count | ΔMSE [CI 95%] | Hệ số `log1p(count)` [CI 95%] |
|---|---:|---:|---:|---|---|
| **Chính:** acc_A → AUROC_f nửa B, integrated, MSP | 978 | 0,015849 | 0,015856 | −0,000007 [−0,000075; 0,000056] | −0,0011 [−0,0032; 0,0012] |
| Đổi vai A/B | 974 | 0,015679 | 0,015689 | −0,000010 [−0,000088; 0,000065] | 0,0013 [−0,0009; 0,0034] |
| Count `rampp0.7` | 978 | 0,015849 | 0,015858 | −0,000009 [−0,000075; 0,000058] | −0,0012 [−0,0035; 0,0012] |
| Score margin | 978 | 0,016809 | 0,016828 | −0,000018 [−0,000049; 0,000013] | −0,0004 [−0,0026; 0,0020] |
| Nền có thêm acc_A² | 978 | 0,015709 | 0,015715 | −0,000006 [−0,000074; 0,000056] | −0,0011 [−0,0032; 0,0011] |

ΔMSE dương nghĩa là count giúp dự báo. Mọi khoảng tin cậy đều chứa 0 và hẹp: cận trên tương ứng mức
cải thiện tối đa khoảng 0,4% MSE nền. Hệ số của `log1p(count)` đổi dấu giữa các thiết lập. Một lần count
tăng gấp e lần ứng với thay đổi AUROC_f dưới 0,004.

**Trần dự báo.** Phương sai AUROC_f trong lớp ở nửa B là 0,0261. Riêng accuracy đã giải thích 39%
phương sai ngoài mẫu. Tương quan AUROC_f giữa hai nửa ảnh của cùng lớp là 0,61 (Spearman 0,56). Vì vậy
phần phương sai có thể dự báo bị giới hạn bởi nhiễu do mỗi lớp chỉ có 25 ảnh, và accuracy đã chiếm
khoảng hai phần ba phần đó.

## 4. Đọc kết quả

Trên ImageNet với OpenCLIP ViT-B/32 LAION-400M, frequency liên quan tới AUROC_f chủ yếu thông qua
accuracy. Khi đã biết accuracy theo lớp, không còn thông tin dự báo nào đáng kể. Kết luận này chặt chẽ
về mặt thống kê, nhờ 978 lớp và CI hẹp, nhưng chỉ đúng trong phạm vi thiết kế:

- Chỉ có một checkpoint và một dataset. ImageNet chủ yếu gồm các concept phổ biến; chỉ 18% lớp có count = 0
  theo estimator chính.
- Count được dùng dưới dạng `log1p` tuyến tính trong OLS. Ngưỡng hoặc hiệu ứng phi tuyến ở vùng count rất
  thấp chưa được kiểm tra riêng.
- Mô hình nền dùng accuracy ước lượng trên 25 ảnh. Sai số đo của accuracy có thể khiến các biến tương
  quan với nó, kể cả count, trông như có ích. Ở đây count không có ích, nên rủi ro này không ảnh hưởng.
- Count là ước lượng theo tên concept. Sai số đếm làm suy giảm (attenuate) mọi mối liên hệ với count.
- Lệch kích hoạt QuickGELU kế thừa từ thiết lập của tác giả. Giữ nguyên để accuracy khớp bảng công bố.

## 5. Đề xuất

1. **Không mở rộng câu hỏi hiện tại trên ImageNet.** Nếu đưa vào báo cáo, trình bày như một kết quả
   âm có kiểm định ngoài mẫu.
2. **Let It Wag!** (đã làm 02/12, [báo cáo](../2026-12-02__exploratory__concept-frequency-liw/report.md): kết quả cũng âm, ΔMSE −0,000132 [−0,000319; 0,000061]) là phép thử còn lại có ý nghĩa. Ở đó 224/288 lớp có count = 0 theo estimator integrated,
   nên cần chọn estimator image-only `rampp0.7` (75 lớp count = 0) và xác thực mapping trước. Với
   450 ảnh/lớp, nửa B có nhiều ảnh hơn, nên trần dự báo cao hơn ImageNet.
3. **Đổi câu hỏi:** thay vì AUROC_f, dự báo chênh lệch giữa confidence và accuracy (calibration gap)
   theo frequency. Hoặc dùng frequency như biến điều tiết cho thất bại khi chuyển phân phối (Dollar Street).

## Truy vết

- Bảng: [`analysis/01_class_table.csv`](analysis/01_class_table.csv) (1.000 lớp),
  [`02_support_by_count_group.csv`](analysis/02_support_by_count_group.csv),
  [`03_incremental_value.csv`](analysis/03_incremental_value.csv),
  [`04_excluded_by_group.csv`](analysis/04_excluded_by_group.csv), [`summary.json`](analysis/summary.json).
- Dự đoán từng ảnh, embeddings và `run.json`: output của notebook Kaggle
  `ltl1603/concept-frequency-pilot-imagenet` version 5, bản sao cục bộ ở `outputs/concept-frequency/pilot-v1/`.
- Chạy lại phân tích: `uv run --locked --group concept python experiments/concept_frequency/cf_pilot.py analyze --out outputs/concept-frequency/pilot-v1 --report <thư mục>`.
