# Pilot concept frequency (Long2)

Câu hỏi: concept frequency trong pretraining có giúp dự báo khả năng confidence phân biệt dự đoán
đúng–sai (AUROC_f trong lớp) **sau khi đã biết accuracy theo lớp** hay không. Thiết kế và tiêu chí
quyết định: [concept_frequency_feasibility.md](../../docs/proposal/concept_frequency_feasibility.md) ·
[workflow Long2](../../docs/proposal/long2.md). Đây là hướng sau môn, không thuộc bài nộp E1.

## Cấu hình đã chốt

[`config.json`](config.json) được chốt trước khi chạy inference và trước khi xem score từng ảnh.

| Mục | Giá trị |
|---|---|
| Dữ liệu | ImageNet-1k validation, 50.000 ảnh, 50 ảnh/lớp, đủ 1.000 lớp ứng viên (`ILSVRC/imagenet-1k` @ `49e2ee2`) |
| Checkpoint | OpenCLIP `ViT-B-32` + `laion400m_e32`, `open_clip_torch==3.2.0`, float32 trên MPS |
| Prompts | 80 template OpenAI, giống `ensemble_templates['imagenet']` của tác giả; tên lớp theo danh sách của tác giả |
| Count | LAION-400M `integrated_tlemmatized_i0.7` (chính), `rampp0.7` (độ nhạy), repo tác giả @ `11ef009` |
| Score | MSP (chính); margin cosine top-1 − top-2 (độ nhạy, cùng định nghĩa E1) |
| Tách ảnh | Mỗi lớp: 25 ảnh A để ước lượng accuracy, 25 ảnh B để ước lượng AUROC_f trong lớp (seed 0) |
| So sánh | OLS `auroc_B ~ acc_A` với `auroc_B ~ acc_A + log1p(count)`, CV 10-fold theo lớp, cùng fold; ΔMSE ngoài mẫu với CI bootstrap 2.000 lượt theo lớp |

Checkpoint và tên lớp được chọn để khớp đúng thiết lập của Udandarao et al.:
`src/zero_shot_eval.py` @ `11ef009` gọi `create_model_and_transforms('ViT-B-32', 'laion400m_e32')`.
Trọng số này được huấn luyện với QuickGELU nên open_clip cảnh báo lệch kích hoạt. Pilot giữ nguyên
thiết lập này để accuracy khớp bảng công bố (60,24%) đi cùng bảng count. Danh sách tên của tác giả
chỉ khác `IMAGENET_CLASSNAMES` của open_clip ở hai lớp (`projectile`, `sunglass`), nhờ đó 1.000 tên
không trùng nhau.

## Chạy lại

```bash
V="<đường dẫn tới MyDrive>/vlm-data"
out=outputs/concept-frequency/pilot-v1
uv sync --locked --group concept
uv run --locked --group concept python experiments/concept_frequency/cf_pilot.py mapping --vlm-data "$V" --out $out
uv run --locked --group concept python experiments/concept_frequency/cf_pilot.py infer   --vlm-data "$V" --out $out
uv run --locked --group concept python experiments/concept_frequency/cf_pilot.py analyze --out $out --report <thư mục báo cáo>
```

`infer` chép từng shard parquet về đĩa máy rồi mới đọc (đọc trực tiếp qua Google Drive for desktop
lỗi `Deserializing page header failed`), xoá shard sau khi xử lý. Đầu ra: `mapping.csv`,
`mapping_report.json`, `predictions.csv` (schema `dataset, image_id, true_class, predicted_class,
correct, confidence` cộng `msp`, `margin`), `embeddings.npz`, `text_protos.npy`, `run.json`.

## Sai lệch so với cấu hình

- Một lượt thử 1.024 ảnh (`outputs/concept-frequency/smoke`) được chạy để kiểm tra code inference
  và phân tích trước lượt đầy đủ. Cấu hình không thay đổi sau lượt thử.
- **Nơi chạy và nguồn ảnh.** Lượt đầy đủ chạy trên Kaggle GPU bằng [`cf_kaggle.py`](cf_kaggle.py),
  notebook private `ltl1603/concept-frequency-pilot-imagenet`. Kaggle không đọc được Google Drive,
  nên ảnh lấy từ dữ liệu cuộc thi `imagenet-object-localization-challenge`: JPEG gốc ILSVRC2012 val,
  nhãn từ `LOC_val_solution.csv`, thay cho bản parquet HF @`49e2ee2` trên Drive. Cùng 50.000 ảnh,
  cùng tên file và WNID. Danh sách lớp được kiểm tra bằng SHA-256 trùng với `mapping.csv` cục bộ.
  Lượt chạy trên máy (MPS) bị dừng vì Drive tải quá chậm, chưa tạo ra kết quả nào.
- **Thiết bị.** CUDA trên GPU Kaggle thay cho MPS; phiên bản torch theo môi trường Kaggle, ghi trong
  `run.json`. Khác biệt chỉ ở mức sai số dấu phẩy động.
