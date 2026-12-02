# Mã nguồn và kiểm tra nhanh

`src/vlm_probe/` triển khai hai bước. Encoder dùng checkpoint cố định để tạo embeddings ảnh
và văn bản. Phân tích E1 chạy lại trên CPU từ embeddings cùng metadata và protocol của lượt chạy.

## Cài đặt và kiểm tra

Cần Python 3.11 hoặc 3.12 và `uv`. Chạy từ thư mục gốc repo.

```bash
uv sync --locked
uv run --locked pytest -q
uv run --locked ruff check .
```

Để thử inference trên CPU, tạo dữ liệu demo và chạy CLIP B/32. Lần đầu cần tải 20 ảnh gallery
CIFAR-10 và checkpoint. Để kiểm tra đọc đầu ra với embeddings có sẵn trong Git, dùng
[run smoke mẫu](../examples/smoke/README.md).

```bash
uv run --locked vlm-probe prepare-demo --output outputs/smoke-data
uv run --locked vlm-probe run --config configs/clip_b32.json \
  --manifest outputs/smoke-data/manifest.csv --output outputs/clip-smoke --device cpu
```

## Luồng xử lý

| Bước | Thành phần | Trách nhiệm |
|---|---|---|
| Chọn ảnh | `datasets/dollarstreet.py`, `data.py` | Áp class map, tạo và kiểm tra manifest, lưu ID cùng hash ảnh |
| Mã hoá | `model.py`, `prompts.py`, `run.py` | Tải checkpoint, chuẩn hoá embeddings, đối chiếu logits với forward pass và lưu run |
| Tính confidence | `scores.py` | Dựng ensemble theo ngôn ngữ từ embeddings, fit tham số trên L4-dev |
| Đánh giá | `analysis.py`, `reliability.py`, `bootstrap.py` | Chọn ngưỡng trên L4-calib, đo chỉ số theo nhóm, ước lượng khoảng tin cậy theo hộ |
| Chạy từ terminal | `cli.py` | Điểm vào `vlm-probe` cho chuẩn bị dữ liệu, inference và phân tích |
| Hằng số E1 | `e1.py` | Tên hai run, nhãn model và đường dẫn bản export Kaggle v4 cho các script phân tích E1 |

Một run lấy mọi dòng manifest theo mặc định. `--split` chỉ dùng cho manifest có cột split.
Các vai trò hộ Dollar Street được ghép ở bước `analyze`. Phân tích chung hai checkpoint dùng
cùng ID ảnh, class IDs, household và quyết định loại ảnh.

[Thí nghiệm E1](../experiments/e1_core/README.md) có lệnh chạy với Dollar Street.
[Định dạng mô hình và đầu ra](MODEL.md) mô tả cách đọc và kiểm tra một run.
