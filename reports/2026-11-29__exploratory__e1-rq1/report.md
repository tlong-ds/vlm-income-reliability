# E1 RQ1 · Confidence phân biệt đúng và sai theo nhóm thu nhập

**Kết luận thăm dò.** Với cùng 5.171 ảnh Dollar Street v4, confidence phân biệt dự đoán đúng và sai kém hơn ở L1 so với L4-test trên cả hai checkpoint.
Chênh lệch AUROC_f là **−0,125 với SigLIP 2 B/16** và **−0,115 với CLIP ViT-L/14**, với cả hai khoảng tin cậy 95% theo hộ nằm dưới 0.
Kết quả cho thấy xu hướng lặp lại qua hai mô hình trên cùng tập hộ đã khảo sát.
Cả 38 hộ L1 từng xuất hiện ở Gate A, nên cần hộ mới để kiểm chứng độc lập.

## Bảng kết quả chính

| Mô hình | Chỉ số | L4-test | L1 | L1 trừ L4-test | CI 95% của chênh lệch |
|---|---|---:|---:|---:|---:|
| SigLIP 2 B/16 | Accuracy | 92,0% | 55,4% | −36,6 điểm % | [−41,5 đến −31,6] điểm % |
| SigLIP 2 B/16 | AUROC_f | 0,915 | 0,791 | −0,125 | [−0,173 đến −0,071] |
| CLIP ViT-L/14 | Accuracy | 92,2% | 56,9% | −35,3 điểm % | [−40,2 đến −30,3] điểm % |
| CLIP ViT-L/14 | AUROC_f | 0,940 | 0,825 | −0,115 | [−0,161 đến −0,073] |

L4-test có **678 ảnh từ 48 hộ**, với **624 đúng / 54 sai** cho SigLIP 2 và **625 đúng / 53 sai** cho CLIP.
L1 có **415 ảnh từ 38 hộ**, với **230 đúng / 185 sai** cho SigLIP 2 và **236 đúng / 179 sai** cho CLIP.
Mỗi chênh lệch trong bảng có **2.000/2.000 lượt bootstrap hợp lệ**.

Bảng dùng toàn bộ ảnh còn lại sau xử lý trùng (`all`), gộp các lớp (`pooled`) và dùng điểm softmax lớn nhất (MSP).
AUROC_f đo xác suất một dự đoán đúng có confidence cao hơn một dự đoán sai, tính nửa điểm nếu hai giá trị bằng nhau.
CI 95% lấy mẫu lại theo hộ với seed 0 và giữ cố định cấu hình confidence đã fit.

## Đối chiếu với chuyển ngưỡng và thành phần lớp

- **RQ2 · Chuyển ngưỡng.** Dùng ngưỡng riêng của mỗi mô hình chọn trên L4-calib với mức giữ lại mục tiêu 80%, tỷ lệ sai trong số dự đoán được giữ tăng **16,3 điểm phần trăm** với SigLIP 2 và **14,6 điểm phần trăm** với CLIP khi chuyển sang L1.
  Tỷ lệ giữ lại giảm từ **79,6% xuống 43,4%** và từ **79,8% xuống 46,0%**, tương ứng.
- **RQ3 · Thành phần lớp.** Sau lọc theo metadata và giới hạn ở 15 lớp chung, chênh lệch AUROC_f vẫn âm ở cả hai mô hình (**−0,142** với SigLIP 2 và **−0,120** với CLIP).
  Kết quả hiện có dùng cờ nhiều topic từ metadata.
  Phần kết luận sau rà nhãn thủ công chờ phiếu chấm đã thống nhất và số ảnh đã rà theo từng nhóm.

## Tái lập trên CPU