- **Chạy lại ngoài Kaggle.** `bash scripts/run_all.sh cf-data cf-mapping cf-embed` chạy ba script
  `cf_*_kaggle.py` trên dữ liệu do `vlm-probe fetch` tải về (biến `CF_IMAGENET_DIR`, `LIW_LOCAL_SHARDS`,
  `CF_OUT`), rồi đối chiếu `mapping.csv` từng byte và dự đoán trong ngưỡng sai số
  ([`cf_compare.py`](cf_compare.py)). Mã trên Kaggle chỉ khác ở các đường dẫn mặc định này.

## Nhánh Let It Wag! (02/12/2026)

Trả lời yêu cầu pilot của thầy về Let It Wag!, độ đủ dự đoán đúng/sai theo nhóm tần suất, và khác biệt
giữa dataset. Cấu hình [`config_liw.json`](config_liw.json) được chốt trước khi chạy inference.

| Mục | Giá trị |
|---|---|
| Dữ liệu | `bethgelab/Let-It-Wag` @ `e052bb4`, 290 lớp × 450 ảnh. Mã băm danh sách nhãn được kiểm tra trong lúc chạy |
| Tên lớp và prompt | Như tác giả @ `11ef009`: tên thư mục bỏ hậu tố `_bird`/`_flowers`/`_aircraft`/`_food`, giữ dấu gạch dưới; 80 template `let_it_wag_combined` |
| Checkpoint, score, tách ảnh | Như nhánh ImageNet: ViT-B-32 `laion400m_e32`, MSP (chính) và margin, mỗi lớp chia A/B (225/225), seed 0 |
| Count | `rampp0.7` là estimator chính, vì với estimator integrated 224/288 lớp có count = 0. Integrated dùng làm độ nhạy. Count tra trên mọi bảng LAION-400M của tác giả; lớp thiếu count hoặc có count mâu thuẫn bị loại khỏi phân tích của estimator đó |
| Phân tích chéo dataset | (1) gộp lớp ImageNet và Let It Wag! với biến chỉ dataset; (2) fit trên ImageNet, đánh giá trên Let It Wag! |

Mapping (`cf_liw.py mapping`): với `rampp0.7`, 284 lớp hợp lệ (75 lớp count = 0), 5 lớp mâu thuẫn
(`English_Setter`, `Japanese_Chin`, `Scottish_Terrier`, `Shih_Tzu`, `Staffordshire_Bull_Terrier`) và
`stratified_texture` bị thiếu. Với integrated, 288 lớp hợp lệ (224 lớp count = 0), `Shih_Tzu` mâu thuẫn.

```bash
out=outputs/concept-frequency/liw-v1
uv run --locked --group concept python experiments/concept_frequency/cf_liw.py mapping --vlm-data "$V" --out $out
# inference: Kaggle notebook ltl1603/concept-frequency-pilot-let-it-wag (script cf_liw_kaggle.py, GPU T4)
uv run --locked --group concept python experiments/concept_frequency/cf_liw.py analyze --out $out \
  --imagenet reports/2026-12-01__exploratory__concept-frequency-pilot/analysis --report <thư mục báo cáo>
```

Chạy thử cục bộ trước khi đưa lên Kaggle: `LIW_LOCAL_SHARDS=<thư mục shard> LIW_LIMIT=300 python cf_liw_kaggle.py`
(300 ảnh của một shard, chỉ để kiểm tra code; không dùng cho phân tích).

## Phân tích proxy trên hai checkpoint của E1 (02/12/2026)

Cấu hình [`config_proxy.json`](config_proxy.json) được chốt trước khi chạy: OpenAI CLIP ViT-L/14 và SigLIP 2
B/16 (cùng revision với E1) trên ImageNet val và Let It Wag!, cùng tên lớp, prompt, mã ảnh và cách tách A/B như
nhánh pilot. Count LAION-400M chỉ là proxy, vì WIT (CLIP) và WebLI (SigLIP 2) không công khai. Script:
[`cf_proxy_kaggle.py`](cf_proxy_kaggle.py) (notebook `ltl1603/concept-frequency-proxy-imagenet` và
`ltl1603/concept-frequency-proxy-let-it-wag`), phân tích [`cf_proxy.py`](cf_proxy.py).

### Sai lệch so với cấu hình

- **Notebook ImageNet, version 1** lỗi vì gắn dữ liệu cuộc thi qua API không có tác dụng; dữ liệu được gắn qua
  giao diện Kaggle rồi chạy lại ở version 2. Mã nguồn không đổi.
- **SigLIP 2: thêm biến thể `siglip2_b16_canon`** sau khi thấy accuracy theo cấu hình gốc. Đường chạy qua
  transformers giữ nguyên chữ hoa, dấu gạch dưới và dấu câu trong prompt, trong khi mã đánh giá chính thức của
  SigLIP (big_vision, và open_clip mà tác giả dùng) chuẩn hoá chữ: `_` thành dấu cách, bỏ dấu câu, chữ thường.
  Theo cấu hình gốc, SigLIP 2 chỉ đạt 15,4% trên Let It Wag!, trong khi tác giả báo 54,6% cho SigLIP đời 1 cùng cỡ.
  Biến thể mới áp đúng bước chuẩn hoá đó. Kết quả theo cấu hình gốc vẫn được báo cáo. E1 không bị ảnh hưởng đáng
  kể: tên lớp E1 đã là chữ thường, khác biệt duy nhất là dấu chấm cuối prompt.
