# Gate A — pilot tháng 11 (exploratory)

**Code và kết quả chưa có trong repo.** Cần đưa vào nguyên trạng (notebook, script, bảng kết quả,
cấu hình) từ nơi đã chạy (Colab/Kaggle/máy cá nhân) trước khi làm tiếp E1.

## Proposal v3 ghi nhận

- SigLIP 2 B/16: giữ threshold chọn ở L4 làm retained-error risk ở L1 tăng 22,8 điểm phần trăm.
- GeoDE: aggregate drift gần 0.
- Geometry (E2): chưa thêm giá trị dự báo đáng kể ở cả hai checkpoint.
- Đã dùng cả 38 hộ L1 hiện có; kết quả sau này trên cùng hộ là robustness, không phải
  independent validation.

## Cần ghi lại khi đưa code vào

- Cách chia mức thu nhập và tập hộ. Proposal nói 38 hộ L1, còn tứ phân vị theo hộ trên toàn bộ
  `images_v2.csv` cho 101 hộ L1 ([protocol/CHANGELOG.md](../../protocol/CHANGELOG.md)).
- Lớp/topic đã dùng, prompt, score, cách chọn threshold, split nguồn.
- Script nhãn chức năng `scripts/make_function_labels.py`: chỉ còn file `.pyc` (18/11) trong
  `scripts/__pycache__/` của một máy, không có source trong git.

Không sửa code Gate A để khớp pipeline mới; nó là bằng chứng gợi ý, giữ như đã chạy.
