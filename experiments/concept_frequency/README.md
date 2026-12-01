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
- Notebook Colab [`cf_pilot_colab.ipynb`](cf_pilot_colab.ipynb) đọc thẳng từ Drive, giữ lại làm
  phương án dự phòng khi Colab cấp được GPU.
