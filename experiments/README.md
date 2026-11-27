# Thí nghiệm

E1 là thí nghiệm chính của đồ án Computer Vision. Các kết quả trong repo được đọc theo
nguồn dữ liệu, cohort, checkpoint và phiên bản protocol của từng lượt chạy.

| Thí nghiệm | Câu hỏi và trạng thái |
|---|---|
| [E1 · Dollar Street](e1_core/README.md) | Đo error ranking và chuyển ngưỡng giữa L4 và L1. Notebook và phân tích đã triển khai. Draft 2 đang ở giai đoạn thăm dò. |
| [Gate A](gate_a/README.md) | Pilot đã lưu kết quả. Các run lưu trữ chọn ngưỡng trên GeoDE châu Âu, khác nguồn ngưỡng của E1. |
| [E2 · Hình học embedding](e2_geometry/README.md) | Hướng mở rộng sau E1 về khả năng phân tách lớp và alignment. |
| [E3 · Nhãn và ngôn ngữ](e3_semantic/README.md) | Hướng mở rộng sau E1 về cách đặt tên lớp và prompt. |

[Pilot concept frequency](../docs/proposal/concept_frequency_feasibility.md) đánh giá khả thi
cho hướng bài báo sau môn. Kế hoạch này dùng checkpoint và bảng tần suất khớp corpus pretraining.

## Quản lý lượt chạy

Đặt tên run theo `<config>__<dataset>__<pool>`, ví dụ
`siglip2_b16__dollarstreet__en3`. Mỗi run E1 chứa một checkpoint và toàn bộ cohort đã chốt.
Lưu run và đầu ra phân tích đầy đủ trên Drive. Lưu bảng, hình và thông tin truy vết trong
[reports](../reports/README.md).

Đọc [protocol](../protocol/README.md) trước khi cập nhật class map, prompt, score hay ngưỡng.
Mỗi thay đổi sau khi xem nhóm đánh giá được ghi lại như một biến thể thăm dò mới.
