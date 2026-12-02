# Kiểm chứng

Phân biệt kiểm tra phần mềm, kiểm kê metadata và bằng chứng thực nghiệm. Các kiểm tra dưới
đây mô tả đầu vào đã dùng và phần pipeline được kiểm tra.

## Phần mềm và dữ liệu mẫu

| Kiểm tra | Bằng chứng |
|---|---|
| Pipeline tự động | `pytest` kiểm tra manifest, tạo run với encoder giả, cache, gộp lô và phân tích E1 trên dữ liệu tổng hợp. `ruff` kiểm tra mã nguồn và tests. |
| Forward pass thật | Hai [run smoke](../examples/smoke/README.md) dùng 20 ảnh gallery CIFAR-10 trên CPU với CLIP B/32 và SigLIP 2 B/16. Sai lệch logits dựng lại so với forward pass lần lượt khoảng 2,5 × 10⁻⁵ và 3,0 × 10⁻⁵. |
| Cache | Lượt CLIP B/32 đọc lại cache trúng 20/20 ảnh với embeddings giống lượt đầu. |
| Chạy trên Apple MPS | SigLIP 2 B/16 trên 20 ảnh smoke và prompt pool tiếng Anh có sai lệch forward check khoảng 1,0 × 10⁻⁵. |

Các run smoke kiểm tra việc tải checkpoint, mã hoá và đọc đầu ra. Tập ảnh nhỏ được chọn sẵn
và phục vụ phát triển phần mềm.

## Kiểm kê Draft 2

- Metadata v4 cung cấp 403 hộ. Cách chia theo ngưỡng thu nhập cho 38, 99, 118 và 148 hộ ở L1–L4.
  Class map Draft 2 giữ 5.210 ID ảnh từ 396 hộ trước khi đối chiếu tệp ảnh và rà nhãn.
- Đã đối chiếu năm ảnh trong shard `boat` của mirror Hugging Face theo ID, thu nhập và hộ với
  CSV chính thức. Kiểm tra này áp dụng cho shard và revision được lấy mẫu.
- Đã thử notebook chuẩn bị audit với metadata thật và JPEG mô phỏng. Lượt thử tạo 1.101 mục
  thuộc phạm vi rà L1/L4-test và manifest cohort 5.210 ID. Mức này kiểm tra luồng tạo bộ rà nhãn.
- `scripts/run_all.sh` chạy E1 từ dữ liệu gốc và đối chiếu từng bước với lượt chạy trong bài: file cohort
  trùng từng byte, embedding và dự đoán khớp trong ngưỡng sai số.

## Bằng chứng nghiên cứu

[Gate A](../experiments/gate_a/README.md) lưu các lượt thăm dò dùng ngưỡng GeoDE châu Âu.
[Reports](../reports/README.md) quy định đầu ra cần lưu cho đánh giá E1 trên Dollar Street.
Khi có lượt chạy E1, đối chiếu số ảnh và hộ thực tế với metadata, hash cấu hình, nguồn checkpoint
và biến thể phân tích trước khi đưa kết quả vào báo cáo.

[Lịch sử protocol](../protocol/CHANGELOG.md) ghi các phiên bản cohort và quy tắc chia hộ.
