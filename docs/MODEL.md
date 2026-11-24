# Mô hình và hợp đồng đầu ra

Cập nhật 24/11/2026. E1 dùng `clip_l14` và `siglip2_b16` (proposal v3); bảng checkpoint dưới
đây giữ từ v1, cột "Tương ứng P1" chỉ còn giá trị tham khảo.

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

## Hợp đồng đầu ra

| File | Nội dung |
|---|---|
| `embeddings.npz` | `image` N × D theo thứ tự `run.json` → `images`; `text` P × C × D, hàng p là một cặp (ngôn ngữ, template) theo `run.json` → `prompts` |
| `run.json` | `model` (id, revision, family, `logit_scale`, `logit_bias`), `split` (null = mọi dòng), `classes`, `images` (id, nhãn, hash, cột thêm như `household`), `prompts`, `prompt_pool`, `forward_check`, provenance (git, package, hash dữ liệu, `source.json`) |
| `predictions.csv` | một dòng mỗi (ảnh, điều kiện): dự đoán, đúng/sai, `cosine_margin`, cột trống cho phân tích lỗi |
| `metrics.json` | accuracy, macro F1 mỗi điều kiện; so sánh cặp ngôn ngữ (b − a, bootstrap CI theo lớp) khi pool có cả hai ngôn ngữ |

Đọc run bằng `from vlm_probe import load_run` thay vì tự đọc từng file. Output mẫu: `examples/smoke/`.

`forward_check`: mỗi run so logits dựng lại từ embedding với forward pass của model trên
4 ảnh đầu và dừng nếu lệch quá `1e-3 × logit_scale`. Smoke thật: lệch khoảng 3e-5 ở cả hai model.

Run được ghi vào `<output>.partial` rồi đổi tên khi xong: thư mục output tồn tại nghĩa là run
hoàn chỉnh. Thư mục output đã có thì chương trình từ chối ghi đè.

## Cache embedding ảnh

`--cache-dir DIR` bật cache; mặc định tắt. Mỗi checkpoint có một file
`DIR/<model_id>@<revision>.npz` chứa hash SHA-256 của ảnh và vector tương ứng.

- **Chạy tiếp:** file được lưu lại sau mỗi 512 ảnh (`CACHE_CHUNK` trong `run.py`), ghi tạm rồi
  đổi tên, nên runtime bị ngắt chỉ mất tối đa 512 ảnh. Chạy lại cùng lệnh với `--output` mới.
- **Khoá theo nội dung ảnh:** đổi đường dẫn không mất cache; đổi pixel thì ảnh đó được mã hoá lại.
- **Không cache text:** prompt mã hoá nhanh, luôn chạy lại.
- **Giới hạn:** cache không phân biệt CPU/GPU hay phiên bản thư viện. Nếu sửa cách tiền xử lý
  ảnh trong `model.py`, xoá file cache. Hai run cùng checkpoint ghi cùng lúc vào một cache có thể
  ghi đè nhau. `forward_check` vẫn chạy model thật trên 4 ảnh đầu nên phát hiện cache sai ở các ảnh đó.

Đã kiểm tra trên CLIP B/32 smoke (CPU): run đọc lại cache (20/20 ảnh trúng) cho embedding giống hệt run đầu.

## Chưa làm

- Chạy và đo VRAM/thời gian `clip_l14` trên GPU (mới chạy CPU smoke với `clip_b32`, `siglip2_b16`).
- Pool template lớn cho E1 (hiện 3 template tiếng Anh, `protocol/prompts/dollarstreet.json`).

## Tích hợp phân tích

`scores.py` dựng lại logits ensemble từ run theo đúng công thức trên (cùng prediction với
`predictions.csv`); `analysis.py` chạy E1 trên CPU. Xem [CODE.md](CODE.md) và
[experiments/e1_core/README.md](../experiments/e1_core/README.md). Ghi chú PID so với paper P1:
[archive/v1/PID_PAPER_NOTES.md](archive/v1/PID_PAPER_NOTES.md).
