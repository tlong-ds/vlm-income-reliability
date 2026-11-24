# Experiments

Mỗi thư mục là một track của proposal v3. Code dùng chung nằm trong `src/vlm_probe/`; ở đây chỉ
có lệnh chạy, notebook/script riêng của track và ghi chú.

| Thư mục | Vai trò | Trạng thái |
|---|---|---|
| [gate_a/](gate_a/README.md) | Pilot tháng 11, **exploratory** | Đã đưa vào nguyên trạng từ Drive (không ảnh, không embedding) |
| [e1_core/](e1_core/README.md) | E1, phạm vi nộp môn (RQ1–RQ3) | Có notebook Colab/Kaggle và pipeline phân tích. Repo chưa có kết quả E1 đầy đủ, protocol vẫn là draft. |
| [e2_geometry/](e2_geometry/README.md) | Phân tích hình học | Để sau phần nộp E1 |
| [e3_semantic/](e3_semantic/README.md) | Chẩn đoán nhãn/ngôn ngữ | Để sau phần nộp E1 |

## Quy tắc

- **Exploratory vs confirmatory.** Kết quả chỉ là confirmatory khi chạy trên protocol đã tag
  (`protocol-v1`, ...). `fit.json` ghi `git describe` và hash các file protocol; report không
  truy được về một tag thì ghi rõ là exploratory.
- **Không chỉnh protocol theo kết quả.** Đổi prompt, score, threshold hay class map sau khi xem
  kết quả target là một biến thể mới: ghi `protocol/CHANGELOG.md` và báo cáo cả hai.
- **Output lớn ở Drive, bảng nhỏ ở `reports/`.** Run (`embeddings.npz`, ...) và thư mục
  `analyze` để ở Drive của nhóm; chỉ copy bảng/hình dùng trong báo cáo vào `reports/`.
- **Tên run:** `<config>__<dataset>__<pool>`, ví dụ `siglip2_b16__dollarstreet__en3`. Một run cho
  mỗi (checkpoint, dataset, prompt pool), chứa mọi ảnh; không chạy riêng từng split.
