# Pilot concept frequency · Let It Wag! × OpenCLIP ViT-B/32 (LAION-400M)

> **Câu hỏi** (giống nhánh ImageNet): concept frequency trong pretraining có giúp dự báo AUROC_f trong lớp
> **sau khi đã biết accuracy theo lớp** không? Nhánh này trả lời ba yêu cầu pilot của thầy:
> (1) kiểm tra dữ liệu và count của Udandarao et al. trên Let It Wag!; (2) đủ dự đoán đúng/sai theo nhóm
> tần suất hay không; (3) yếu tố gây nhiễu, đặc biệt là khác biệt giữa dataset.
> Thiết kế chốt trước inference: [`config_liw.json`](../../experiments/concept_frequency/config_liw.json) ·
> [README](../../experiments/concept_frequency/README.md) · nhánh ImageNet:
> [báo cáo](../2026-12-01__exploratory__concept-frequency-pilot/report.md).

## Kết luận ngắn

- **Tái lập đúng kết quả công bố.** Accuracy 32,904% trên 130.500 ảnh, so với 32,888% công bố. Accuracy theo
  lớp tương quan 0,99995 với bảng công bố, và 289/290 lớp lệch dưới 1 điểm phần trăm.
- **Support đủ.** Mỗi nhóm tần suất có 8.300–12.000 dự đoán đúng và 19.900–23.900 dự đoán sai. Có 272/290 lớp
  dùng được cho AUROC_f trong lớp. AUROC_f với 225 ảnh mỗi nửa ổn định hơn nhiều so với ImageNet: độ tin cậy
  chia đôi r = 0,89, so với 0,61 ở ImageNet.
- **Count không thêm giá trị dự báo.** ΔMSE = −0,000132, CI 95% [−0,000319; 0,000061]. Cận trên tương ứng
  mức cải thiện tối đa 0,4% MSE nền. Kết quả không đổi qua bốn phân tích độ nhạy và cả hai estimator.
- **Khác biệt giữa dataset có thật, nhưng count không giải thích được.** Ở cùng mức accuracy, AUROC_f của
  Let It Wag! thấp hơn ImageNet khoảng 0,03. Mô hình học trên ImageNet đoán AUROC_f của Let It Wag! cao hơn thực
  tế 0,039. Thêm count làm dự báo chéo dataset **tệ hơn**.
- **Theo tiêu chí đã chốt** (count chỉ có ích nếu CI của ΔMSE nằm trên 0): câu trả lời là **không**, ở cả hai
  dataset.

## 1. Thiết lập

| Mục | Giá trị |
|---|---|
| Dữ liệu | `bethgelab/Let-It-Wag` @ `e052bb4`, 290 lớp × 450 ảnh = 130.500 ảnh; mã băm danh sách nhãn khớp cấu hình |
| Checkpoint | OpenCLIP `ViT-B-32` + `laion400m_e32`, `open_clip_torch==3.2.0`, float32, Kaggle T4 (`ltl1603/concept-frequency-pilot-let-it-wag`, version 1) |
| Tên lớp và prompt | Như tác giả @ `11ef009`: tên thư mục bỏ hậu tố `_bird`/`_flowers`/`_aircraft`/`_food`, giữ dấu gạch dưới; 80 template `let_it_wag_combined` |
| Count | `rampp0.7` (chính, vì với integrated 224/288 lớp có count = 0) và integrated (độ nhạy); tra trên mọi bảng LAION-400M của tác giả |
| Tách ảnh, mô hình so sánh, suy luận | Như nhánh ImageNet: A/B 225/225 ảnh mỗi lớp (seed 0), OLS `auroc_B ~ acc_A` so với `+ log1p(count)`, CV 10-fold theo lớp, bootstrap 2.000 lượt theo lớp |

**Mapping.** Với `rampp0.7`: 284 lớp hợp lệ, trong đó 75 lớp count = 0. Năm lớp có count mâu thuẫn giữa các
bảng (`English_Setter`, `Japanese_Chin`, `Scottish_Terrier`, `Shih_Tzu`, `Staffordshire_Bull_Terrier`) và
`stratified_texture` không có count; sáu lớp này bị loại. Với integrated: 288 lớp hợp lệ (224 lớp count = 0),
`Shih_Tzu` mâu thuẫn.

