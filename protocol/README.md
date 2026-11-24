# Protocol

Mọi lựa chọn ảnh hưởng tới phân tích xác nhận (confirmatory) nằm ở đây, **không nằm trong code
hay notebook**. Proposal v3 §7: chốt class mapping, prompt/score functions, calibration và
coverage targets trước phân tích xác nhận; báo đầy đủ biến thể đã thử.

Trạng thái hiện tại: **draft, chưa freeze**. Xem [CHANGELOG.md](CHANGELOG.md).

## File

| File | Ai sửa | Nội dung |
|---|---|---|
| `dollarstreet/protocol.json` | nhóm | Quy tắc: hash metadata, cách chia mức thu nhập, chia vai trò hộ L4, prompt pool, cấu hình phân tích E1 |
| `dollarstreet/class_map.csv` | 2 người audit | topic → `class_id`, tên `en`/`vi`, `keep` (1/0), `reason`. Nhiều topic cùng `class_id` = gộp lớp |
| `dollarstreet/label_audit.csv` | 2 người audit | Theo ảnh: cờ của từng người, `exclude=1` để loại ở biến thể `audited` |
| `dollarstreet/households.csv` | sinh tự động | Hộ → nước, vùng, thu nhập, mức (L1–L4), vai trò (`dev`/`calib`/`test`/`target`) |
| `dollarstreet/topic_stats.csv` | sinh tự động | Số ảnh/hộ theo mức của mỗi topic, tỉ lệ ảnh multi-topic, gợi ý từ map ImageNet chính thức |
| `prompts/dollarstreet.json` | nhóm | Template theo ngôn ngữ cho E1 |

Sinh lại các file tự động (không đụng `class_map.csv` đã có):

```bash
uv run vlm-probe dollarstreet-protocol --metadata data/raw/dollarstreet/images_v2.csv \
  --imagenet-map data/raw/dollarstreet/dataset_dollarstreet/topics_to_imagenet_classes_map.json
```

## Vai trò dữ liệu

| Vai trò | Hộ | Dùng để |
|---|---|---|
| `dev` | một phần L4 | Chọn temperature và tham số PID |
| `calib` | một phần L4 | Chọn threshold (theo coverage hoặc risk mục tiêu) |
| `test` | một phần L4 | Chỉ đánh giá (nguồn) |
| `target` | toàn bộ L1–L3 | Chỉ đánh giá (đích). Không dùng nhãn target để hiệu chỉnh |

Chia theo **hộ**, không theo ảnh. Split train/test ImageNet chính thức của Dollar Street dùng
chung hộ giữa hai phần (403 hộ ở cả hai), nên không dùng được cho mục đích này.

## Audit

- `class_map.csv`: mọi topic phải có `keep` = 1 hoặc 0 trước khi tạo manifest; `reason` cho
  mọi topic bị loại hoặc gộp. Proposal yêu cầu audit topic→class **trước inference**.
- `label_audit.csv`: hai người chấm độc lập, **không xem dự đoán của model**. Ảnh có
  nhiều topic thuộc các lớp khác nhau được đánh dấu `multi_topic` tự động trong manifest.
- Phân tích báo tỉ lệ loại theo L1–L4 (`exclusions.csv`), cả trước và sau audit.

## Freeze

1. Audit xong, cập nhật `status` trong `protocol.json`, ghi CHANGELOG.
2. `git tag protocol-v1 && git push origin protocol-v1`.
3. Chạy phân tích xác nhận. `vlm-probe analyze` ghi hash mọi file protocol và `git describe`
   vào `fit.json`; báo cáo nào không truy được về một tag là exploratory.
4. Sửa sau freeze → mục mới trong CHANGELOG + tag mới (`protocol-v2`); báo cả hai kết quả.
