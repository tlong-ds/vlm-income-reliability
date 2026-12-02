# E1 · Báo cáo tổng hợp

**Độ tin cậy chọn lọc của VLM zero-shot khi chuyển từ hộ thu nhập cao (L4) sang hộ thu nhập thấp (L1) trên Dollar Street**

> **Trạng thái 02/12/2026.** Bản tổng hợp ba báo cáo thành viên, cộng thêm phân tích thu nhập liên tục
> và rà nhãn (VLM sàng lọc, người quyết định). [Bản IEEE](../../paper/e1-ieee/main.pdf) ·
> [Tài liệu bổ sung có tệp đính kèm](../../paper/e1-ieee/supplement.pdf). Số liệu E1 lấy từ lượt chạy Kaggle v4 trên snapshot
> `c9bdfa100011`, protocol Draft 2, biến thể `all` trừ khi ghi khác. Báo cáo gốc:
> [RQ1 · Tuấn](../2026-11-29__exploratory__e1-rq1/report.md) ·
> [RQ2 · Trang](../2026-12-01__exploratory__e1-rq4/analysis/report.md) (thư mục đặt tên `rq4`) ·
> [RQ3 · Hoà](../2026-11-30__exploratory__e1-rq3/report.md) ·
> [Thu nhập liên tục](../2026-12-01__exploratory__e1-income-continuous/) ·
> [Rà nhãn](../2026-12-01__exploratory__e1-label-audit/report.md) ·
> [CI có fit lại](../2026-12-02__exploratory__e1-calibration-bootstrap/report.md) ·
> [E-AURC](../2026-12-02__exploratory__e1-eaurc/report.md) ·
> pilot concept frequency: [ImageNet](../2026-12-01__exploratory__concept-frequency-pilot/report.md),
> [Let It Wag!](../2026-12-02__exploratory__concept-frequency-liw/report.md),
> [proxy trên checkpoint E1](../2026-12-02__exploratory__concept-frequency-proxy/report.md).

## Tóm tắt

Trên cùng 5.171 ảnh Dollar Street và hai checkpoint (CLIP ViT-L/14, SigLIP 2 B/16):

- **Accuracy** giảm khoảng 35–37 điểm phần trăm từ L4-test xuống L1.
- **Error ranking (RQ1).** AUROC_f của MSP thấp hơn ở L1: −0,115 với CLIP và −0,125 với SigLIP 2. CI 95% theo hộ của cả hai đều nằm dưới 0.
- **Chuyển ngưỡng (RQ2).** Ngưỡng chọn trên L4-calib cho coverage 80% chỉ giữ lại 43–46% ảnh L1. Risk trong phần giữ lại tăng từ khoảng 1% lên 16–18%.
- **Độ bền (RQ3).** Khoảng cách gộp vẫn âm sau lọc metadata, giới hạn vào 15 lớp chung và rà nhãn. Sau khi kết hợp rà nhãn với chuẩn hoá theo lớp, mỗi model còn 6 lớp. CI chứa 0 với CLIP và nằm dưới 0 với SigLIP 2.
- **Thu nhập liên tục.** Tương tác confidence × log2(thu nhập) dương ở cả hai mô hình: +0,163 [0,106; 0,225] với CLIP
  và +0,153 [0,091; 0,218] với SigLIP 2. Khi thu nhập tăng gấp đôi, độ dốc giữa MSP chuẩn hoá và log-odds dự đoán đúng tăng theo các hệ số này.
- **Nhãn.** Hai VLM sàng lọc 1.101 ảnh, người quyết định cả 326 ảnh bị gắn cờ. Người loại 22% ảnh L1 so với 3%
  ảnh L4-test. Sau rà nhãn, khoảng cách AUROC_f vẫn là −0,104 [−0,154; −0,054] (CLIP) và
  −0,141 [−0,193; −0,089] (SigLIP 2).
- **Phạm vi.** Kết quả là thăm dò. Draft 2 kế thừa ngưỡng thu nhập, nguồn ảnh và class map từ Gate A, vốn đã bao gồm cả 38 hộ L1.
- **Hướng sau môn (concept frequency).** Pilot trên ImageNet và Let It Wag! chưa cho thấy giá trị dự báo tăng thêm của count LAION-400M ngoài accuracy theo lớp trong các thiết lập đã thử. Chưa nên phát triển câu hỏi này thành nghiên cứu chính (mục 9).

