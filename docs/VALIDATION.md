# Trạng thái kiểm chứng

## Refactor sang v3 — 24/11/2026, macOS arm64, Python 3.11, CPU

| Hạng mục | Trạng thái |
|---|---|
| Test | `uv run --locked pytest -q`: 34 passed |
| Lint | `uv run --locked ruff check src tests`: passed |
| Inference không đổi | CLIP B/32, pool mặc định, 20 ảnh smoke: embedding ảnh và text giống hệt `examples/smoke/clip_b32` (lệch 0), prediction mọi điều kiện giống hệt; `forward_check` lệch 2,5e-5 |
| Prompt pool từ file | SigLIP 2 B/16 với `protocol/prompts/dollarstreet.json` (3 template Anh) trên smoke: text 3 × 10 × 768, `forward_check` lệch 3,0e-5 |
| Bảng protocol Dollar Street | Sinh từ `images_v2.csv` cục bộ: 31.881 ảnh, 403 hộ, 221 topic; 101/100/101/101 hộ L1–L4; L4 chia 35/32/34 hộ dev/calib/test |
| Phân tích E1 | Dữ liệu tổng hợp 8.060 ảnh / 403 hộ / 40 lớp, 200 resample: 7,7 giây một run (ước tính khoảng 80 giây với 2.000 resample) |

**Chưa kiểm chứng:** ảnh Dollar Street thật (chưa có trên máy), `dollarstreet-manifest` trên dữ
liệu thật, `analyze` trên run thật, GPU/Colab, `clip_l14`. Kết quả tổng hợp chỉ kiểm tra code,
không phải bằng chứng nghiên cứu.

## Gate A, Gapminder, chạy theo lô — 24/11/2026

| Hạng mục | Trạng thái |
|---|---|
| Test / lint | 37 passed; ruff passed (thêm test ngưỡng thu nhập cố định, ghi ảnh từ parquet, merge-runs bằng một run trọn vẹn) |
| HF mirror | Shard `boat` của `iamshnoo/dollarstreet` @ `57026cad`: 5/5 ảnh khớp id, thu nhập, hộ với `images_v2.csv` |
| Quy tắc Gapminder | Trên `images_v2.csv`: 38 / 99 / 118 / 148 hộ L1–L4 (khớp 38 hộ L1 của proposal) |
| SigLIP 2 B/16 trên MPS (Apple) | Smoke 20 ảnh, pool tiếng Anh: `forward_check` lệch 1,0e-5 |
| CLIP L/14 | Chưa chạy: trọng số chưa có trên máy local; tải bị dừng theo yêu cầu |
| `notebooks/e1_colab_kaggle.ipynb` | Code cell parse được; **chưa chạy trên Colab/Kaggle** |

## Khung ban đầu — 07–09/11/2026

Kiểm tra trong repo mới ngày 07/11/2026, macOS arm64, Python 3.11.13.

| Hạng mục | Trạng thái |
|---|---|
| Cài môi trường | `uv sync --locked --python 3.11` thành công; `.python-version` chọn Python 3.11 |
| Test hiện có | `uv run --locked pytest -q`: 7 passed (09/11/2026, sau khi rút gọn code) |
| Lint | `uv run --locked ruff check src tests`: passed |
| CLI | `uv run --locked vlm-probe --help` thành công |
| Notebook | Code cell parse được; không có output hoặc execution count được lưu |
| Dữ liệu smoke | Tải và validate 20 ảnh gallery CIFAR, 10 lớp thành công |
| CLIP thật | CPU, smoke 20 ảnh; 12 điều kiện, 240 dòng dự đoán |
| Link tài liệu | Các link Markdown nội bộ trỏ tới file tồn tại |
| Đầu ra cho selector | CLIP B/32 và SigLIP 2 B/16, CPU, smoke 20 ảnh; logits dựng lại từ `embeddings.npz` lệch forward pass 2,5e-5 (CLIP) và 3,0e-5 (SigLIP 2) |
| Cache embedding | Smoke CLIP: run đọc lại cache (20/20 ảnh trúng) cho embedding giống hệt; test tự động cho chạy tiếp sau khi bị ngắt giữa chừng |
| Rút gọn code (09/11/2026) | Embedding ảnh của hai run mẫu giống hệt bản trước khi rút gọn; embedding text CLIP lệch tối đa 2,4e-7 do đổi batch size text; `logit_scale`/`logit_bias` không đổi |
| Config checkpoint mới | `clip_b16`, `clip_l14`, `siglip2_l16`, `siglip2_so400m14`: chỉ kiểm tra tải được `config.json` và processor đúng revision; chưa chạy suy luận |

## Phạm vi

Mã nguồn, tests và checkpoint config tái sử dụng từ khung suy luận đã có trong workspace; chỉ chuẩn hoá dòng trống cuối file Python, kiểm tra AST xác nhận logic không đổi. Project/package metadata, notebook path và tài liệu được điều chỉnh cho repo mới. Lockfile chỉ đổi tên package nội bộ, không đổi phiên bản dependency.

Các test kiểm tra paired comparison, metric khi dự đoán lệch lớp, cấu trúc prompt, phát hiện lỗi manifest/hash, và một run đầy đủ với encoder giả (đọc lại bằng `load_run`, từ chối ghi đè, không để lại thư mục khi lỗi, cache chạy tiếp). Đã bổ sung test selector, PID, AURC, bootstrap và pipeline model giả đến báo cáo chuyển ngưỡng.
Chưa kiểm chứng phần này trên dataset thật.

Chưa kiểm chứng notebook trên Colab/Kaggle, chưa chạy GPU, chưa đo VRAM/thời gian của bốn checkpoint mới, chưa tải đầy đủ dữ liệu nghiên cứu, chưa có split đã rà nhãn và chưa tái lập kết quả paper. Smoke dùng ảnh gallery chọn sẵn, không dùng để kết luận về độ tin cậy hoặc văn hoá Việt. Output và ảnh smoke nằm ngoài Git; run smoke thực hiện trước initial commit và trước bước chuẩn hoá dòng trống cuối file, nên provenance chưa có commit ID và hash mã thuộc trạng thái trước chuẩn hoá; AST đã xác nhận logic không đổi.
