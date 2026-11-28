# Dữ liệu và manifest

## Nguồn dữ liệu E1

E1 lấy metadata từ Dollar Street v4 và dùng class map để chọn cohort. Trên Colab, notebook đọc
trực tiếp `images_v2.csv` và `assets/` trong `MyDrive/vlm-data/dollarstreet/`. Notebook cũng
nhận ZIP Dollar Street v4 trong thư mục này. Trên Kaggle, notebook dùng CSV v4 từ Kaggle và ảnh
từ bản mirror Hugging Face đã pin trong protocol.

Để dùng chung trên Colab, chủ thư mục cấp quyền **Viewer** cho tài khoản Google của từng thành
viên. Thành viên thêm shortcut `vlm-data` vào thư mục gốc **My Drive**, rồi mount bằng chính
tài khoản đó. Nếu chia sẻ riêng `dollarstreet`, đặt shortcut `dollarstreet` trong `My Drive/vlm-data/`.
Notebook ghi kết quả vào Drive của người chạy. Chia sẻ thư mục kết quả cho nhóm sau khi chạy.

[Dữ liệu của proposal trên Colab](../notebooks/download_proposal_data_colab.ipynb) tải từng bộ
được bật trong `DATASETS`. Để chuẩn bị E1, chọn mục `dollarstreet`. Có thể đọc
`download_summary.json` để kiểm tra trạng thái từng bộ. Lưu dữ liệu nguồn dưới
`MyDrive/vlm-data/` và lưu kết quả E1 dưới `MyDrive/vlm-runs/e1/`.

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