## 2. Support theo nhóm count (`rampp0.7`)

| Count | Lớp | Đúng | Sai | Accuracy | Lớp dùng được ở nửa B | AUROC_f gộp [CI 95%] | AUROC_f trung bình trong lớp |
|---|---:|---:|---:|---:|---:|---|---:|
| 0 | 75 | 9.876 | 23.874 | 29,3% | 74 | 0,721 [0,671; 0,765] | 0,594 |
| 1–61 | 67 | 8.267 | 21.883 | 27,4% | 61 | 0,720 [0,671; 0,762] | 0,588 |
| 63–1.077 | 71 | 11.550 | 20.400 | 36,2% | 67 | 0,737 [0,689; 0,779] | 0,659 |
| 1.091–8.864 | 71 | 12.028 | 19.922 | 37,6% | 70 | 0,785 [0,738; 0,825] | 0,659 |

- Accuracy và AUROC_f nhích lên theo count. Nhưng count tương quan yếu với accuracy (Spearman 0,15), trong khi
  accuracy tương quan mạnh với AUROC_f trong lớp (0,76). AUROC_f gộp chỉ mang tính mô tả.
- Mười hai lớp bị loại vì nửa B toàn sai. Có 6 lớp accuracy bằng 0 trên toàn bộ 450 ảnh.

## 3. Giá trị dự báo tăng thêm (kết quả chính)

| Thiết lập | Lớp | MSE nền | MSE thêm count | ΔMSE [CI 95%] | Hệ số `log1p(count)` [CI 95%] |
|---|---:|---:|---:|---|---|
| **Chính:** acc_A → AUROC_f nửa B, `rampp0.7`, MSP | 272 | 0,016114 | 0,016245 | −0,000132 [−0,000319; 0,000061] | 0,0020 [−0,0026; 0,0067] |
| Đổi vai A/B | 275 | 0,015842 | 0,015693 | +0,000149 [−0,000320; 0,000619] | 0,0047 [−0,0003; 0,0096] |
| Count integrated | 276 | 0,015850 | 0,015925 | −0,000075 [−0,000277; 0,000086] | 0,0051 [−0,0047; 0,0150] |
| Score margin | 272 | 0,017251 | 0,017382 | −0,000131 [−0,000221; −0,000036] | 0,0006 [−0,0043; 0,0056] |
| Nền có thêm acc_A² | 272 | 0,016137 | 0,016258 | −0,000121 [−0,000322; 0,000081] | 0,0021 [−0,0025; 0,0068] |

ΔMSE dương nghĩa là count giúp dự báo. Không thiết lập nào cho CI nằm trên 0; với score margin, thêm count còn
làm dự báo tệ đi một chút.

**Trần dự báo.** Phương sai AUROC_f nửa B là 0,0363. Riêng accuracy giải thích 56% phương sai ngoài mẫu, tức
khoảng 62% phần phương sai đáng tin cậy (độ tin cậy chia đôi 0,89). Như vậy vẫn còn khoảng một phần ba phương sai
đáng tin cậy chưa được giải thích, nhưng count không giải thích được phần đó.

## 4. Khác biệt giữa dataset (yêu cầu 3 của thầy)

| Phân tích | Lớp | ΔMSE [CI 95%] | Ghi chú |
|---|---:|---|---|
| Gộp ImageNet + Let It Wag!, có biến chỉ dataset, `rampp0.7` | 1.250 | −0,000029 [−0,000054; −0,000004] | Hệ số dataset −0,030: cùng accuracy, AUROC_f của Let It Wag! thấp hơn 0,03 |
| Gộp, count integrated | 1.254 | −0,000013 [−0,000063; 0,000034] | Hệ số dataset −0,029 |
| Fit trên ImageNet, đánh giá trên Let It Wag!, `rampp0.7` | 272 | −0,000657 [−0,000910; −0,000429] | Mô hình nền đoán cao hơn thực tế 0,039 |
| Fit trên ImageNet, đánh giá trên Let It Wag!, integrated | 276 | −0,000381 [−0,000534; −0,000236] | Đoán cao hơn thực tế 0,038 |