## 1. Câu hỏi nghiên cứu

Theo [đề cương v3](../../docs/proposal/v3.md):

- **RQ1 · Error ranking.** AUROC_f của confidence trên hộ L1 có thấp hơn L4 không? Chênh lệch còn
  lại bao nhiêu sau rà nhãn, kiểm soát lớp và suy luận theo cụm hộ? Kết quả có nhất quán giữa các
  checkpoint không?
- **RQ2 · Chuyển ngưỡng.** Ngưỡng abstention chọn ở L4 có giữ được risk và coverage trên L1 không?
- **RQ3 · Độ bền.** Ước lượng thay đổi bao nhiêu sau lọc nhãn và kiểm soát thành phần lớp?
  Khoảng tin cậy cho phép kết luận tới đâu?

## 2. Dữ liệu và protocol

| Thành phần | Thiết lập |
|---|---|
| Dữ liệu | Dollar Street `images_v2.csv` (sha256 `8ad3e162…`), ảnh gốc từ HF `iamshnoo/dollarstreet` @ `57026cad` |
| Lớp | 19 topic ánh xạ vào 17 lớp theo class map của Gate A ([CHANGELOG](../../protocol/CHANGELOG.md)). Rà lại ngày 02/12: 18 ánh xạ đúng, `boat` không có ảnh L1/L4-test ([báo cáo rà nhãn](../2026-12-01__exploratory__e1-label-audit/report.md), mục 5) |
| Mức thu nhập | Mức tiêu dùng ước tính theo tháng trên một người trưởng thành tương đương, tính bằng USD điều chỉnh theo sức mua. Các mốc 60 / 240 / 960 chia L1–L4, với L4 ≥ 960. [Dollar Street, §4.2](https://proceedings.neurips.cc/paper_files/paper/2022/file/5474d9d43c0519aa176276ff2c1ca528-Paper-Datasets_and_Benchmarks.pdf#page=5) |
| Vai trò L4 | Chia theo hộ thành dev (fit nhiệt độ), calib (chọn ngưỡng), test (so sánh), phân tầng theo vùng, seed 20261124 |
| Cohort | 5.210 ID / 396 hộ → **5.171 ảnh** sau xử lý trùng nội dung (bỏ 12 bản sao cùng hộ cùng nhãn và 27 ID thuộc 13 nhóm xung đột nhãn) |
| Mô hình | `openai/clip-vit-large-patch14` @ `32bd6428`; `google/siglip2-base-patch16-224` @ `75de2d55` |
| Prompts | Ensemble ba template tiếng Anh: "a photo of a {label}.", "a picture of a {label}.", "an image of a {label}." |
| Score | MSP = max softmax(logits / T), T fit trên L4-dev: 1,0 (CLIP) và 0,75 (SigLIP 2) |
| Ngưỡng | Coverage mục tiêu 80% trên L4-calib, riêng cho từng checkpoint |
| Suy luận | Chênh lệch L1 − L4-test, CI 95% bootstrap 2.000 lượt theo hộ, seed 0. CI có điều kiện trên T và ngưỡng đã fit |

### Thành phần dữ liệu ở hai nhóm so sánh chính

| Nhóm | Ảnh | Hộ | Nước | Lớp | Ảnh trước xử lý trùng | Cờ `multi_topic` | Sai (CLIP / SigLIP 2) |
|---|---:|---:|---:|---:|---:|---:|---:|
| L1 | 415 | 38 | 15 | 15 | 415 | 3 | 179 / 185 |
| L4-test | 678 | 48 | 23 | 16 | 686 | 10 | 53 / 54 |

L2 có 31 nước, L3 có 37, L4-dev có 23 và L4-calib có 27. Hai nước có hộ ở cả L1 và L4-test là
Ấn Độ (3 hộ / 38 ảnh so với 8 hộ / 113 ảnh) và Tanzania (1 hộ mỗi nhóm). Support này chỉ đủ để mô tả.
Xem [thành phần từng lớp theo nhóm](../2026-11-30__exploratory__e1-rq3/analysis/06_class_support_long.csv)
và [CI theo từng nhóm](../../outputs/e1-audit/human/analysis/summary.csv).

L1 không mất ảnh nào khi xử lý trùng. Lớp `car` chỉ xuất hiện ở L4-test. Chi tiết cho L2, L3,
L4-dev và L4-calib nằm trong báo cáo RQ3, mục 2.2–2.3.

## 3. RQ1 · Accuracy và error ranking

| Mô hình | Chỉ số | L4-test | L1 | L1 − L4-test | CI 95% |
|---|---|---:|---:|---:|---:|
| CLIP ViT-L/14 | Accuracy | 92,2% | 56,9% | −35,3 điểm % | [−40,2; −30,3] |
| CLIP ViT-L/14 | AUROC_f | 0,940 | 0,825 | −0,115 | [−0,161; −0,073] |
| SigLIP 2 B/16 | Accuracy | 92,0% | 55,4% | −36,6 điểm % | [−41,5; −31,6] |
| SigLIP 2 B/16 | AUROC_f | 0,915 | 0,791 | −0,125 | [−0,173; −0,071] |

L4-test: 678 ảnh, 48 hộ, 625 đúng / 53 sai (CLIP) và 624 / 54 (SigLIP 2). L1: 415 ảnh, 38 hộ,
236 / 179 (CLIP) và 230 / 185 (SigLIP 2). Mọi chênh lệch có 2.000/2.000 lượt bootstrap hợp lệ.

**Diễn giải.** Accuracy và error ranking là hai phép đo riêng. Accuracy giảm mạnh ở L1. Ngoài ra,
MSP phân biệt dự đoán đúng với sai kém hơn ở L1: một dự đoán đúng có confidence cao hơn một dự
đoán sai với xác suất khoảng 0,79–0,83 ở L1, so với 0,92–0,94 ở L4-test. Cả hai CI loại 0 và không
chứa các giá trị gần 0, nên dữ liệu cho thấy **suy giảm error ranking** trên tập hộ đã khảo sát.
Hai checkpoint dùng chung ảnh và hộ. Kiểm tra bỏ lần lượt một hộ ở L1 hoặc L4-test giữ chênh lệch AUROC_f
trong khoảng −0,120 đến −0,107 (CLIP) và −0,137 đến −0,114 (SigLIP 2), với nhiệt độ đã fit giữ nguyên.

**AUGRC và các score khác** (biến thể `all`, gộp lớp; số từ `gaps.csv` của lượt phân tích chung):

| Score | ΔAUROC_f CLIP | ΔAUROC_f SigLIP 2 | ΔAUGRC CLIP | ΔAUGRC SigLIP 2 |
|---|---|---|---|---|
| MSP (chính) | −0,115 [−0,161; −0,073] | −0,125 [−0,173; −0,071] | +0,129 [0,105; 0,152] | +0,142 [0,118; 0,164] |
| Entropy | −0,102 [−0,150; −0,059] | −0,131 [−0,182; −0,074] | +0,127 [0,104; 0,150] | +0,143 [0,119; 0,165] |
| Margin (cosine top-1 − top-2) | −0,126 [−0,172; −0,083] | −0,118 [−0,167; −0,064] | +0,131 [0,108; 0,155] | +0,142 [0,118; 0,165] |
| PID (nghịch đảo bất đồng giữa template) | −0,091 [−0,145; −0,041] | −0,107 [−0,168; −0,040] | +0,135 [0,111; 0,158] | +0,146 [0,120; 0,169] |
| Agreement (tỷ lệ template trùng ensemble) | −0,030 [−0,100; 0,035] | −0,028 [−0,089; 0,027] | +0,165 [0,138; 0,191] | +0,174 [0,151; 0,197] |

AUGRC của MSP: 0,007 → 0,136 (CLIP) và 0,009 → 0,151 (SigLIP 2) từ L4-test sang L1. Với agreement, CI chứa 0 nên **chưa đủ bằng chứng** để nói có hay không có khoảng
cách; score này chỉ có bốn giá trị (ba template) và xếp lỗi kém ở mọi nhóm (AUROC_f 0,56–0,61, kể cả ở L4).

## 4. RQ2 · Chuyển ngưỡng abstention

Ngưỡng MSP chọn trên L4-calib cho coverage mục tiêu 80%: **0,8473** (CLIP) và **0,9215** (SigLIP 2).

| Mô hình | Coverage L4-test → L1 | Δ coverage [CI 95%] | Risk L4-test → L1 | Δ risk [CI 95%] |
|---|---|---:|---|---:|
| CLIP ViT-L/14 | 0,798 → 0,460 | −0,338 [−0,396; −0,275] | 0,011 → 0,157 | +0,146 [0,094; 0,198] |
| SigLIP 2 B/16 | 0,796 → 0,434 | −0,363 [−0,413; −0,307] | 0,015 → 0,178 | +0,163 [0,107; 0,217] |

Risk tại coverage tương đương (coverage thực đạt lệch tối đa 0,001):

| Mô hình | Coverage | Risk L4-test | Risk L1 |
|---|---:|---:|---:|
| CLIP ViT-L/14 | 0,5 / 0,7 / 0,9 | 0,000 / 0,004 / 0,028 | 0,179 / 0,293 / 0,399 |
| SigLIP 2 B/16 | 0,5 / 0,7 / 0,9 | 0,003 / 0,002 / 0,041 | 0,213 / 0,334 / 0,402 |

![Risk theo coverage, MSP, all/pooled](../2026-12-01__exploratory__e1-rq4/analysis/risk_coverage_grid.png)

**Diễn giải.** Ở cùng ngưỡng nguồn, coverage trên L1 giảm gần một nửa và tỷ lệ sai trong số dự đoán
giữ lại cao hơn khoảng 12–14 lần. Tỷ lệ sai nền tăng từ khoảng 8% lên 43–45%. AUROC_f giảm là bằng chứng
riêng về xếp hạng lỗi. Ở coverage khoảng 50%, risk của L1 là 18–21% và của L4-test gần 0.

**Đủ ba ngưỡng đã chốt trong protocol, áp cho mọi mức thu nhập** (risk, coverage trong ngoặc; biến thể `all`, MSP):

| Quy tắc (ngưỡng) | L4-test | L3 | L2 | L1 |
|---|---|---|---|---|
| CLIP · coverage 80% (0,847) | 0,011 (0,80) | 0,026 (0,67) | 0,083 (0,56) | 0,157 (0,46) |
| CLIP · coverage 50% (0,987) | 0,000 (0,50) | 0,000 (0,29) | 0,009 (0,18) | 0,015 (0,16) |
| CLIP · risk 20% (0,316) | 0,076 (0,99) | 0,144 (0,99) | 0,256 (0,98) | 0,419 (0,95) |
| SigLIP 2 · coverage 80% (0,922) | 0,015 (0,80) | 0,026 (0,70) | 0,074 (0,57) | 0,178 (0,43) |
| SigLIP 2 · coverage 50% (0,997) | 0,003 (0,49) | 0,006 (0,36) | 0,031 (0,24) | 0,039 (0,18) |
| SigLIP 2 · risk 20% (0,305) | 0,080 (1,00) | 0,134 (1,00) | 0,251 (0,98) | 0,437 (0,98) |

- Ngưỡng chặt (coverage 50%) giữ risk L1 ở 1,5–3,9% nhưng chỉ trả lời 16–18% ảnh L1.
- Quy tắc chọn ngưỡng với risk thực nghiệm ≤ 20% trên L4-calib giữ 95–98% ảnh L1, với risk quan sát 42–44%.
- Risk tại ngưỡng chính tăng đều qua từng bậc thu nhập ở cả hai mô hình.
- **Phân rã mô tả với E-AURC.** Phần tăng của E-AURC bằng 40% [34%; 46%] tổng mức tăng AURC với CLIP và
  45% [37%; 52%] với SigLIP 2. Phần còn lại là mức tăng của AURC dưới thứ tự hoàn hảo. E-AURC thay đổi theo
  cả tỷ lệ lỗi và chất lượng xếp hạng
  ([báo cáo](../2026-12-02__exploratory__e1-eaurc/report.md)).
- Gộp cả 3.805 ảnh đánh giá (L1–L3 và L4-test), ngưỡng chính giữ 63–65% ảnh với risk chỉ 4,9% (CLIP) và 4,8% (SigLIP 2):
  con số gộp che mất mức 16–18% ở L1, nên phải báo risk theo từng nhóm.

**Lỗi theo lớp ở L1** (biến thể `all`): CLIP đúng 7% `light_fixture`, 11% `plate_of_food`, 18% `spices`, 23%
`light_switch`, 34% `stove`. Mọi ảnh `stove` CLIP đoán sai đều thành `cooking_pot` (23 ảnh); `light_fixture` hay bị
đoán thành `stove` (18), `plate_of_food` thành `cooking_pot` (14). Lỗi với MSP ≥ 0,9: L1 có 21 (CLIP) và 39 (SigLIP 2)
trên 415 ảnh, L4-test có 3 và 11 trên 678 ảnh, tức gấp khoảng 6–11 lần tính trên mỗi ảnh.

## 5. RQ3 · Độ bền theo lọc nhãn và thành phần lớp

Chênh lệch AUROC_f L1 − L4-test, MSP:

| Thiết lập | CLIP ViT-L/14 | SigLIP 2 B/16 |
|---|---:|---:|
| `all` / pooled | −0,115 [−0,161; −0,073] | −0,125 [−0,173; −0,071] |
| Lọc metadata / pooled | −0,122 [−0,169; −0,079] | −0,146 [−0,192; −0,098] |
| Lọc metadata / 15 lớp chung | −0,120 [−0,167; −0,077] | −0,142 [−0,189; −0,094] |
| Lọc metadata / chuẩn hoá theo lớp | −0,146 [−0,270; −0,055], 8 lớp | −0,235 [−0,356; −0,130], 7 lớp |
| Lọc metadata + rà nhãn (người quyết định) / pooled | −0,104 [−0,154; −0,054] | −0,141 [−0,193; −0,089] |
| Lọc metadata + rà nhãn / chuẩn hoá theo lớp | −0,115 [−0,252; +0,001], 6 lớp | −0,193 [−0,346; −0,063], 6 lớp |
| `all` / pooled, bỏ lớp `light_fixture` (hậu kiểm) | −0,113 [−0,157; −0,069] | −0,108 [−0,164; −0,051] |
| `all` / pooled, prompt "light source" (hậu kiểm) | −0,110 [−0,157; −0,067] | −0,108 [−0,153; −0,057] |

- **Lọc theo metadata** (cờ `multi_topic`) loại 71 ảnh (1,4%), trong đó L1 chỉ mất 3 ảnh. Ảnh bị loại
  ở L4-test có tỷ lệ sai cao, nên AUROC_f của L4-test tăng và khoảng cách rộng thêm 0,008 (CLIP),
  0,021 (SigLIP 2). Hướng và mức ý nghĩa không đổi.
- **Thành phần lớp.** Giới hạn vào lớp chung làm khoảng cách đổi dưới 0,004. Chuẩn hoá lấy trung bình
  AUROC_f trong lớp với trọng số theo số ảnh gộp hai nhóm, trên lớp có ít nhất hai dự đoán đúng và hai sai
  ở mỗi nhóm. Sau rà nhãn, CI của CLIP còn tương thích với khoảng cách gần 0 lẫn suy giảm lớn. CI của
  SigLIP 2 vẫn âm trên các lớp đủ support. Khi một lớp mất hết dự đoán đúng hoặc sai trong một lượt
  bootstrap, trọng số được chuẩn hoá lại trên các lớp còn lại. Hai nhóm có tập lớp khác nhau ở 739/2.000
  lượt của CLIP và 723/2.000 lượt của SigLIP 2. Đây là phân tích độ nhạy trên support hẹp.
- **Lỗi ở L1 tập trung vào vài lớp.** Bốn lớp nhiều lỗi nhất chiếm 64% lỗi L1 của CLIP (`light_fixture`,
  `spices`, `stove`, `plate_of_food`) và 59% của SigLIP 2. Lỗi trải trên nhiều hộ, ví dụ 34/35 hộ L1
  có ảnh `light_fixture` bị CLIP dự đoán sai.
- **Theo mức thu nhập**, khoảng cách nhỏ dần từ L1 tới L3 (SigLIP 2 sau lọc: −0,146 / −0,104 / −0,040).
  Với CLIP, L1 và L2 ngang nhau (−0,122). Kết luận cho SigLIP 2 ở L3 phụ thuộc bước lọc vì CI của
  biến thể `all` chứa 0.
- **Bỏ lần lượt từng lớp** (hậu kiểm): khoảng cách nằm trong [−0,150; −0,083] với CLIP và [−0,167; −0,094]
  với SigLIP 2, mọi CI đều loại 0.
- **Thu nhập liên tục.** Trên 299 hộ đánh giá, hệ số tương tác MSP chuẩn hoá × log2(thu nhập) là
  +0,163 [0,106; 0,225] (CLIP) và +0,153 [0,091; 0,218] (SigLIP 2). Phân tích thăm dò trên toàn bộ 396 hộ
  với cosine margin cũng cho hệ số dương (+0,321 và +0,273). AUROC_f theo năm nhóm thu nhập có xu hướng
  tăng và có dao động giữa các nhóm liền kề. [Chi tiết](../2026-12-01__exploratory__e1-income-continuous/report.md)

Phụ lục RQ3 tính lại AUROC_f từ embeddings với `softmax(logits / T)`: cả 16 giá trị của hai mô hình
khớp `gaps.csv` tới 4 chữ số.

## 6. Rà nhãn: sàng lọc kép và phân xử

Chi tiết: [báo cáo rà nhãn](../2026-12-01__exploratory__e1-label-audit/report.md). Kết quả **không** được ghi vào
`protocol/dollarstreet/label_audit.csv`; biến thể `audited` trong báo cáo của các thành viên vẫn chỉ là lọc metadata.

- **Sàng lọc:** Qwen2.5-VL-7B và InternVL3-8B, khác họ với CLIP và SigLIP, chấm cả 1.101 ảnh L1 và L4-test theo
  rubric 5 cờ. Hai mô hình thấy ảnh, nhãn ứng viên và topic gốc; không thấy nhóm thu nhập hay dự đoán của E1.
- **Quyết định:** Long xem toàn bộ 326 ảnh bị ít nhất một mô hình gắn cờ (218 L1, 108 L4-test) trên trang chấm
  offline. Trang không hiện nhóm hay cờ của mô hình, thứ tự đã xáo, tên lớp có kèm định nghĩa theo topic. Cờ của
  người là quyết định cuối. 773 ảnh mà cả hai mô hình chấm `ok` được giữ nguyên.
- **Kết quả:** loại 91/415 ảnh L1 (22%) và 20/678 ảnh L4-test (3%). Người bác 215/326 cờ của mô hình, phần lớn
  vì mô hình chấm theo tên lớp, ví dụ đèn dầu dưới nhãn "light fixture".
- **Độ nhất quán:** 21 ảnh trùng với mẫu 60 ảnh chấm trước đó; hai lần chấm khớp 16/21. Trong mẫu 60 ảnh, người
  gắn cờ 2/12 ảnh L1 và 0/27 ảnh L4-test trong số ảnh cả hai mô hình đều cho qua.
- **Độ nhạy với nhãn.** Các ảnh bị loại sau phân xử chiếm 40% / 36% lỗi L1 của CLIP / SigLIP 2. Trong số
  đó, 4 và 6 lỗi có MSP ≥ 0,9, so với 17 và 33 trên ảnh L1 còn lại. Khi áp cả lọc metadata và audit,
  còn 323 ảnh L1 và 648 ảnh L4-test. Khoảng cách accuracy thu hẹp trong khi khoảng cách ranking gộp vẫn âm.
  So sánh này phụ thuộc vào các ảnh quy trình audit phát hiện và loại.
- **Ảnh hưởng:** ΔAUROC_f −0,104 [−0,154; −0,054] (CLIP) và −0,141 [−0,193; −0,089] (SigLIP 2), so với −0,122
  và −0,146 khi chỉ lọc metadata. ΔAccuracy còn −0,270 và −0,307. Risk tại ngưỡng L4-calib vẫn tăng
  +0,120 [0,070; 0,170] và +0,151 [0,094; 0,206] trong phân tích fit lại sau lọc metadata. Khi giữ
  nguyên nhiệt độ và ngưỡng gốc, chênh lệch risk sau audit vẫn là +12,6 [7,2; 18,1] và +14,5 [9,0; 19,8]
  điểm phần trăm. [Kết quả giữ ngưỡng](../../paper/e1-ieee/supplement_checks.json)
- **Lớp "light fixture":** prompt bằng tên topic "light source" giữ khoảng cách ở −0,110 và −0,108 (CI dưới 0),
  nhưng làm accuracy L4-test giảm 3 và 7 điểm vì đèn trần bị đoán thành "light switch".

## 7. Hạn chế

1. **Thiết kế quan sát.** Quốc gia, khu vực và phong cách chụp thay đổi theo thu nhập. Ấn Độ và Tanzania là
   hai nước có hộ ở cả L1 và L4-test, với support thấp ở hai nhóm. Khoảng cách mô tả các nhóm thu nhập đã khảo sát.
2. **Bất định của bước fit (đã kiểm tra).** CI chính giữ nhiệt độ và ngưỡng cố định. Khi fit lại cả hai trong mỗi lượt
   bootstrap, CI các so sánh chính rộng thêm tối đa 17% và không kết luận nào đổi
   ([báo cáo](../2026-12-02__exploratory__e1-calibration-bootstrap/report.md)).
3. **Ít hộ.** L1 chỉ có 38 hộ, nên CI của AUROC_f vào khoảng ±0,05.
4. **Phạm vi hẹp.** Hai checkpoint, một bộ prompt tiếng Anh; các score đều tính hậu kiểm từ cùng logits zero-shot.
5. **Nhãn.** Nhãn là topic Dollar Street ánh xạ sang 17 lớp; một class map thiết kế cho hộ thu nhập thấp có thể
   làm ước lượng thay đổi.
6. **Nguồn gốc thiết kế.** Ngưỡng thu nhập, nguồn ảnh và class map lấy từ pilot Gate A trên cùng tập ảnh;
   protocol Draft 2 chưa freeze. Kết quả vì vậy là thăm dò.

## 8. Tái lập và truy vết

- **Lượt chạy gốc:** Kaggle v4, embeddings và bảng phân tích trên Drive
  `vlm-data/results/e1/c9bdfa100011/kaggle-v4/` (đường dẫn chi tiết trong báo cáo RQ1, mục Truy vết).
- **Tái lập trên CPU:**
  - Tuấn (29/11, commit `722d8b1`): khớp mọi số chính trong ngưỡng `1e-10`, lệch tối đa 1,9e-4 ở một cận CI phụ.
  - Long (01/12, commit `c1c8dae`): chạy lại `vlm-probe analyze` từ embeddings trên Drive, khớp 1.080/1.080 dòng `gaps.csv`. Mất khoảng 1 phút trên M1 Pro.
  - Long (02/12): chạy lại đúng phép kiểm tra của Tuấn bằng `e1_cpu_verify.py`. Kết quả trùng khớp: 246 ô lệch quá
    `1e-10`, lớn nhất 0,0001896, không ô nào thuộc so sánh chính L1–L4. Kết quả lưu trên Drive tại
    `vlm-data/results/e1/c9bdfa100011/kaggle-v4/cpu-verification/`.
- **Script bảng và hình:** `experiments/e1_core/workflows/e1_abstention_threshold_transfer.py` (RQ2),
  `experiments/e1_core/workflows/sensitivity_analysis.py` (RQ3).

## 9. Hướng sau môn: pilot concept frequency

Thầy đề nghị làm pilot khả thi trước khi chọn concept frequency làm hướng nghiên cứu chính sau môn. Câu hỏi:
**tần suất một concept xuất hiện trong dữ liệu pretraining có giúp dự báo AUROC_f trong lớp khi đã biết
accuracy của lớp đó không?** Bản IEEE tóm tắt kết quả. Phần S3 của [tài liệu bổ sung](../../paper/e1-ieee/supplement.pdf)
trình bày dữ liệu, bảng kết quả và các phân tích độ nhạy của pilot.

**Thiết kế.** Dùng đúng checkpoint mà Udandarao et al. đã đếm concept: OpenCLIP ViT-B/32 huấn luyện trên
LAION-400M. Với hai checkpoint E1, nhóm dùng count LAION-400M làm proxy trong phân tích độ nhạy.
Với mỗi lớp, ảnh được chia đôi: một nửa để ước lượng accuracy, nửa còn lại để tính AUROC_f. Sau đó so sánh, ngoài
mẫu (CV 10-fold theo lớp), mô hình chỉ dùng accuracy với mô hình thêm `log1p(count)`. Cấu hình của mỗi dataset được
chốt trước khi chạy inference.

| Yêu cầu của thầy | ImageNet-1k val (50 ảnh/lớp) | Let It Wag! (450 ảnh/lớp) |
|---|---|---|
| 1. Dữ liệu và count đã công bố | Tái lập accuracy 60,24% (công bố 60,238%); count ghép 1.000/1.000 lớp | Tái lập 32,904% (công bố 32,888%); count ghép 284/290 lớp, 6 lớp mâu thuẫn hoặc thiếu được loại |
| 2. Đủ dự đoán đúng/sai theo nhóm tần suất | Đúng 7.090–8.140, sai 4.360–5.610 mỗi nhóm. Dùng được 978 lớp, tương quan AUROC_f giữa hai nửa ảnh 0,61 | Đúng 8.267–12.028, sai 19.922–23.874 mỗi nhóm. Dùng được 272 lớp, tương quan 0,89 |
| 3. Yếu tố gây nhiễu | Accuracy trên nửa ảnh riêng đại diện một phần cho độ khó lớp. Kiểm tra thêm acc², đổi estimator, dùng checkpoint khớp corpus | Cùng các kiểm tra và thêm so sánh theo dataset. Ở mức accuracy tương đương, AUROC_f thấp hơn ImageNet khoảng 0,03 |
| **Giá trị dự báo thêm của count** | ΔMSE −0,000007 [−0,000075; 0,000056] | ΔMSE −0,000132 [−0,000319; 0,000061] |

**Đọc kết quả.**
- CI của hai phân tích chính đều chứa 0 và chưa có cấu hình độ nhạy nào cho thấy giá trị dự báo tăng thêm.
  Trong lượt dự báo từ ImageNet sang Let It Wag!, thêm count làm tăng sai số dự báo.
- Mô hình nền dùng accuracy giải thích 56% phương sai ngoài mẫu ở Let It Wag!. Kết quả pilot chỉ đánh giá
  phần cải thiện khi thêm `log1p(count)` vào mô hình đã dùng.
- **Liên hệ với E1.** Lỗi ở L1 nằm *bên trong* lớp: bếp là đống lửa có nồi đặt lên, nguồn sáng là đèn dầu. Count ở cấp
  lớp không phân biệt được các biến thể hình thái này, đúng như thầy lưu ý khi nói Dollar Street chỉ nên là case study.

**Kiểm tra trên chính hai checkpoint của E1** ([báo cáo proxy](../2026-12-02__exploratory__concept-frequency-proxy/report.md)).
Dữ liệu huấn luyện của OpenAI CLIP (WIT) và SigLIP 2 (WebLI) không công khai, nên count LAION-400M chỉ dùng được
như proxy. Kết quả giữ nguyên: không có CI nào nằm trên 0 (ImageNet: CLIP −0,000077 [−0,000115; −0,000038],
SigLIP 2 −0,000002 [−0,000140; 0,000142]; Let It Wag!: CLIP −0,000067 [−0,000141; −0,000001], SigLIP 2
+0,000106 [−0,000328; 0,000496]). SigLIP 2 cần chuẩn hoá chữ theo mã chính thức của SigLIP (chữ thường, bỏ `_`
và dấu câu); thiếu bước này, accuracy trên Let It Wag! chỉ còn 15%.

**Quyết định.** Dữ liệu đủ để chạy pilot. Bằng chứng hiện tại chưa cho thấy giá trị dự báo tăng thêm của count
trong các thiết lập đã thử, nên chưa ưu tiên phát triển câu hỏi này thành nghiên cứu chính.

## 10. Kết luận

Trên cohort Dollar Street đã khảo sát, cả hai VLM zero-shot có accuracy và AUROC_f thấp hơn ở L1 so với L4-test.
Ngưỡng chọn ở L4-calib cho coverage thấp hơn và selective risk cao hơn ở L1. Khoảng cách ranking gộp vẫn âm
sau lọc metadata và rà nhãn (−0,104 và −0,141). Khi đồng thời rà nhãn và chuẩn hoá theo lớp, bằng chứng cho
CLIP chưa đủ rõ, còn SigLIP 2 giữ chênh lệch âm trên sáu lớp đủ support. Các kết quả là thăm dò và dựa trên
cùng các hộ đã khảo sát. Kiểm chứng rộng hơn cần dữ liệu hộ mới và độ chồng lấp địa lý tốt hơn.
