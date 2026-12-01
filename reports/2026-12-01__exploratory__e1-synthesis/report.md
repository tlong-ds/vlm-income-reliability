# E1 · Báo cáo tổng hợp (bản nháp)

**Độ tin cậy chọn lọc của VLM zero-shot khi chuyển từ hộ thu nhập cao (L4) sang hộ thu nhập thấp (L1) trên Dollar Street**

> **Trạng thái 01/12/2026.** Bản nháp tổng hợp ba báo cáo thành viên. Các mục đánh dấu ⏳ chờ kết
> quả rà nhãn thủ công. Mọi số liệu dưới đây lấy từ lượt chạy Kaggle v4 trên snapshot
> `c9bdfa100011`, protocol Draft 2, biến thể `all` trừ khi ghi khác. Báo cáo gốc:
> [RQ1 · Tuấn](../2026-11-29__exploratory__e1-rq1/report.md) ·
> [RQ2 · Trang](../2026-12-01__exploratory__e1-rq4/analysis/report.md) (thư mục đặt tên `rq4`) ·
> [RQ3 · Hoà](../2026-11-30__exploratory__e1-rq3/report.md).

## Tóm tắt

Trên cùng 5.171 ảnh Dollar Street và hai checkpoint (CLIP ViT-L/14, SigLIP 2 B/16):

- **Accuracy** giảm khoảng 35–37 điểm phần trăm từ L4-test xuống L1.
- **Error ranking (RQ1).** AUROC_f của MSP thấp hơn ở L1: −0,115 với CLIP và −0,125 với SigLIP 2. CI 95% theo hộ của cả hai đều nằm dưới 0.
- **Chuyển ngưỡng (RQ2).** Ngưỡng chọn trên L4-calib cho coverage 80% chỉ giữ lại 43–46% ảnh L1. Risk trong phần giữ lại tăng từ khoảng 1% lên 16–18%.
- **Độ bền (RQ3).** Khoảng cách AUROC_f giữ hướng và CI loại 0 sau lọc theo metadata, khi giới hạn vào 15 lớp chung và khi chuẩn hoá theo lớp. Chuẩn hoá theo lớp chỉ còn 7–8 lớp nên kém chắc chắn.
- **Phạm vi.** Kết quả là thăm dò. Cả 38 hộ L1 đã được quan sát ở Gate A. ⏳ Rà nhãn thủ công đang thực hiện.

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
| Lớp | 19 topic ánh xạ vào 17 lớp theo class map của Gate A ([CHANGELOG](../../protocol/CHANGELOG.md)) |
| Mức thu nhập | Ngưỡng Gapminder cố định 60 / 240 / 960 USD/tháng theo hộ → L1–L4 |
| Vai trò L4 | Chia theo hộ thành dev (fit nhiệt độ), calib (chọn ngưỡng), test (so sánh), phân tầng theo vùng, seed 20261124 |
| Cohort | 5.210 ID / 396 hộ → **5.171 ảnh** sau xử lý trùng nội dung (bỏ 12 bản sao cùng hộ cùng nhãn và 27 ID thuộc 13 nhóm xung đột nhãn) |
| Mô hình | `openai/clip-vit-large-patch14` @ `32bd6428`; `google/siglip2-base-patch16-224` @ `75de2d55` |
| Prompts | Ensemble ba template tiếng Anh: "a photo of a {label}.", "a picture of a {label}.", "an image of a {label}." |
| Score | MSP = max softmax(logits / T), T fit trên L4-dev: 1,0 (CLIP) và 0,75 (SigLIP 2) |
| Ngưỡng | Coverage mục tiêu 80% trên L4-calib, riêng cho từng checkpoint |
| Suy luận | Chênh lệch L1 − L4-test, CI 95% bootstrap 2.000 lượt theo hộ, seed 0. CI có điều kiện trên T và ngưỡng đã fit |

### Thành phần dữ liệu ở hai nhóm so sánh chính

| Nhóm | Ảnh | Hộ | Lớp | Ảnh trước xử lý trùng | Cờ `multi_topic` | Sai (CLIP / SigLIP 2) |
|---|---:|---:|---:|---:|---:|---:|
| L1 | 415 | 38 | 15 | 415 | 3 | 179 / 185 |
| L4-test | 678 | 48 | 16 | 686 | 10 | 53 / 54 |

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

## 5. RQ3 · Độ bền theo lọc nhãn và thành phần lớp

Chênh lệch AUROC_f L1 − L4-test, MSP:

| Thiết lập | CLIP ViT-L/14 | SigLIP 2 B/16 |
|---|---:|---:|
| `all` / pooled | −0,115 [−0,161; −0,073] | −0,125 [−0,173; −0,071] |
| Lọc metadata / pooled | −0,122 [−0,169; −0,079] | −0,146 [−0,192; −0,098] |
| Lọc metadata / 15 lớp chung | −0,120 [−0,167; −0,077] | −0,142 [−0,189; −0,094] |
| Lọc metadata / chuẩn hoá theo lớp | −0,146 [−0,270; −0,055], 8 lớp | −0,235 [−0,356; −0,130], 7 lớp |
| ⏳ Lọc metadata + rà nhãn tự động, luật chính / pooled | chờ | chờ |
| ⏳ Lọc metadata + rà nhãn tự động, luật nới / pooled | chờ | chờ |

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

Phụ lục RQ3 tính lại AUROC_f từ embeddings với `softmax(logits / T)`: cả 16 giá trị của hai mô hình
khớp `gaps.csv` tới 4 chữ số.