Quan hệ giữa accuracy và AUROC_f không chuyển nguyên từ dataset này sang dataset kia: Let It Wag! (ảnh mới,
concept hiếm, nhiều lớp chi tiết) có AUROC_f thấp hơn ở cùng accuracy. Count không bù được khác biệt này, mà còn
làm dự báo chéo dataset kém hơn.

## 5. Đối chiếu yêu cầu pilot của thầy

| Yêu cầu | Kết quả |
|---|---|
| 1. Kiểm tra dữ liệu và count đã công bố (ImageNet, Let It Wag!) | Xong cả hai. Accuracy khớp công bố (60,24% so với 60,238%; 32,904% so với 32,888%). Ghép count: ImageNet 1.000/1.000 lớp; Let It Wag! 284/290 (`rampp0.7`), lớp mâu thuẫn hoặc thiếu được liệt kê |
| 2. Đủ dự đoán đúng/sai theo nhóm tần suất để tính AUROC_f | Đủ ở cả hai. Let It Wag!: hơn 8.000 dự đoán đúng và 19.000 dự đoán sai mỗi nhóm, độ tin cậy chia đôi 0,89 |
| 3. Yếu tố gây nhiễu | **Độ khó lớp:** đưa accuracy ước lượng trên nửa riêng vào mô hình nền, thêm acc² để kiểm tra. **Estimator:** dùng cả `rampp0.7` và integrated. **Khớp checkpoint với corpus:** dùng đúng OpenCLIP LAION-400M. **Khác biệt dataset:** gộp có biến chỉ dataset và dự báo chéo dataset. Với hai checkpoint của E1 (OpenAI CLIP, SigLIP 2) không có bảng count khớp corpus, nên count chỉ là proxy |

## 6. Đề xuất

1. **Không phát triển câu hỏi hiện tại thành nghiên cứu chính.** Câu trả lời âm ở cả hai dataset, với thiết kế
   đủ mạnh (CI hẹp, support lớn, độ tin cậy cao ở Let It Wag!). Nếu đưa vào báo cáo, trình bày như kết quả âm
   có kiểm định ngoài mẫu và tái lập trên hai dataset.
2. **Hướng có thể còn đáng xem:** phần phương sai AUROC_f đáng tin cậy mà accuracy chưa giải thích (khoảng một
   phần ba ở Let It Wag!), và chênh lệch có hệ thống giữa dataset (−0,03 ở cùng accuracy). Cả hai cần biến giải
   thích khác ngoài tần suất cấp lớp, ví dụ độ khó chi tiết (fine-grained) hay khoảng cách giữa các lớp ứng viên.
3. **Với Dollar Street:** đúng như thầy lưu ý, count ở cấp lớp không thể giải thích khác biệt hình thái *bên
   trong* một lớp. E1 cho thấy lỗi ở L1 nằm chính ở những biến thể như vậy (bếp lửa, đèn dầu).

## Truy vết

- Bảng: [`analysis/01_class_table.csv`](analysis/01_class_table.csv),
  [`02_support_by_count_group.csv`](analysis/02_support_by_count_group.csv),
  [`03_incremental_value.csv`](analysis/03_incremental_value.csv),
  [`05_cross_dataset.csv`](analysis/05_cross_dataset.csv), [`summary.json`](analysis/summary.json).
- Dự đoán từng ảnh, embeddings và `run.json`: output Kaggle `ltl1603/concept-frequency-pilot-let-it-wag`
  version 1, bản sao cục bộ ở `outputs/concept-frequency/liw-v1/` (cùng `mapping.csv`, `mapping_report.json`).
- Không có sai lệch so với `config_liw.json`. Lượt chạy thử 300 ảnh chỉ dùng để kiểm tra code, không dùng
  trong phân tích.