Tái lập bằng `vlm-probe analyze` trên macOS arm64, với Python 3.11.15, NumPy 2.4.6 và mã nguồn tại commit `722d8b1`.
Hai run khớp thứ tự 5.171 ảnh, SHA-256 ảnh, nhãn, hộ, tập lớp và prompt.
Sáu mã băm protocol cũng khớp với bản xuất của nhóm.
Lượt chạy dùng cùng Draft 2, seed 0 và 2.000 lượt bootstrap theo hộ.

| Mô hình | Δ AUROC_f gốc | Δ AUROC_f trên CPU | CI 95% trên CPU |
|---|---:|---:|---:|
| SigLIP 2 B/16 | −0,124595867 | −0,124595867 | [−0,173055864 đến −0,071379950] |
| CLIP ViT-L/14 | −0,114875375 | −0,114875375 | [−0,161067768 đến −0,073171276] |

Số ảnh, hộ, dự đoán đúng/sai, lớp và lượt bootstrap hợp lệ khớp chính xác trong cả bốn CSV.
Trong 2.388 dòng đối chiếu, **246 ô số lệch quá `1e-10`** gồm 156 ô trong `gaps.csv` và 90 ô trong `summary.csv`.
Sai số tuyệt đối lớn nhất là **0,0001895903**, ở cận trên CI của chênh lệch risk CLIP giữa L2 và L4-test tại mức giữ lại khoảng 90%.

- **RQ1.** Accuracy, AUROC_f và CI của các so sánh chính khớp trong ngưỡng `1e-10`.
- **RQ2.** Risk và coverage tại ngưỡng L4-calib khớp ở độ chính xác báo cáo.
  Ở phép đo gần 90% coverage của SigLIP 2 trên L4-test, cận trên CI của risk đổi từ **0,0597745** thành **0,0598056**.
  Kết luận về chuyển ngưỡng giữ nguyên.
- **RQ3.** Các chênh lệch AUROC_f và CI sau lọc metadata, trên lớp chung và sau chuẩn hóa theo lớp đều khớp trong ngưỡng `1e-10`.
  Rà nhãn thủ công vẫn chờ dữ liệu đã thống nhất.

Lượt CPU tái lập kết luận chính của RQ1 trên cùng embeddings và cùng tập hộ.
Lệnh chạy, log, CSV tái lập và danh sách các ô sai khác được lưu trong `outputs/e1-cpu-verification/`.

## Truy vết

Đối chiếu chênh lệch và CI từ `gaps.csv`, giá trị từng nhóm từ `summary.csv`, số hộ và số đúng/sai từ `groups.csv`, và phạm vi loại ảnh từ `exclusions.csv`.
Sáu mã băm protocol trong `fit.json` khớp với snapshot `c9bdfa100011` và các tệp protocol hiện tại.
Trường Git commit trong bản xuất `fit.json` để trống.
Bảng chính giữ số gốc từ Drive và đã được đối chiếu với kết quả CPU.

- [Gaps CSV](https://drive.google.com/file/d/1Bsv_SgqnQeFwZNeO113HWsqWVkfFurq7/view) · [Summary CSV](https://drive.google.com/file/d/1_zCuccoQpYqqWHIjohy-FCIui4vIZjL8/view) · [Groups CSV](https://drive.google.com/file/d/1hHAZEga_RBUx-q6H525foYufDQwqYjFp/view) · [Exclusions CSV](https://drive.google.com/file/d/12_NPZCYRPLwC6M_sWgrXc-Vlkt0a4CCE/view) · [Fit JSON gốc](https://drive.google.com/file/d/12cUfOoyI-jVl4ZaG45xoCdfEp_noqrht/view)
- [Run SigLIP 2](https://drive.google.com/drive/folders/1Yv_5HuOyDRBIuNc36GNKXgfTd45RMzbj) · [Run CLIP](https://drive.google.com/drive/folders/1va3-ZJYRYQftKiR3rsaLAS8uZSjQX0DN) · [Biểu đồ risk–coverage sau lọc metadata](https://drive.google.com/file/d/1mL-oyoud8ANcEnKXmgtsgr2M9UMkpr3l/view)
