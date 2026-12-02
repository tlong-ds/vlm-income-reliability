# E1 · Báo cáo tổng hợp (bản nháp)

**Độ tin cậy chọn lọc của VLM zero-shot khi chuyển từ hộ thu nhập cao (L4) sang hộ thu nhập thấp (L1) trên Dollar Street**

> **Trạng thái 02/12/2026.** Bản tổng hợp ba báo cáo thành viên, cộng thêm phân tích thu nhập liên tục
> và rà nhãn (VLM sàng lọc, người quyết định). Bài IEEE 5 trang: `paper/e1-ieee/main.pdf`. Mọi số liệu dưới đây lấy từ lượt chạy Kaggle v4 trên snapshot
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
- **Độ bền (RQ3).** Khoảng cách AUROC_f giữ hướng và CI loại 0 sau lọc theo metadata, khi giới hạn vào 15 lớp chung và khi chuẩn hoá theo lớp. Chuẩn hoá theo lớp chỉ còn 7–8 lớp nên kém chắc chắn.
- **Thu nhập liên tục.** Tương tác confidence × log2(thu nhập) dương ở cả hai mô hình: +0,163 [0,106; 0,225] với CLIP
  và +0,153 [0,091; 0,218] với SigLIP 2. Thu nhập càng cao, confidence càng phân biệt tốt đúng với sai.
- **Nhãn.** Hai VLM sàng lọc 1.101 ảnh, người quyết định cả 326 ảnh bị gắn cờ. Người loại 22% ảnh L1 so với 3%
  ảnh L4-test. Sau rà nhãn, khoảng cách AUROC_f vẫn là −0,104 [−0,154; −0,054] (CLIP) và
  −0,141 [−0,193; −0,089] (SigLIP 2).
- **Phạm vi.** Kết quả là thăm dò. Ngưỡng thu nhập, nguồn ảnh và class map lấy từ pilot Gate A trên cùng tập ảnh.
- **Hướng sau môn (concept frequency).** Pilot trên ImageNet và Let It Wag! đều cho kết quả âm: tần suất concept
  trong pretraining không giúp dự báo AUROC_f trong lớp khi đã biết accuracy theo lớp. Chưa nên phát triển câu
  hỏi này thành nghiên cứu chính (mục 9).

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
| Mức thu nhập | Ngưỡng Gapminder cố định 60 / 240 / 960 USD/tháng theo hộ → L1–L4 |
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

Số nước ở các nhóm khác: L2 31, L3 37, L4-dev 23, L4-calib 27. **So sánh trong cùng nước:** chỉ Ấn Độ có hộ ở cả L1
và L4-test (3 hộ / 38 ảnh so với 8 hộ / 113 ảnh); Tanzania có 1 hộ mỗi bên. Không đủ để ước lượng trong cùng nước,
nên đây chỉ là mô tả, đúng như proposal v3 mục 6.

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
Hai checkpoint dùng chung ảnh và hộ, nên sự nhất quán giữa chúng không phải hai lần lặp độc lập.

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

**Diễn giải.** Ở cùng ngưỡng nguồn, mô hình tự bỏ qua nhiều ảnh L1 hơn: coverage giảm khoảng một
nửa. Dù vậy, risk trong phần giữ lại vẫn tăng hơn 10 lần. Đề cương hỏi riêng trường hợp ngưỡng
thất bại trong khi error ranking không suy giảm. Đó không phải tình huống quan sát được ở đây:
risk tăng **đi cùng** AUROC_f giảm (RQ1) và tỷ lệ sai nền cao hơn nhiều (43–45% so với 8%). Thiết kế
hiện tại không tách được phần đóng góp của từng yếu tố. Ngay cả ở coverage 50%, risk của L1 vẫn ở
mức 18–21%, trong khi L4-test gần 0.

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
- Ngưỡng hứa risk ≤ 20% gần như giữ mọi ảnh; ở L1 risk thực là 42–44%, gấp đôi mức hứa.
- Risk tại ngưỡng chính tăng đều qua từng bậc thu nhập ở cả hai mô hình.
- **Tách phần do accuracy và phần do xếp hạng (E-AURC):** trong mức tăng AURC từ L4-test sang L1, phần do xếp hạng
  kém hơn chiếm 40% [34%; 46%] với CLIP và 45% [37%; 52%] với SigLIP 2; phần còn lại do accuracy thấp hơn. Đây là
  phép tách mô tả, vì E-AURC cũng tăng theo số lỗi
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
| `all` / pooled, bỏ lớp `light_fixture` (hậu kiểm) | −0,113 [−0,157; −0,069] | −0,108 [−0,164; −0,051] |
| `all` / pooled, prompt "light source" (hậu kiểm) | −0,110 [−0,157; −0,067] | −0,108 [−0,153; −0,057] |

