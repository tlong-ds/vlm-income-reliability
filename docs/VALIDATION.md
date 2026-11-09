# Trạng thái kiểm chứng

Kiểm tra trong repo mới ngày 07/11/2026, macOS arm64, Python 3.11.13.

| Hạng mục | Trạng thái |
|---|---|
| Cài môi trường | `uv sync --locked --python 3.11` thành công; `.python-version` chọn Python 3.11 |
| Test hiện có | `uv run --locked pytest -q`: 16 passed (09/11/2026) |
| Lint | `uv run --locked ruff check src tests`: passed |
| CLI | `uv run --locked vlm-probe --help` thành công |
| Notebook | Code cell parse được; không có output hoặc execution count được lưu |
| Dữ liệu smoke | Tải và validate 20 ảnh gallery CIFAR, 10 lớp thành công |
| CLIP thật | CPU, `outputs/clip-smoke`, trạng thái complete; 12 điều kiện, 240 dự đoán |
| Audit smoke | 12 ma trận score 20×10 hữu hạn; argmax khớp CSV |
| Link tài liệu | Các link Markdown nội bộ trỏ tới file tồn tại |
| Đầu ra cho selector | CLIP B/32 và SigLIP 2 B/16, CPU, smoke 20 ảnh, đều complete; `text_embeddings.npy`, `text_index.json`, `model_meta.json` khớp `scores.npz`; logits dựng lại lệch forward pass của model 2,5e-5 (CLIP) và 3,0e-5 (SigLIP 2) |
| Cache embedding | Smoke CLIP: run có cache, đọc lại cache và không cache cho embedding và điểm giống hệt (lệch 0); test tự động cho chạy tiếp sau khi bị ngắt và vô hiệu hoá khi đổi revision/ảnh |
| Loader | `vlm_probe.run_io.load_run` đọc được hai run mẫu trong `examples/smoke/` và có test từ chối run chưa complete hoặc sai shape |
| Config checkpoint mới | `clip_b16`, `clip_l14`, `siglip2_l16`, `siglip2_so400m14`: chỉ kiểm tra tải được `config.json` và processor đúng revision; chưa chạy suy luận |

## Phạm vi

Mã nguồn, tests và checkpoint config tái sử dụng từ khung suy luận đã có trong workspace; chỉ chuẩn hoá dòng trống cuối file Python, kiểm tra AST xác nhận logic không đổi. Project/package metadata, notebook path và tài liệu được điều chỉnh cho repo mới. Lockfile chỉ đổi tên package nội bộ, không đổi phiên bản dependency.

Các test kiểm tra paired comparison, metric khi dự đoán lệch lớp, cấu trúc prompt và phát hiện lỗi manifest/hash. Đây không phải test cho selector, PID hoặc AURC vì các thành phần đó chưa được triển khai.

Chưa kiểm chứng notebook trên Colab/Kaggle, chưa chạy GPU, chưa đo VRAM/thời gian của bốn checkpoint mới, chưa tải đầy đủ dữ liệu nghiên cứu, chưa có split đã rà nhãn và chưa tái lập kết quả paper. Smoke dùng ảnh gallery chọn sẵn, không dùng để kết luận về độ tin cậy hoặc văn hoá Việt. Output và ảnh smoke nằm ngoài Git; run smoke thực hiện trước initial commit và trước bước chuẩn hoá dòng trống cuối file, nên provenance chưa có commit ID và hash mã thuộc trạng thái trước chuẩn hoá; AST đã xác nhận logic không đổi.
