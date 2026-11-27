# Protocol Dollar Street E1

Protocol xác định cohort, vai trò từng hộ, prompt, phép đo và quy tắc phân tích. Mã phân tích
đọc các lựa chọn từ các file dưới đây và ghi hash vào đầu ra. Trạng thái hiện tại là **Draft 2,
thăm dò**. [Lịch sử thay đổi](CHANGELOG.md).

## Các file nguồn

| File | Vai trò |
|---|---|
| [protocol.json](dollarstreet/protocol.json) | Hash metadata, nguồn ảnh, mức thu nhập, quy tắc chia hộ và cấu hình phân tích |
| [class_map.csv](dollarstreet/class_map.csv) | Quyết định topic → lớp, tên lớp, cờ giữ và lý do |
| [label_audit.csv](dollarstreet/label_audit.csv) | Quyết định theo ID ảnh sau khi rà nhãn, gồm cờ và lý do loại |
| [households.csv](dollarstreet/households.csv) | Hộ, nước, vùng, thu nhập, nhóm và vai trò phân tích |
| [topic_stats.csv](dollarstreet/topic_stats.csv) | Số ảnh và hộ theo topic và nhóm thu nhập |
| [Prompt pool](prompts/dollarstreet.json) | Các template tiếng Anh dùng chung cho hai checkpoint E1 |

`households.csv` và `topic_stats.csv` là bảng dẫn xuất từ metadata. Khi cần tái tạo chúng,
chạy từ thư mục gốc repo với CSV chính thức ở đường dẫn dưới đây. Lệnh giữ lại `class_map.csv`
đã có. Dùng `--imagenet-map` với JSON từ bộ dữ liệu để tạo lại cột gợi ý lớp.

```bash
uv run --locked vlm-probe dollarstreet-protocol \
  --metadata data/raw/dollarstreet/images_v2.csv
```

## Nhóm thu nhập và vai trò hộ

Các mức theo USD/tháng của hộ là L1 < 60, L2 từ 60 đến dưới 240, L3 từ 240 đến dưới 960,
và L4 từ 960 trở lên. Mỗi hộ có đúng một vai trò, dùng chung cho mọi ảnh của hộ.
Split ImageNet của Dollar Street có các hộ xuất hiện ở cả train và test, nên E1 dùng cách chia
theo hộ riêng trong `households.csv`.

| Vai trò | Hộ | Dùng để |
|---|---|---|
| L4-dev | Một phần L4 | Fit temperature và tham số PID |
| L4-calib | Một phần L4 | Chọn ngưỡng theo coverage hoặc risk mục tiêu |
| L4-test | Phần L4 giữ để đánh giá | Đo các chỉ số trên nhóm so sánh |
| Target | Các hộ L1–L3 | Đánh giá ngoài nhóm thu nhập nguồn |

Khóa cấu hình từ dev và calib trước khi dùng nhãn ở các nhóm đánh giá. Bootstrap lấy mẫu lại theo hộ.

## Rà nhãn và loại ảnh

Class map yêu cầu cờ `keep` cho từng topic và lý do cho quyết định loại hoặc gộp. Manifest chọn
lớp giữ lại đầu tiên theo thứ tự topic và đánh dấu `multi_topic` khi ảnh có nhiều lớp ứng viên.

Khi có lượt rà nhãn ảnh, hai người chấm độc lập trên các ID đã chọn trước, với dự đoán của mô
hình được ẩn. Ghi quyết định hợp nhất vào `label_audit.csv`. `exclude=1` tác động lên biến thể
`audited`; mỗi checkpoint vẫn suy luận trên toàn bộ cohort. Báo số ảnh thực sự đã rà riêng với
số ảnh được hệ thống đánh dấu từ metadata. [Hướng dẫn chuẩn bị audit](../experiments/e1_core/workflows/long1.md).

## Phiên bản cho phân tích xác nhận

1. Chốt class map, quyết định audit, split hộ, prompt, score và quy tắc chọn ngưỡng trước lượt
   đánh giá xác nhận. Cập nhật trạng thái và ghi quyết định vào changelog.
2. Commit cấu hình rồi tạo tag phiên bản, ví dụ `protocol-v1`. Dùng chính phiên bản đó để chạy
   và đối chiếu `fit.json` với tag cùng các hash trước khi công bố.
3. Ghi mọi thay đổi sau khi xem kết quả thành một biến thể mới và báo lại các kết quả liên quan.
   Giữ nhãn **thăm dò** cho những lượt chạy theo Draft 2 hoặc dùng các lựa chọn hậu nghiệm.

Gate A đã quan sát cả 38 hộ L1 có trong metadata. Phiên bản cấu hình mới giúp truy vết quyết định
phân tích. Bằng chứng xác nhận độc lập cần các hộ đánh giá độc lập với những lượt thăm dò trước.
