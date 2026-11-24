# E3 — semantic diagnostic

Functional labels, paraphrase, 2×2 template × class-name Anh/Việt, source-only image prototypes
(proposal v3 §6). Chỉ so khi task/label mapping tương đương; báo absolute L1/L4 risk, AUROC_f,
accuracy và matched-coverage risk. Gap thu hẹp vì L4 xấu đi không gọi là mitigation;
target-supervised head chỉ là oracle.

Trạng thái: chưa bắt đầu.

- Mỗi biến thể nhãn/prompt là **một prompt pool** trong `protocol/prompts/` (và tên lớp `vi` trong
  `class_map.csv` nếu cần); chạy `vlm-probe run --prompts <pool>` trên cùng manifest với cùng
  `--cache-dir` thì ảnh không bị mã hoá lại. `analyze` kiểm tra run dùng đúng pool của
  protocol, nên mỗi biến thể cần một protocol folder hoặc sửa `prompts` có ghi CHANGELOG.
- Script nhãn chức năng cũ (`scripts/make_function_labels.py`) chưa có source trong git; xem
  [gate_a/README.md](../gate_a/README.md).