- **Lọc theo metadata** (cờ `multi_topic`) loại 71 ảnh (1,4%), trong đó L1 chỉ mất 3 ảnh. Ảnh bị loại
  ở L4-test có tỷ lệ sai cao, nên AUROC_f của L4-test tăng và khoảng cách rộng thêm 0,008 (CLIP),
  0,021 (SigLIP 2). Hướng và mức ý nghĩa không đổi.
- **Thành phần lớp** không giải thích được khoảng cách: giới hạn vào lớp chung chỉ đổi khoảng cách
  tối đa 0,003. Chuẩn hoá theo lớp giữ hướng âm nhưng CI rộng gấp đôi vì ít lớp đủ cả dự đoán đúng
  lẫn sai ở hai nhóm.
- **Lỗi ở L1 tập trung vào vài lớp.** Bốn lớp nhiều lỗi nhất chiếm 64% lỗi L1 của CLIP (`light_fixture`,
  `spices`, `stove`, `plate_of_food`) và 59% của SigLIP 2. Lỗi trải trên nhiều hộ, ví dụ 34/35 hộ L1
  có ảnh `light_fixture` bị CLIP dự đoán sai.
- **Theo mức thu nhập**, khoảng cách nhỏ dần từ L1 tới L3 (SigLIP 2 sau lọc: −0,146 / −0,104 / −0,040).
  Với CLIP, L1 và L2 ngang nhau (−0,122). Kết luận cho SigLIP 2 ở L3 phụ thuộc bước lọc vì CI của
  biến thể `all` chứa 0.
- **Bỏ lần lượt từng lớp** (hậu kiểm): khoảng cách nằm trong [−0,150; −0,083] với CLIP và [−0,167; −0,094]
  với SigLIP 2, mọi CI đều loại 0.
- **Thu nhập liên tục** (299 hộ đánh giá, hồi quy logistic có hiệu ứng cố định theo lớp): tương tác
  confidence × log2(thu nhập) bằng +0,163 [0,106; 0,225] (CLIP) và +0,153 [0,091; 0,218] (SigLIP 2). Mỗi lần thu
  nhập tăng gấp đôi, log-odds dự đoán đúng tăng 0,43. Chi tiết: `reports/2026-12-01__exploratory__e1-income-continuous/`.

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
- **Vai trò:** kiểm tra giải thích "khoảng cách do nhãn sai". Ảnh bị loại chiếm 40% / 36% lỗi L1 của CLIP / SigLIP 2,
  nhưng chủ yếu là lỗi ít tự tin (4 và 6 lỗi có MSP ≥ 0,9, so với 17 và 33 trên ảnh L1 còn lại). Nhãn sai giải
  thích một phần khoảng cách accuracy, không giải thích khoảng cách error ranking.
- **Ảnh hưởng:** ΔAUROC_f −0,104 [−0,154; −0,054] (CLIP) và −0,141 [−0,193; −0,089] (SigLIP 2), so với −0,122
  và −0,146 khi chỉ lọc metadata. ΔAccuracy còn −0,270 và −0,307. Risk tại ngưỡng L4-calib vẫn tăng
  +0,120 [0,070; 0,170] và +0,151 [0,094; 0,206].
- **Lớp "light fixture":** prompt bằng tên topic "light source" giữ khoảng cách ở −0,110 và −0,108 (CI dưới 0),
  nhưng làm accuracy L4-test giảm 3 và 7 điểm vì đèn trần bị đoán thành "light switch".

## 7. Hạn chế

1. **Thiết kế quan sát.** Thu nhập lẫn với quốc gia, khu vực và phong cách chụp; chỉ Ấn Độ có hộ ở cả L1 và
   L4-test (3 và 8 hộ), không đủ để so sánh trong cùng nước. Khoảng cách mô tả các nhóm thu nhập, không phải tác động của bản thân thu nhập.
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
**tần suất một concept xuất hiện trong dữ liệu pretraining có giúp dự báo khả năng confidence phân biệt đúng–sai
(AUROC_f trong lớp) khi đã biết accuracy của lớp đó không?** Phần này không thuộc bài nộp E1.

**Thiết kế.** Dùng đúng checkpoint mà Udandarao et al. đã đếm concept: OpenCLIP ViT-B/32 huấn luyện trên
LAION-400M. Hai checkpoint của E1 (OpenAI CLIP, SigLIP 2) không có bảng count khớp corpus, nên không dùng được.
Với mỗi lớp, ảnh được chia đôi: một nửa để ước lượng accuracy, nửa còn lại để tính AUROC_f. Sau đó so sánh, ngoài
mẫu (CV 10-fold theo lớp), mô hình chỉ dùng accuracy với mô hình thêm `log1p(count)`. Cấu hình của mỗi dataset được
chốt trước khi chạy inference.

