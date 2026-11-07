# Trạng thái kiểm chứng

Kiểm tra trong repo mới ngày 07/11/2026, macOS arm64, Python 3.11.13.

| Hạng mục | Trạng thái |
|---|---|
| Cài môi trường | `uv sync --locked --python 3.11` thành công; `.python-version` chọn Python 3.11 |
| Test hiện có | `uv run --locked pytest -q`: 4 passed |
| Lint | `uv run --locked ruff check src tests`: passed |
| CLI | `uv run --locked vlm-probe --help` thành công |
| Notebook | Code cell parse được; không có output hoặc execution count được lưu |
| Dữ liệu smoke | Tải và validate 20 ảnh gallery CIFAR, 10 lớp thành công |
| CLIP thật | CPU, `outputs/clip-smoke`, trạng thái complete; 12 điều kiện, 240 dự đoán |
| Audit smoke | 12 ma trận score 20×10 hữu hạn; argmax khớp CSV |
| Link tài liệu | Các link Markdown nội bộ trỏ tới file tồn tại |

## Phạm vi

Mã nguồn, tests và checkpoint config tái sử dụng từ khung suy luận đã có trong workspace; chỉ chuẩn hoá dòng trống cuối file Python, kiểm tra AST xác nhận logic không đổi. Project/package metadata, notebook path và tài liệu được điều chỉnh cho repo mới. Lockfile chỉ đổi tên package nội bộ, không đổi phiên bản dependency.

Các test kiểm tra paired comparison, metric khi dự đoán lệch lớp, cấu trúc prompt và phát hiện lỗi manifest/hash. Đây không phải test cho selector, PID hoặc AURC vì các thành phần đó chưa được triển khai.

Chưa chạy lại SigLIP2 trong repo mới; chưa kiểm chứng notebook trên Colab/Kaggle, chưa tải đầy đủ dữ liệu nghiên cứu, chưa có split đã rà nhãn và chưa tái lập kết quả paper. Smoke dùng ảnh gallery chọn sẵn, không dùng để kết luận về độ tin cậy hoặc văn hoá Việt. Output và ảnh smoke nằm ngoài Git; run smoke thực hiện trước initial commit và trước bước chuẩn hoá dòng trống cuối file, nên provenance chưa có commit ID và hash mã thuộc trạng thái trước chuẩn hoá; AST đã xác nhận logic không đổi.
