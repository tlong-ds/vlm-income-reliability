# Thêm bộ ảnh riêng

Một thư mục dữ liệu chứa `classes.json`, `manifest.csv`, `source.json`, `images/`.
Paths ảnh tương đối với manifest; thứ tự lớp lấy từ classes.json, tuyệt đối không dựa
vào thứ tự tên folder hoặc thứ tự chữ cái.

```json
[
  {"id": "banh_chung", "en": "banh chung, a square Vietnamese sticky rice cake", "vi": "bánh chưng"},
  {"id": "banh_tet", "en": "banh tet, a cylindrical Vietnamese sticky rice cake", "vi": "bánh tét"}
]
```

Ví dụ này minh hoạ schema, **chưa là nhãn thí nghiệm công bằng**: mô tả tiếng Anh có
nhiều thông tin hơn. Tách tên gọi, phiên âm và mô tả đặc điểm thành các điều kiện riêng;
review lại hai ngôn ngữ trước khi freeze nhãn.

```csv
id,image,label,split,sha256
example-001,images/001.jpg,banh_chung,dev,<sha256 của file ảnh thực>
```

Cột thêm (ví dụ `domain`) được chép sang `predictions.csv`; tên không được trùng cột của predictions. `classes.json` cần cả `en` và `vi` cho mọi lớp. Validator hiện chỉ nhận `split` là `dev` hoặc `test`; split hiệu chuẩn (`calib`) chưa được hỗ trợ, đang chờ quyết định (xem [archive/v1/HANDOFF.md](archive/v1/HANDOFF.md)).

Đây là schema, không phải manifest chạy được. Dùng ảnh thật và hash thật:
`hashlib.sha256(Path(image).read_bytes()).hexdigest()`.

`source.json`: ghi URL dataset/version, nguồn từng ảnh hoặc file nguồn riêng, license,
quyền phân phối, cách gán nhãn, người review và quy tắc chia dev/test.
Giữ một hiện vật/chuỗi chụp/nguồn gần trùng trong cùng split; hash chỉ chặn trùng tuyệt
đối, chưa phát hiện near-duplicates. Không commit ảnh chưa rõ giấy phép.

```bash
uv run vlm-probe validate data/vietnam-pilot/manifest.csv
uv run vlm-probe run --config configs/siglip2_b16.json --manifest data/vietnam-pilot/manifest.csv --output outputs/vietnam-dev --split dev
```

Validator kiểm tra ID duy nhất, class ID hợp lệ, split dev/test, hash và ảnh đọc được,
trùng nội dung trong manifest. Chất lượng văn hoá, nhãn, near-duplicate và giấy phép vẫn
cần con người kiểm tra. Chưa tự động đối chiếu trùng giữa hai manifest độc lập.
