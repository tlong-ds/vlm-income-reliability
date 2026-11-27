# Kết quả và quy ước báo cáo

Kết quả E1 được công bố ở đây dưới dạng bảng, hình và mô tả có thể truy vết. Thư mục hiện chứa
quy ước báo cáo. Các kết quả đã lưu từ pilot trước E1 nằm trong [Gate A](../experiments/gate_a/README.md).

## Mỗi báo cáo cần gì

Dùng một thư mục `<YYYY-MM-DD>__<protocol-tag-hoặc-exploratory>__<mô-tả>/` cho mỗi phân tích.

| Nội dung | Dùng để |
|---|---|
| Bảng chính và hình risk–coverage | Báo accuracy, AUROC_f, risk và coverage, cùng chênh lệch L1 − L4-test và CI theo hộ |
| `gaps.csv`, `groups.csv`, `exclusions.csv` | Đối chiếu cỡ hiệu ứng, số hộ, số đúng/sai và phạm vi lọc |
| `fit.json` nguyên bản | Nhận diện cấu hình, hash protocol, ngưỡng, phiên bản checkpoint và bootstrap |
| Báo cáo ngắn | Ghi phạm vi audit, cohort, biến thể dùng cho từng bảng/hình và liên kết tới run gốc |

Giữ ảnh, cache, trọng số và embeddings ở nơi lưu dữ liệu/lượt chạy. Liên kết trong báo cáo cần
dẫn tới đúng thư mục chứa `run.json` và embeddings đã dùng. Ghi caption theo đúng biến thể
`all` hoặc biến thể lọc. [Hướng dẫn đọc đầu ra E1](../experiments/e1_core/README.md#đọc-đầu-ra-của-analyze).
