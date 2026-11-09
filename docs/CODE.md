# Đọc code

Toàn bộ code nằm trong `src/vlm_probe/`, khoảng 400 dòng. Đọc theo thứ tự dưới đây.

| File | Làm gì |
|---|---|
| `prompts.py` | 3 template Anh, 3 template Việt, bản Việt bỏ dấu → 9 hàng prompt; 12 điều kiện (mỗi template riêng + ensemble mỗi ngôn ngữ) |
| `model.py` | `Encoder`: tải CLIP/SigLIP 2 đúng revision, trả embedding ảnh/text đã chuẩn hoá L2, `logit_scale`, `logit_bias`, logits từ forward pass |
| `data.py` | Đọc và kiểm tra manifest (nhãn, split, hash ảnh, ảnh trùng); tạo dữ liệu smoke CIFAR |
| `metrics.py` | Accuracy, macro F1, so sánh cặp có bootstrap |
| `run.py` | `run()` chạy một split với một model và ghi thư mục run; `load_run()` đọc lại; cache ảnh |
| `cli.py` | Lệnh `vlm-probe ...`, chỉ chuyển tham số vào các hàm trên |

## Một run làm gì (`run.py` → `run`)

1. Đọc manifest, lọc theo split.
2. Mã hoá ảnh (qua cache nếu có `--cache-dir`) → `image` N × D.
3. Mã hoá 9 × C prompt → `text` 9 × C × D.
4. `check_logits`: `logit_scale · cosine + logit_bias` phải bằng logits của chính model trên 4 ảnh
   đầu, nếu không thì dừng.
5. Với mỗi điều kiện: trung bình embedding các template, chuẩn hoá lại, cosine với ảnh, argmax.
6. Ghi `embeddings.npz`, `run.json`, `metrics.json`, `predictions.csv` vào `<output>.partial`
   rồi đổi tên thành `<output>`.

## Test

`tests/test_protocol.py` kiểm tra prompt, manifest và metric. `tests/test_run.py` chạy `run()` với
encoder giả (không tải model) và kiểm tra output, `load_run`, từ chối ghi đè, cache chạy tiếp.

```bash
uv run pytest -q
uv run ruff check src tests
```
