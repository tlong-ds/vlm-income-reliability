# Trang · Kiểm tra việc chuyển ngưỡng abstention

**Câu hỏi** là khi giữ nguyên ngưỡng chọn trên L4-calib và chuyển sang L1, tỷ lệ dự đoán được
giữ lại (coverage) và tỷ lệ sai trong các dự đoán giữ lại (risk) thay đổi bao nhiêu.
**Đầu ra** gồm bảng chuyển ngưỡng, hình risk–coverage và đoạn diễn giải. Phần này chạy trên CPU.

## Việc làm ngay với kết quả SigLIP 2

Mở `fit.json`, `gaps.csv` và `summary.csv` trong [analysis/](https://drive.google.com/drive/folders/1tPUfzkgFtXPFaSjRFTUcdpYzoyQSabO5).
Dùng [biểu đồ chính L1–L4-test](https://drive.google.com/file/d/1G4kh0tQwLisbflFM-PeUuVmdeSM1EMu1/view)
cho biến thể `all`. Hai chấm đánh dấu nơi cùng ngưỡng MSP từ L4-calib hoạt động ở mỗi nhóm.
Mã Matplotlib `plot_e1_siglip2.py` đặt cạnh hình.

## Lập bảng và diễn giải

1. Với mỗi run, lấy ngưỡng từ `fit.json` theo `runs[run].variants.all.thresholds.msp.coverage_0.8`.
   Từ `gaps.csv`, chọn `variant=all`, `analysis=pooled`, `target=L1`, `score=msp`, lấy hai dòng
   `coverage_0.8_coverage` và `coverage_0.8_risk`. Báo giá trị trên L4-test, L1, chênh lệch
   L1 − L4-test và CI bootstrap theo hộ. Ngưỡng được chọn riêng cho mỗi checkpoint. Nếu điểm
   MSP đồng hạng khiến không có ngưỡng thỏa mục tiêu với tập giữ lại khác rỗng, báo ngưỡng và
   các số đo liên quan là không xác định.
2. Dùng các cặp `coverage_at_<c>` và `risk_at_<c>` trong `summary.csv` cho L4 và L1 để so sánh
   tại các mốc 0,5, 0,7 và 0,9. Hiển thị coverage thực đạt ở từng nhóm vì các điểm có thể lệch
   nhẹ do cỡ mẫu hoặc đồng hạng. Đối chiếu với bảng accuracy và AUROC_f của Tuấn khi diễn giải.
3. Dùng `siglip2_l1_l4_risk_coverage.png` để minh hoạ bảng chính. Hình `risk_coverage.png` có
   sẵn từ `analyze` dùng biến thể lọc, nên ghi rõ cohort trong chú thích nếu đưa vào phân tích
   độ nhạy. Dùng `plot_e1_siglip2.py --help` để biết cách dựng lại hình chính từ embeddings và fit.
4. Bàn giao code dựng bảng/hình, bảng chuyển ngưỡng và đoạn kết luận có cỡ chênh lệch và CI.
   Các phép đo ở cùng ngưỡng cho biết điều gì xảy ra khi triển khai ngưỡng nguồn. Đọc risk ở
   coverage tương đương cùng accuracy và AUROC_f để đánh giá các nguyên nhân khả dĩ.

## Kiểm tra nhãn khi còn thời gian

Cùng Hoà chọn trước một mẫu nhỏ, ví dụ 20 ảnh mỗi nhóm L1 và L4-test, phủ nhiều lớp nếu có thể.
Chấm độc lập và ghi rõ phạm vi đã xem. Dùng các ca để mô tả vấn đề nhãn hoặc minh hoạ giới hạn.
Báo cáo kết quả chính theo nhãn của class map hiện tại. Nếu chỉ có bộ lọc `multi_topic`, ghi rõ
đó là lọc theo metadata và số ảnh đã được người chấm thực tế. Khi chưa có lượt chấm nào, viết
thẳng giới hạn này trong Methods/Limitations.

## Rubric dùng cho phần rà ảnh bổ sung

Sao chép `review.csv` thành file riêng `review_a.csv`. Dùng `queue.csv` để mở ảnh theo ID và
điền đúng một cờ cho mỗi hàng. Ghi `note` cho ca cần giải thích hoặc xem ảnh gốc.

| Cờ | Dùng khi |
|---|---|
| `ok` | Nhãn ứng viên mô tả hợp lý đối tượng chính nhìn thấy. |
| `mismatch` | Đối tượng chính nhìn rõ và nhãn ứng viên sai. |
| `ambiguous` | Ảnh hoặc định nghĩa lớp khiến đánh giá nhãn thiếu chắc chắn. |
| `multi_topic` | Nhiều đối tượng chính thuộc các lớp ứng viên khác nhau khiến việc dùng một nhãn trở nên mơ hồ. |
| `unreadable` | Ảnh gốc thiếu, hỏng hoặc thực tế không thể quan sát để chấm. |

Ảnh xem trước có cạnh dài tối đa 1.024 px. Nếu preview trống hoặc thiếu chi tiết, yêu cầu Long1
mở ảnh gốc theo ID trước khi chốt cờ. Một vật phụ xuất hiện trong nền có thể vẫn đi với `ok`.

## Đối chiếu nếu dùng hai phiếu độc lập

1. Bàn giao `review_a.csv` và tên bộ audit sau khi hoàn thành. Mỗi ID trong phạm vi có đúng một
   cờ. Hoà giữ cờ A và B khi gộp, rồi hai người xem lại những hàng có `exclude` trống.
2. Ghi quyết định chung `exclude=0` nếu giữ ảnh, `exclude=1` nếu loại ảnh ở biến thể audited.
   Ghi lý do vào `note`. Nếu bất đồng còn mở, mời một thành viên khác phân xử theo rubric trong
   khi kết quả model vẫn chưa được dùng.
3. Nếu nhóm cần một biến thể human review, bàn giao CSV đã duyệt cùng rubric cho Long1 và Tuấn. Lưu các bản reviewer
   gốc trong thư mục audit của nhóm. Giữ cả hàng `ok` để biết chính xác ảnh nào đã được audit.
