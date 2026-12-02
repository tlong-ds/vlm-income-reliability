# Concept frequency · Phân tích proxy trên hai checkpoint của E1

> **Câu hỏi:** câu hỏi của pilot (tần suất concept có giúp dự báo AUROC_f trong lớp khi đã biết accuracy không)
> có cho kết quả khác khi dùng chính hai checkpoint của E1 không? Count LAION-400M chỉ là **proxy**, vì dữ liệu
> huấn luyện của hai checkpoint này không công khai.
> Cấu hình chốt trước khi chạy: [`config_proxy.json`](../../experiments/concept_frequency/config_proxy.json) ·
> [README, mục sai lệch](../../experiments/concept_frequency/README.md) · pilot:
> [ImageNet](../2026-12-01__exploratory__concept-frequency-pilot/report.md),
> [Let It Wag!](../2026-12-02__exploratory__concept-frequency-liw/report.md).

## Kết luận ngắn

- **Không checkpoint nào cho thấy count có giá trị dự báo thêm.** Trên 3 checkpoint × 2 dataset, không phân tích
  chính nào có CI của ΔMSE nằm trên 0. Với OpenAI CLIP, thêm count còn làm dự báo **tệ hơn một chút** ở cả hai dataset.
- **Kết quả âm của pilot không phải do chọn checkpoint.** OpenCLIP (count khớp corpus) và hai checkpoint của E1
  (count chỉ là proxy) cho cùng một câu trả lời.
- **Giới hạn:** count chỉ là proxy cho WIT và WebLI. Kết quả âm này không loại trừ khả năng tần suất *thật* trong
  hai tập đó có tác dụng.

## 1. Vì sao phải dùng proxy (đã kiểm chứng)

