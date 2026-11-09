# Output mẫu (smoke)

Hai run thật trên 20 ảnh gallery CIFAR-10 chính thức (10 lớp), CPU, FP32. Chỉ dùng để phát
triển và kiểm tra selector/phân tích mà không phải tải model. **Không phải kết quả nghiên cứu**:
20 ảnh được chọn sẵn, không có split held-out.

| Thư mục | Checkpoint | `logit_bias` |
|---|---|---|
| `clip_b32/` | `openai/clip-vit-base-patch32` | không có |
| `siglip2_b16/` | `google/siglip2-base-patch16-224` | có |

Mỗi thư mục là một run đầy đủ: `embeddings.npz`, `run.json`, `predictions.csv`, `metrics.json`.
Không chứa ảnh; embedding ảnh là vector dẫn xuất.

```python
from vlm_probe import load_run

run = load_run("examples/smoke/siglip2_b16")
logits = run.logits(run.template_rows("en"))   # T x N x C; chưa phải xác suất hiệu chuẩn
```

Tạo bằng `vlm-probe run --device cpu` (không `--cache-dir`) từ commit ghi trong
`run.json` → `git`. Test không đọc thư mục này.
