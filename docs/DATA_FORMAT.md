# Dữ liệu và manifest

## Nguồn dữ liệu E1

`vlm-probe fetch <bộ dữ liệu> [--root data/raw]` tải từng bộ ở revision đã pin và kiểm tra kích thước
hoặc hash của từng file; gọi lại chỉ tải phần còn thiếu. `scripts/run_all.sh` gọi lệnh này ở các bước
`e1-data` và `cf-data`.

| Bộ | Nguồn | Ghi chú |
|---|---|---|
| `dollarstreet` | `images_v2.csv` từ Kaggle `mlcommons/the-dollar-street-dataset` v4; ảnh các topic được giữ từ mirror Hugging Face pin trong `protocol.json` | Cần thông tin đăng nhập Kaggle. `--from <thư mục>` chép từ một bản Kaggle v4 sẵn có (chứa `images_v2.csv` và `assets/`) |
| `concept-frequency` | `bethgelab/frequency_determines_performance` @ `11ef009` | Kiểm tra git blob hash |
| `imagenet-val` | `ILSVRC/imagenet-1k` @ `49e2ee2`, 14 shard validation và `classes.py` | Bộ gated: chấp nhận điều khoản trên Hugging Face và đặt `HF_TOKEN` |
| `let-it-wag` | `bethgelab/Let-It-Wag` @ `e052bb4`, 9 shard và `README.md` | |

Ảnh Dollar Street từ mirror Hugging Face trùng từng byte với bản Kaggle v4: bước `e1-cohort` so SHA-256 của
5.210 ảnh với `run.json` và `duplicate_content.csv` của lượt chạy trong bài.

## Hợp đồng đầu vào

| File | Nội dung |
|---|---|
| `classes.json` | Danh sách lớp có thứ tự. Mỗi lớp có `id` duy nhất, tên `en` và tên cho ngôn ngữ dùng trong prompt pool. |
| `manifest.csv` | Một dòng mỗi ảnh với `id`, đường dẫn `image` tương đối với manifest, `label` và `sha256`. |
| `source.json` | Thông tin nguồn dữ liệu. Với Dollar Street, có hash metadata và class map, thống kê lọc và ảnh thiếu nếu cho phép bỏ sót. |

Ví dụ hai mục trong `classes.json`.

```json
[
  {"id": "bed", "en": "bed", "vi": "giường"},
  {"id": "toilet", "en": "toilet", "vi": "bồn cầu"}
]
```

Thứ tự class IDs lấy từ `classes.json`. Các cột thêm của manifest được giữ để truy vết trong
run và bảng dự đoán. Đặt tên cột riêng để tránh trùng các trường như `condition`, `gold` và
`correct`. E1 cần `household`; vai trò dev, calib, test và target được ghép từ protocol ở
bước phân tích. Manifest cho tác vụ khác có thể dùng cột `split` với giá trị `dev` hoặc `test`.

## Tạo và kiểm tra manifest Dollar Street

Dùng `vlm-probe dollarstreet-manifest` với metadata v4, thư mục ảnh chứa `assets/` và protocol.
[Hướng dẫn chạy E1](../experiments/e1_core/README.md) cung cấp lệnh từ tải ảnh tới phân tích.

`label` là lớp giữ lại đầu tiên theo thứ tự topic. `all_labels` liệt kê các lớp ứng viên giữ
lại; `multi_topic=1` khi có nhiều lớp ứng viên. Cờ này đến từ metadata. Quyết định rà nhãn thủ
công nằm trong `protocol/dollarstreet/label_audit.csv`.

`vlm-probe validate` kiểm tra ID duy nhất, class ID, split nếu có, hash, khả năng đọc ảnh và
trùng nội dung ở mức byte. Nhãn mơ hồ và ảnh gần trùng cần kiểm tra riêng. Lưu ảnh ngoài Git
và đối chiếu điều khoản của từng bộ trước khi chia sẻ dữ liệu nguồn.
