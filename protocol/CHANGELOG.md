# Protocol changelog

Mỗi thay đổi sau freeze là một biến thể phải báo cáo (proposal v3 §7).

## Draft — 24/11/2026 (chưa freeze)

Các giá trị dưới đây là **mặc định tạm** do refactor đặt ra để pipeline chạy được; nhóm cần
xác nhận hoặc sửa trước khi tag `protocol-v1`.

| Quyết định | Giá trị tạm | Trạng thái |
|---|---|---|
| Hộ | cột `place` của `images_v2.csv` (mỗi place một thu nhập, một nước) | kiểm tra trên metadata: đúng |
| Ảnh | `type = image`; bỏ 6.598 dòng video | |
| Mức thu nhập | Tứ phân vị theo hộ trên 403 hộ có ảnh. Cut points 160 / 475,77 / 1.628,5 USD/tháng → 101 / 100 / 101 / 101 hộ | **mở**, xem bên dưới |
| Vai trò L4 | dev 0,34 / calib 0,33 / test 0,33, phân tầng theo `region`, seed 20261124 → 35 / 32 / 34 hộ | tạm |
| Prompt pool | 3 template tiếng Anh của runner cũ | tạm; chốt pool trước freeze |
| Score | msp, entropy, margin, agreement, pid | theo proposal E1 |
| Temperature | chọn trên L4-dev theo NLL, lưới 0,25–8 | tạm |
| Threshold | coverage 0,8; coverage 0,5; risk 0,2 (chọn trên L4-calib) | tạm |
| Loại mẫu | `multi_topic` và `label_audit` (`exclude=1`) ở biến thể `audited` | theo proposal |
| Class control | lớp có ≥ 2 đúng và ≥ 2 sai ở cả hai nhóm | tạm |
| Bootstrap | 2.000 lượt theo hộ, seed 0 | tạm |
| Class map | 221 topic, `keep` trống | **cần audit** |

### Câu hỏi mở

- **Gate A dùng quy tắc nào?** Proposal ghi pilot quan sát 38 hộ L1. Tứ phân vị theo hộ trên
  toàn bộ metadata cho 101 hộ L1, nên pilot đã dùng cách chia hoặc tập con khác. Ghi quy tắc
  của Gate A vào `experiments/gate_a/` rồi chọn quy tắc cho `protocol-v1`.
- Có kiểm soát trong cùng nước (within-country) không, và với ngưỡng số hộ nào.