| Checkpoint | Dữ liệu huấn luyện | Công khai? | Nguồn |
|---|---|---|---|
| OpenAI CLIP ViT-L/14 | WIT, khoảng 400 triệu cặp ảnh–text, tạo từ khoảng 500.000 truy vấn, tối đa 20.000 cặp mỗi truy vấn | Không | [CLIP](https://ar5iv.labs.arxiv.org/html/2103.00020v1), [LAION-5B](https://arxiv.org/pdf/2210.08402v1.pdf) |
| SigLIP 2 B/16 | WebLI, 10 tỷ ảnh, 12 tỷ alt-text, 109 ngôn ngữ | Không (datasheet của WebLI trong bài PaLI trả lời "No" cho việc phân phối ra ngoài) | [SigLIP 2](https://arxiv.org/abs/2502.14786), [PaLI](https://arxiv.org/pdf/2209.06794) |
| OpenCLIP ViT-B/32 `laion400m_e32` | LAION-400M | Có | [LAION-5B](https://arxiv.org/pdf/2210.08402v1.pdf) |

Bảng count của Udandarao et al. chỉ có cho các tập công khai. Bài báo dùng CC-3M, CC-12M, YFCC-15M, LAION-400M và
LAION-Aesthetics ([arXiv:2404.04125](https://arxiv.org/abs/2404.04125)). Repo của tác giả ở commit `11ef009` có
CC-3M, CC-12M, YFCC-15M, LAION-400M và SynthCI-30M; không có WIT hay WebLI.

**Lý do proxy có thể dùng được:** tác giả thấy phân bố concept giữa các tập dữ liệu web tương quan rất mạnh.
**Lý do proxy có thể sai:** cách WIT giới hạn số cặp cho mỗi truy vấn chủ động làm phẳng đuôi dài; WebLI lớn hơn
và đa ngôn ngữ hơn nhiều.

## 2. Thiết lập

Giữ nguyên mọi thứ của nhánh pilot cho từng dataset: tên lớp, prompt, mã ảnh, cách tách A/B (seed 0), mô hình
so sánh, CV và bootstrap. Chỉ đổi checkpoint: cùng revision với E1, mã hoá bằng transformers như E1. Estimator
count chính: integrated cho ImageNet, `rampp0.7` cho Let It Wag! (như pilot). Chạy trên Kaggle T4
(`ltl1603/concept-frequency-proxy-imagenet`, `ltl1603/concept-frequency-proxy-let-it-wag`).

**Kiểm tra accuracy:**

| Checkpoint | ImageNet | Let It Wag! | Đối chiếu |
|---|---:|---:|---|
| OpenCLIP B/32 LAION-400M | 60,24% | 32,90% | Tác giả công bố 60,24% và 32,89% |
| OpenAI CLIP L/14 | 75,52% | 45,33% | Tác giả công bố 75,54% (ImageNet, open_clip) và 45,32% (Let It Wag!) |
| SigLIP 2 B/16, prompt theo cấu hình | 69,73% | 15,43% | Quá thấp, xem sai lệch bên dưới |
| SigLIP 2 B/16, chuẩn hoá chữ chính thức | 78,46% | 55,39% | Bài SigLIP 2, Bảng 1 (B/16, 224): 78,2% trên ImageNet-1k val ([arXiv:2502.14786](https://arxiv.org/html/2502.14786v1)); trên Let It Wag!, Udandarao et al. báo 54,6% cho SigLIP đời 1 B/16 |

**Sai lệch so với cấu hình (đã ghi trong README).** Mã đánh giá chính thức của SigLIP (big_vision, và open_clip
mà tác giả dùng) chuẩn hoá prompt: `_` thành dấu cách, bỏ dấu câu, chữ thường. Đường chạy qua transformers trong
cấu hình đã bỏ sót bước này. Với tên lớp viết hoa và có dấu gạch dưới của Let It Wag!, accuracy rơi xuống 15%.
Biến thể `siglip2_b16_canon` áp đúng bước chuẩn hoá, và được coi là kết quả chính cho SigLIP 2. Kết quả theo
cấu hình gốc vẫn được báo dưới đây. E1 gần như không bị ảnh hưởng: tên lớp E1 đã là chữ thường, khác biệt duy
nhất là dấu chấm cuối prompt.

## 3. Kết quả chính (ΔMSE dương nghĩa là count giúp dự báo)

| Dataset | Checkpoint | Lớp | ΔMSE [CI 95%] | Cận trên / MSE nền | Hệ số `log1p(count)` [CI 95%] |
|---|---|---:|---|---:|---|
| ImageNet | OpenCLIP B/32 (count khớp) | 978 | −0,000007 [−0,000075; 0,000056] | 0,4% | −0,0011 [−0,0032; 0,0012] |
| ImageNet | OpenAI CLIP L/14 | 910 | −0,000077 [−0,000115; −0,000038] | < 0 | 0,0002 [−0,0021; 0,0027] |
| ImageNet | SigLIP 2 B/16 (chuẩn hoá) | 901 | −0,000002 [−0,000140; 0,000142] | 0,8% | −0,0022 [−0,0047; 0,0003] |
| Let It Wag! | OpenCLIP B/32 (count khớp) | 272 | −0,000132 [−0,000319; 0,000061] | 0,4% | 0,0020 [−0,0026; 0,0067] |
| Let It Wag! | OpenAI CLIP L/14 | 269 | −0,000067 [−0,000141; −0,000001] | < 0 | −0,0004 [−0,0052; 0,0045] |
| Let It Wag! | SigLIP 2 B/16 (chuẩn hoá) | 276 | +0,000106 [−0,000328; 0,000496] | 3,7% | −0,0046 [−0,0091; 0,0003] |

**Theo cấu hình gốc (SigLIP 2 chưa chuẩn hoá chữ):** ImageNet +0,000115 [−0,000147; 0,000399] trên 805 lớp;
Let It Wag! −0,000404 [−0,001273; 0,000400] trên chỉ 100 lớp. Cả hai đều không kết luận được.

**Phân tích độ nhạy** (đổi vai A/B, estimator còn lại, score margin, thêm acc²): không thiết lập nào cho CI nằm
trên 0. Với CLIP L/14, 7/10 thiết lập cho CI nằm **dưới** 0, nghĩa là thêm count làm dự báo tệ hơn.

**Độ tin cậy của AUROC_f trong lớp** (tương quan chia đôi): ImageNet 0,56–0,64 (25 ảnh mỗi nửa), Let It Wag!
0,89–0,93 (225 ảnh mỗi nửa). Phép kiểm định ở Let It Wag! vì vậy có độ nhạy cao, nhưng vẫn không thấy tín hiệu.

## 4. Đọc kết quả

- **Câu trả lời của pilot giữ nguyên trên chính các checkpoint của E1.** Khi đã biết accuracy theo lớp, tần suất
  concept (proxy LAION-400M) không giúp dự báo khả năng xếp hạng lỗi của confidence.
- **Hệ số của count có xu hướng âm với SigLIP 2** ở cả hai dataset, nhưng CI chứa 0. Không đủ bằng chứng để nói gì
  thêm.
- **Với E1:** không có cơ sở để quy khoảng cách L1–L4 cho tần suất concept ở cấp lớp. Phân tích này cũng không đo
  được tần suất của các biến thể hình thái bên trong lớp (bếp lửa, đèn dầu). Đó chính là chỗ E1 tìm thấy lỗi.
- **Giới hạn chính:** count chỉ là proxy cho WIT và WebLI. Muốn kiểm định đúng nghĩa trên hai checkpoint này cần
  ước lượng tần suất trên chính dữ liệu huấn luyện của chúng, mà dữ liệu đó không công khai.

## Truy vết

- Bảng: [`analysis/incremental_value.csv`](analysis/incremental_value.csv), `analysis/classes_<dataset>_<model>.csv`,
  [`analysis/summary.json`](analysis/summary.json).
- Dự đoán từng ảnh: `outputs/concept-frequency/proxy-imagenet/` và `proxy-liw/`; embedding của biến thể SigLIP 2
  chuẩn hoá nằm trong output Kaggle.
- Notebook ImageNet: version 1 lỗi (dữ liệu cuộc thi không gắn được qua API), version 2 là lượt chạy theo cấu hình
  gốc, version 3 lỗi vì cùng lý do, version 4 bị huỷ vì xếp hàng quá 5 phút, version 5 là lượt SigLIP 2 chuẩn hoá.
  Notebook Let It Wag!: version 1 theo cấu hình gốc, version 2 là SigLIP 2 chuẩn hoá.
