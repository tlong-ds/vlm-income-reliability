# Protocol changelog

Mỗi thay đổi sau freeze là một biến thể phải báo cáo (proposal v3 §7).

## Draft 2 — 24/11/2026 (chưa freeze): theo quy tắc của Gate A

Đọc code pilot ([experiments/gate_a/](../experiments/gate_a/README.md)) cho thấy proposal dùng các
quy tắc dưới đây; protocol chuyển sang chúng để L1–L4 khớp nghĩa trong proposal.

| Quyết định | Draft 1 | Draft 2 (hiện tại) |
|---|---|---|
| Mức thu nhập | Tứ phân vị theo hộ (101/100/101/101 hộ) | Ngưỡng Gapminder cố định 60 / 240 / 960 USD/tháng → **38 / 99 / 118 / 148 hộ**, đúng 38 hộ L1 của proposal |
| Vai trò L4 | 35 / 32 / 34 hộ | 50 / 48 / 50 hộ dev / calib / test (cùng tỉ lệ, seed, phân tầng theo vùng) |
| Nguồn ảnh | chưa có | HF `iamshnoo/dollarstreet` @ `57026cad…`, byte gốc; id, thu nhập, hộ khớp `images_v2.csv` |
| Class map | 221 topic, `keep` trống | 19 topic → 17 lớp theo `DS_TOPIC_TO_CLASS` của Gate A (ba topic đèn gộp `light_fixture`), tên en/vi từ `geode_labels.csv`. `keep=0`: ba ánh xạ Gate A đánh dấu đáng ngờ (`dustbin`, `religious_building`, `backyard`) và mọi topic khác (chưa audit) |

Kiểm lại `images_v2.csv` theo đúng điều kiện tạo manifest (`type=image`, có ít nhất một topic
`keep=1`, trước khi kiểm tra file tải và audit): **5.210 ID / 396 hộ**. L1 có 415 ảnh / 38 hộ,
L4 có 2.061 ảnh / 145 hộ, trong đó L4-test có 686 ảnh / 48 hộ. Số hộ ở dòng “Vai trò L4”
của bảng trên là phân bổ trước khi lọc theo topic.

**Vẫn là bản nháp:** class map chưa được hai người audit (chỉ chép quyết định của pilot), chưa
audit nhãn ảnh, và các giá trị tạm của Draft 1 bên dưới chưa được nhóm xác nhận. Kết quả chạy
trên Draft 2 là exploratory.

## Draft 1 — 24/11/2026 (chưa freeze)

Mặc định tạm do refactor đặt để pipeline chạy được; nhóm cần xác nhận hoặc sửa trước khi tag
`protocol-v1`.

| Quyết định | Giá trị tạm | Trạng thái |
|---|---|---|
| Hộ | cột `place` của `images_v2.csv` (mỗi place một thu nhập, một nước) | kiểm tra trên metadata: đúng |
| Ảnh | `type = image`; bỏ 6.598 dòng video | |
| Vai trò L4 | dev 0,34 / calib 0,33 / test 0,33, phân tầng theo `region`, seed 20261124 | tạm |
| Prompt pool | 3 template tiếng Anh của runner cũ | tạm; chốt pool trước freeze |
| Score | msp, entropy, margin, agreement, pid | theo proposal E1 |
| Temperature | chọn trên L4-dev theo NLL, lưới 0,25–8 | tạm |
| Threshold | coverage 0,8; coverage 0,5; risk 0,2 (chọn trên L4-calib) | tạm |
| Loại mẫu | `multi_topic` và `label_audit` (`exclude=1`) ở biến thể `audited` | theo proposal |
| Class control | lớp có ≥ 2 đúng và ≥ 2 sai ở cả hai nhóm | tạm |
| Bootstrap | 2.000 lượt theo hộ, seed 0 | tạm |

### Câu hỏi mở

- Có mở rộng class map ngoài 19 topic của Gate A không (proposal yêu cầu audit topic→class
  trước inference). Mở rộng sau khi đã xem kết quả là một biến thể phải báo cáo.
- Có kiểm soát trong cùng nước (within-country) không, và với ngưỡng số hộ nào.
