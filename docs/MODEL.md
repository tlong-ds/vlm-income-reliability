# Mô hình và hợp đồng đầu ra

Phụ trách: thành viên mô hình. Cập nhật 08/11/2026.

## Quyết định checkpoint

Nhóm dùng **SigLIP 2**, không dùng SigLIP v1 như P1 (You Are What You Prompt). Đây là
**độ lệch so với protocol P1** và phải ghi trong báo cáo khi đối chiếu số liệu với P1.
Lý do: SigLIP 2 huấn luyện đa ngữ, tokenizer Gemma tách prompt tiếng Việt gọn hơn nhiều so
với CLIP. Ví dụ `ảnh chụp bánh xèo.` thành 7 token ở SigLIP 2 và 18 token ở CLIP.
Đây chỉ là quan sát về tokenizer, chưa phải bằng chứng model hiểu tiếng Việt tốt hơn.

CLIP giữ ba cỡ như P1. Phía SigLIP 2 chọn bản tương ứng gần nhất với các cỡ P1 nêu.

| Config | Checkpoint | Tương ứng P1 | Ảnh | Dim | Text tối đa |
|---|---|---|---|---:|---:|
| `clip_b32.json` | `openai/clip-vit-base-patch32` | CLIP B/32 | 224 | 512 | 77 |
| `clip_b16.json` | `openai/clip-vit-base-patch16` | CLIP B/16 | 224 | 512 | 77 |
| `clip_l14.json` | `openai/clip-vit-large-patch14` | CLIP L/14 (phân tích chính) | 224 | 768 | 77 |
| `siglip2_b16.json` | `google/siglip2-base-patch16-224` | SigLIP base | 224 | 768 | 64 |
| `siglip2_l16.json` | `google/siglip2-large-patch16-256` | SigLIP large | 256 | 1024 | 64 |
| `siglip2_so400m14.json` | `google/siglip2-so400m-patch14-384` | SigLIP SO400M (phân tích chính) | 384 | 1152 | 64 |

Revision được cố định trong từng file config. Đã kiểm tra cả sáu config tải được
`config.json` và processor đúng revision. Mới chạy thật `clip_b32` và `siglip2_b16`
(smoke, CPU); bốn checkpoint còn lại chưa chạy, chưa đo VRAM và thời gian.
Trọng số fp32: SigLIP 2 base khoảng 1,4 GiB, large khoảng 3,3 GiB, SO400M khoảng 4,2 GiB,
CLIP L/14 khoảng 1,6 GiB.

P1 không nói rõ biến thể SO400M; nếu đọc toàn văn thấy khác (ví dụ patch14-224), đổi config
và ghi lại ở đây.

## Điểm và confidence

Mỗi run lưu embedding đã chuẩn hoá L2 và hai hệ số học được của model:

```text
logits = logit_scale * image_emb @ text_emb[p].T + (logit_bias hoặc 0)
```

| Model | `logit_scale` | `logit_bias` | Mục tiêu huấn luyện |
|---|---:|---:|---|
| CLIP B/32 | 100,0 | không có | softmax trên các lớp |
| SigLIP 2 B/16 | 112,67 | −16,77 | sigmoid theo từng cặp ảnh–text |

PID của P1 dùng softmax trên `α·cos` cho cả hai họ model. Với SigLIP 2, bias không đổi
softmax theo từng ảnh, nhưng softmax vẫn là quy ước của selector, không phải xác suất mà
SigLIP 2 được huấn luyện để ra. Không coi softmax hay sigmoid thô là xác suất đã hiệu chuẩn.

## Hợp đồng đầu ra cho selector

| File | Nội dung |
|---|---|
| `image_embeddings.npy` | N × D, thứ tự theo `provenance.json` → `image_order` |
| `text_embeddings.npy` | P × C × D; hàng p là một cặp (ngôn ngữ, template) |
| `text_index.json` | hàng p → `language`, `template_index`, `template`, `condition`, `prompts`; `class_order` |
| `model_meta.json` | `logit_scale`, `logit_bias`, family, preprocess, `forward_check` |
| `scores.npz` | cosine N × C cho 12 điều kiện (giữ để tương thích) |

Đọc run bằng `vlm_probe.run_io.load_run` (kiểm tra complete, shape, chuẩn hoá L2, thứ tự ảnh/lớp) thay vì tự đọc từng file. Output mẫu: `examples/smoke/`. Bàn giao theo người: [HANDOFF.md](HANDOFF.md).

`forward_check`: mỗi run so logits dựng lại từ embedding với forward pass của model trên
4 ảnh đầu và dừng nếu lệch quá `1e-3 × logit_scale`. Smoke thật: lệch khoảng 3e-5 ở cả hai model.

## Cache embedding

`--cache-dir DIR` bật cache; mặc định tắt. Cấu trúc:

```text
DIR/<sha256 của namespace>/namespace.json
DIR/<sha256 của namespace>/shard-<uuid>.npz     # keys + vectors float32 đã chuẩn hoá
```

- **Namespace** gồm model_id, revision đã resolve, family, loại thiết bị (cpu/cuda/mps), dtype,
  phiên bản torch/transformers/Pillow, cấu hình image processor (ảnh) hoặc tokenizer và độ dài
  padding (text), và số `FORMAT` trong `cache.py`. Khác bất kỳ trường nào thì dùng thư mục mới.
- **Khoá** là SHA-256 nội dung: hash file ảnh (đã kiểm trong manifest) hoặc hash chuỗi prompt.
  Đổi đường dẫn ảnh không làm mất cache; đổi pixel thì mã hoá lại đúng ảnh đó.
- **Chạy tiếp:** mỗi `--cache-chunk` mục (mặc định 512) được ghi thành một shard bằng
  ghi tạm rồi đổi tên, nên runtime bị ngắt chỉ mất tối đa một chunk.
- **Kiểm tra:** `namespace.json` không khớp hoặc khác số chiều thì run dừng. `forward_check`
  vẫn chạy model thật trên 4 ảnh đầu, nên cũng phát hiện cache hỏng ở các ảnh đó.
- **Giới hạn:** sửa code mã hoá (`model.py`) mà không đổi `FORMAT` thì cache cũ vẫn bị dùng.
  Kết quả GPU có thể lệch nhỏ theo cách chia batch; cache ghi lại vector của lần mã hoá đầu.
  Model vẫn được tải mỗi run (cho `forward_check`), nên cache tiết kiệm thời gian mã hoá,
  không tiết kiệm thời gian tải trọng số.

Đã kiểm tra trên CLIP B/32 smoke (CPU): run không cache, run cache lần đầu và run đọc lại cache
(20/20 ảnh, 90/90 prompt trúng cache) cho embedding và `scores.npz` giống hệt nhau (lệch 0).

## Chưa làm

- Pool template đọc từ file (Pool-Food 51, Pool-247) thay cho 3 template cố định.
- Chạy và đo bốn checkpoint mới trên GPU.
