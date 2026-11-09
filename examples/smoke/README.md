# Output mẫu (smoke)

Hai run thật trên 20 ảnh gallery CIFAR-10 chính thức (10 lớp), CPU, FP32. Chỉ dùng để phát
triển và kiểm tra selector/phân tích mà không phải tải model. **Không phải kết quả nghiên cứu**:
20 ảnh được chọn sẵn, không có split held-out.

| Thư mục | Checkpoint | `logit_bias` |
|---|---|---|
| `clip_b32/` | `openai/clip-vit-base-patch32` | không có |
| `siglip2_b16/` | `google/siglip2-base-patch16-224` | có |

Mỗi thư mục chỉ chứa các file selector cần (không có ảnh, `scores.npz`, `metrics.json`):
`status.json`, `model_meta.json`, `text_index.json`, `provenance.json`, `predictions.csv`,
`image_embeddings.npy`, `text_embeddings.npy`. Embedding ảnh là vector dẫn xuất, không phải ảnh.

```python
from vlm_probe.run_io import load_run

run = load_run("examples/smoke/siglip2_b16")
logits = run.logits(run.template_rows("en"))   # T x N x C; chưa phải xác suất hiệu chuẩn
```

Hai run tạo bằng `vlm-probe run --device cpu` (không `--cache-dir`) từ working tree có
thay đổi chưa commit, nên `provenance.json` ghi `git_dirty: true`. Muốn tái tạo run sạch,
chạy lại theo README. Test `tests/test_run_contract.py` không đọc thư mục này.