| Yêu cầu của thầy | ImageNet-1k val (50 ảnh/lớp) | Let It Wag! (450 ảnh/lớp) |
|---|---|---|
| 1. Dữ liệu và count đã công bố | Tái lập accuracy 60,24% (công bố 60,238%); count ghép 1.000/1.000 lớp | Tái lập 32,904% (công bố 32,888%); count ghép 284/290 lớp, 6 lớp mâu thuẫn hoặc thiếu được loại |
| 2. Đủ dự đoán đúng/sai theo nhóm tần suất | Đủ: 4.400–8.100 mỗi loại mỗi nhóm; AUROC_f trong lớp khá nhiễu (độ tin cậy chia đôi 0,61) | Đủ: 8.300–23.900; AUROC_f ổn định (0,89) |
| 3. Yếu tố gây nhiễu | Độ khó lớp (accuracy trên nửa riêng, thêm acc²), hai estimator count, checkpoint khớp corpus | Như ImageNet, cộng khác biệt dataset: cùng accuracy, AUROC_f thấp hơn ImageNet 0,03 |
| **Giá trị dự báo thêm của count** | ΔMSE −0,000007 [−0,000075; 0,000056] | ΔMSE −0,000132 [−0,000319; 0,000061] |

**Đọc kết quả.**
- Ở cả hai dataset, count không làm dự báo tốt hơn: CI của phân tích chính hẹp và chứa 0, và không phân tích độ
  nhạy nào cho CI nằm trên 0. Trên Let It Wag!, thêm count còn làm dự báo chéo từ ImageNet sang tệ hơn.
- Accuracy đã giải thích phần lớn những gì dự báo được (56% phương sai ngoài mẫu ở Let It Wag!). Vẫn còn khoảng một
  phần ba phương sai đáng tin cậy chưa giải thích, nhưng phần đó không đến từ tần suất cấp lớp.
- **Liên hệ với E1.** Lỗi ở L1 nằm *bên trong* lớp: bếp là đống lửa có nồi đặt lên, nguồn sáng là đèn dầu. Count ở cấp
  lớp không phân biệt được các biến thể hình thái này, đúng như thầy lưu ý khi nói Dollar Street chỉ nên là case study.

**Kiểm tra trên chính hai checkpoint của E1** ([báo cáo proxy](../2026-12-02__exploratory__concept-frequency-proxy/report.md)).
Dữ liệu huấn luyện của OpenAI CLIP (WIT) và SigLIP 2 (WebLI) không công khai, nên count LAION-400M chỉ dùng được
như proxy. Kết quả giữ nguyên: không có CI nào nằm trên 0 (ImageNet: CLIP −0,000077 [−0,000115; −0,000038],
SigLIP 2 −0,000002 [−0,000140; 0,000142]; Let It Wag!: CLIP −0,000067 [−0,000141; −0,000001], SigLIP 2
+0,000106 [−0,000328; 0,000496]). SigLIP 2 cần chuẩn hoá chữ theo mã chính thức của SigLIP (chữ thường, bỏ `_`
và dấu câu); thiếu bước này, accuracy trên Let It Wag! chỉ còn 15%.

**Quyết định.** Dữ liệu và phương pháp đủ tốt, nhưng câu trả lời là âm. Không phát triển câu hỏi hiện tại thành
nghiên cứu chính. Nếu tiếp tục, cần biến giải thích khác ngoài tần suất cấp lớp, ví dụ độ khó chi tiết giữa các lớp
gần nhau hoặc biến thể hình thái bên trong lớp.

## 10. Kết luận

Trên tập hộ đã khảo sát, khi chuyển từ L4 sang L1, cả hai VLM zero-shot đều giảm mạnh accuracy và
confidence phân biệt đúng–sai kém hơn rõ rệt. Ngưỡng abstention chọn ở L4 không giữ được risk trên
L1. Khoảng cách error ranking bền trước lọc metadata, kiểm soát lớp và việc bỏ từng lớp, đồng thời tăng
dần khi thu nhập giảm. Nhãn ở L1 nhiễu hơn và giải thích một phần khoảng cách accuracy, nhưng sau khi loại các ảnh
người đánh giá là sai nhãn, khoảng cách error ranking vẫn gần như nguyên (−0,104 và −0,141). Kết quả chưa được
kiểm chứng trên dữ liệu thu nhập độc lập.
