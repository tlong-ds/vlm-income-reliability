# VLM Cultural Reliability

**Hướng hiện tại: proposal v3** ([docs/proposal/v3.md](docs/proposal/v3.md)). Dollar Street theo
thu nhập hộ: AUROC_f của confidence ở L1 có thấp hơn L4 sau class/label/household controls không
(RQ1), và ngưỡng chọn ở L4 có giữ được risk ở L1 không (RQ2). Kế hoạch v1 (văn hoá Việt,
Food-101 → 30VNFoods) đã chuyển vào [docs/archive/v1/](docs/archive/v1/README.md).

## Đọc trước

| Tài liệu | Nội dung |
|---|---|
| [docs/proposal/v3.md](docs/proposal/v3.md) | Proposal v3 (bản Markdown của file .docx cùng thư mục) |
| [docs/literature/prior_work_matrix.md](docs/literature/prior_work_matrix.md) | Ma trận prior work cho GO/NO-GO |
| [docs/DATA_FORMAT.md](docs/DATA_FORMAT.md) | Manifest, nhãn, nguồn ảnh |
| [docs/MODEL.md](docs/MODEL.md) | Checkpoint, cách tính logits/confidence, cache |
| [docs/CODE.md](docs/CODE.md) | Đọc code trong 10 phút |
| [docs/VALIDATION.md](docs/VALIDATION.md) | Các kiểm tra thực sự đã chạy và giới hạn |

## Phần đã có và chưa có

Đã có tầng suy luận CLIP/SigLIP2 đóng băng, checkpoint/revision cố định, validator manifest, điểm cosine theo lớp, margin, metric classification và lưu provenance. Mỗi run xuất embedding ảnh và text cùng `logit_scale`/`logit_bias` để selector tính lại logits mà không cần chạy lại model; embedding có thể cache giữa các run. Mã tái sử dụng từ khung probing trước đó; hiện vẫn chạy 12 điều kiện gồm prompt Anh, Việt, Việt bỏ dấu và ensemble. Các so sánh ngôn ngữ này là khả năng của runner, không phải RQ chính của repo mới.

**Chưa có** selector chọn ngưỡng trên dev, risk–coverage/AURC, PID, adapter Food-101/30VNFoods hoặc kết quả tái lập paper. Điểm cosine và margin không phải xác suất đã hiệu chuẩn. Ngôn ngữ prompt là đối chứng phụ; nếu chỉ dùng món ăn, kết luận chỉ áp dụng cho phạm vi ẩm thực.

## Chạy smoke test

Cần Python 3.11/3.12 và `uv`. Chạy từ thư mục repo:

```bash
uv sync --locked
uv run pytest -q
uv run ruff check src tests
uv run vlm-probe prepare-demo --output data/smoke
uv run vlm-probe validate data/smoke/manifest.csv
uv run vlm-probe run --config configs/clip_b32.json --manifest data/smoke/manifest.csv --output outputs/clip-smoke --device cpu
```

Lần đầu cần Internet để tải ảnh và checkpoint. `prepare-demo` lấy 20 ảnh gallery CIFAR chính thức, chỉ dùng kiểm tra kỹ thuật. Thư mục output phải mới; đổi tên khi chạy lại. Dùng `--device cuda` trên GPU và giảm `--batch-size` nếu thiếu bộ nhớ.

Chạy SigLIP2 với cùng manifest:

```bash
uv run vlm-probe run --config configs/siglip2_b16.json --manifest data/smoke/manifest.csv --output outputs/siglip2-smoke --device auto
```

Mở [notebooks/quickstart.ipynb](notebooks/quickstart.ipynb) trên Colab/Kaggle sau khi clone repo hoặc giải nén ZIP, rồi chỉnh biến `REPO`. Notebook chưa được kiểm chứng trên GPU cloud. Repo private cần quyền truy cập; không ghi token vào notebook.

Thêm `--cache-dir <thư mục>` (ví dụ trên Google Drive) để tái dùng embedding ảnh giữa các run và chạy tiếp khi runtime bị ngắt: chạy lại với `--output` mới, chỉ ảnh chưa có trong cache được mã hoá. Mỗi checkpoint (model + revision) có một file cache riêng. Các checkpoint khác (CLIP B/16, L/14; SigLIP2 large, SO400M) có sẵn trong `configs/`.

## Đầu ra

Mỗi run là một thư mục bốn file. Thư mục chỉ xuất hiện khi run chạy xong (ghi vào `<output>.partial` rồi đổi tên), nên thư mục nào tồn tại là run hoàn chỉnh.

| File | Nội dung |
|---|---|
| `embeddings.npz` | `image` N × D, `text` P × C × D (mỗi hàng p là một cặp ngôn ngữ–template), đã chuẩn hoá L2 |
| `run.json` | model, `logit_scale`, `logit_bias`, thứ tự lớp/ảnh, prompt, `forward_check`, provenance |
| `predictions.csv` | một dòng mỗi (ảnh, điều kiện), kèm cột thêm của manifest (ví dụ `domain`) |
| `metrics.json` | accuracy, macro F1 cho 12 điều kiện; so sánh cặp ngôn ngữ có bootstrap CI |

```python
from vlm_probe import load_run
run = load_run("outputs/clip-smoke")
logits = run.logits(run.template_rows("en"))   # T x N x C = logit_scale * cosine (+ logit_bias)
```

CLIP không có bias; với SigLIP2, bias không đổi softmax hay argmax theo từng ảnh. Mỗi run tự so công thức này với forward pass của model trên 4 ảnh đầu và dừng nếu lệch (`forward_check` trong `run.json`). Chi tiết ở [docs/MODEL.md](docs/MODEL.md).

Giữ dữ liệu, trọng số và output ngoài Git. Tài liệu nguồn và script tải không thay thế quyền sử dụng ảnh. Không có kết quả nào ở repo này chứng minh tính mới hoặc nguyên nhân của khác biệt văn hoá.

## Nguồn kỹ thuật

- [CLIP](https://github.com/openai/CLIP) và [checkpoint](https://huggingface.co/openai/clip-vit-base-patch32).
- [SigLIP2 model card](https://huggingface.co/google/siglip2-base-patch16-224).
- [CIFAR-10](https://www.cs.toronto.edu/~kriz/cifar.html), chỉ dùng làm smoke/pilot kỹ thuật.