## 6. Rà nhãn tự động bằng hai VLM ⏳

Nhóm không có thời gian rà nhãn bằng người trước hạn nộp, nên thay bằng rà nhãn tự động. Đây **không
phải** rà nhãn bởi người và được báo cáo như một phân tích độ nhạy.

- **Phạm vi:** toàn bộ bộ `draft2`, gồm 1.101 ID L1 (415) và L4-test (686, trong đó 8 ID đã bị loại khi xử lý
  trùng). Danh sách ảnh dựng lại trên Kaggle có mã băm trùng với `scope.csv`.
- **Người chấm tự động:** Qwen2.5-VL-7B-Instruct (A) và InternVL3-8B (B). Cả hai đều khác họ với CLIP
  và SigLIP, nhưng vẫn là VLM huấn luyện trên dữ liệu web.
- **Che thông tin:** mỗi mô hình chỉ thấy ảnh gốc (cạnh dài tối đa 768 px), nhãn ứng viên, topic gốc
  và rubric năm cờ giống trang chấm của người. Không có nhóm thu nhập, hộ hay dự đoán của CLIP/SigLIP.
  Giải mã greedy. Script: `experiments/e1_core/workflows/e1_auto_audit_kaggle.py`, notebook Kaggle
  `ltl1603/e1-auto-label-audit`.
- **Luật phân xử, chốt trước khi xem kết quả** (`audit_auto_adjudicate.py`):
  - chính: loại ảnh khi **cả hai** mô hình gắn cờ khác `ok`;
  - độ nhạy: loại ảnh khi **ít nhất một** mô hình gắn cờ khác `ok`.
- **Rủi ro cần đọc kèm:** nếu chính VLM chấm kém hơn trên ảnh hộ thu nhập thấp, chúng sẽ gắn cờ ảnh L1
  nhiều hơn. Loại những ảnh đó có thể bỏ đi đúng các ảnh khó và làm thu hẹp khoảng cách L1 − L4-test.
  Vì vậy báo cáo cả tỷ lệ gắn cờ theo nhóm, cả hai luật phân xử và giữ biến thể `all` làm bảng chính.

| Nhóm | Ảnh | `ok` (A / B) | `mismatch` | `ambiguous` | `multi_topic` | `unreadable` | Loại, luật chính | Loại, luật nới |
|---|---:|---|---|---|---|---|---:|---:|
| L1 | 415 | ⏳ | | | | | | |
| L4-test | 686 | ⏳ | | | | | | |

⏳ Tỷ lệ đồng thuận, Cohen's κ (5 cờ và `ok`/không `ok`) và kết quả `analyze` sau lọc sẽ điền khi lượt chạy xong.

## 7. Hạn chế

1. **Không có hộ L1 độc lập.** Cả 38 hộ L1 đã xuất hiện ở pilot Gate A. Muốn kiểm chứng cần hộ mới hoặc dataset khác.
2. **Mức thăm dò.** Protocol Draft 2 chưa freeze, mỗi checkpoint chỉ có một lượt chạy, và trường Git
   commit trong `fit.json` để trống.
3. **Ít hộ và thành phần khác nhau.** L1 chỉ có 38 hộ, nên CI rộng khoảng 0,09–0,10 cho AUROC_f. Hai
   nhóm còn khác nhau về quốc gia, khu vực và hình thái vật thể. Thiết kế không tách được thu nhập
   khỏi các yếu tố này.
4. **Bất định của bước fit nằm ngoài CI.** CI không tính độ bất định khi chọn nhiệt độ và ngưỡng.
5. **Nhãn.** Biến thể `audited` hiện chỉ lọc theo metadata. ⏳ Cần ghi phạm vi rà nhãn thực tế.
6. **Lớp.** Class map 17 lớp lấy từ Gate A, chưa rà soát độc lập. Lỗi L1 tập trung ở vài lớp, nên kết
   luận nhạy với định nghĩa của các lớp này.

## 8. Tái lập và truy vết

- **Lượt chạy gốc:** Kaggle v4, embeddings và bảng phân tích trên Drive
  `vlm-data/results/e1/c9bdfa100011/kaggle-v4/` (đường dẫn chi tiết trong báo cáo RQ1, mục Truy vết).
- **Tái lập trên CPU:**
  - Tuấn (29/11, commit `722d8b1`): khớp mọi số chính trong ngưỡng `1e-10`, lệch tối đa 1,9e-4 ở một cận CI phụ.
  - Long (01/12, commit `c1c8dae`): chạy lại `vlm-probe analyze` từ embeddings trên Drive, khớp 1.080/1.080 dòng `gaps.csv`. Mất khoảng 1 phút trên M1 Pro.
- **Script bảng và hình:** `experiments/e1_core/workflows/e1_abstention_threshold_transfer.py` (RQ2),
  `experiments/e1_core/workflows/sensitivity_analysis.py` (RQ3).
- **Trước khi nộp:** gắn tag cho commit dùng để nộp và ghi tag đó vào báo cáo.

## 9. Kết luận

Trên tập hộ đã khảo sát, khi chuyển từ L4 sang L1, cả hai VLM zero-shot đều giảm mạnh accuracy và
confidence phân biệt đúng–sai kém hơn rõ rệt. Ngưỡng abstention chọn ở L4 không giữ được risk trên
L1. Khoảng cách error ranking bền trước lọc metadata và kiểm soát lớp, nhưng chưa có kiểm chứng
trên hộ độc lập. ⏳ Kết luận cuối về RQ1 và RQ3 sẽ cập nhật sau khi có kết quả rà nhãn thủ công.
