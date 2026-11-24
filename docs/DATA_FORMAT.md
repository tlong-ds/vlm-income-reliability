# Định dạng dữ liệu

Một thư mục dữ liệu chứa `manifest.csv`, `classes.json`, `source.json` (và ảnh, hoặc đường dẫn
tương đối tới ảnh). Thứ tự lớp lấy từ `classes.json`, không từ tên folder hay thứ tự chữ cái.

## classes.json

```json
[
  {"id": "bed", "en": "bed", "vi": "giường"},
  {"id": "toilet", "en": "toilet"}
]
```

`en` bắt buộc cho mọi lớp. Ngôn ngữ khác chỉ bắt buộc khi prompt pool của run dùng ngôn ngữ đó
(ví dụ pool mặc định có `vi` và `vi_nodiac`, nên cần `vi`). Thiếu tên thì run dừng ngay.

## manifest.csv

```csv
id,image,label,sha256,household,country,region,income,topics,all_labels,multi_topic
5d4be0e6...,../raw/dollarstreet/assets/5d4be0e6.../5d4be0e6....jpg,bed,<sha256>,guha,India,as,607.0,Bed,bed,0
```

- Bắt buộc: `id`, `image` (tương đối với manifest), `label` (một `id` trong classes.json),
  `sha256` của file ảnh.
- `split` (`dev`/`test`) là tuỳ chọn. Với Dollar Street **không có** cột này: vai trò của hộ nằm
  ở `protocol/dollarstreet/households.csv` và được ghép lúc phân tích, nên một run dùng được cho
  mọi biến thể.
- Cột thêm được chép sang `predictions.csv`, `run.json` và `run.extra`. Tên không được trùng cột
  của predictions (`correct`, `condition`, `gold`, ...). Phân tích E1 cần cột `household`.

## Dollar Street

Không viết manifest bằng tay. Sau khi audit `protocol/dollarstreet/class_map.csv`:

```bash
uv run vlm-probe dollarstreet-manifest --metadata <images_v2.csv> --images <thư mục chứa assets/> \
  --output data/dollarstreet
uv run vlm-probe validate data/dollarstreet/manifest.csv
```

`label` là lớp giữ lại đầu tiên theo thứ tự topic; `all_labels` liệt kê mọi lớp giữ lại;
`multi_topic=1` khi các topic giữ lại thuộc hơn một lớp. `source.json` ghi hash metadata,
class map, protocol, số ảnh bị bỏ và ảnh thiếu file (`--allow-missing`). Giấy phép ảnh: kiểm tra
điều khoản của Dollar Street trước khi phân phối lại; không commit ảnh.

## Validator

`vlm-probe validate` kiểm tra ID duy nhất, class ID hợp lệ, split hợp lệ nếu có, hash khớp, ảnh
đọc được và ảnh trùng nội dung. Hash chỉ chặn trùng tuyệt đối; near-duplicate, chất lượng nhãn và
giấy phép vẫn cần người kiểm tra.
