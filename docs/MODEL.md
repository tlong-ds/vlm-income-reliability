# Checkpoint, confidence và đầu ra

## Checkpoint E1

| Checkpoint | ID | Cấu hình |
|---|---|---|
| CLIP ViT-L/14 | `openai/clip-vit-large-patch14` | [clip_l14.json](../configs/clip_l14.json) |
| SigLIP 2 B/16 | `google/siglip2-base-patch16-224` | [siglip2_b16.json](../configs/siglip2_b16.json) |

Hai checkpoint dùng trọng số pretrained cố định, cùng cohort, lớp ứng viên và template tiếng Anh.
Revision được pin trong config. Encoder dùng preprocessing và tokenizer của checkpoint tương ứng.
Mỗi lớp có một embedding ensemble từ trung bình embeddings của các prompt, sau đó chuẩn hoá L2.

## Định nghĩa confidence

Embeddings ảnh và text lưu ở dạng đã chuẩn hoá L2. Có thể dựng lại logits từ embeddings.

```text
logits = logit_scale * cosine(image, text) + logit_bias
```

CLIP dùng bias bằng 0 trong công thức này. Với mỗi ảnh, nhãn dự đoán là lớp có ensemble logit
lớn nhất. Điểm chính của E1 là **MSP**, giá trị lớn nhất của softmax trên ensemble logits sau
khi chia cho temperature fit trên L4-dev. SigLIP 2 được huấn luyện với loss sigmoid theo cặp
ảnh–text; E1 dùng softmax để định nghĩa cùng một score trên tập lớp ứng viên. Độ hiệu chuẩn
của score trên nhóm đích cần được đánh giá riêng.

Các score bổ sung là entropy âm, chênh lệch cosine giữa hai lớp đứng đầu, mức đồng thuận giữa
template và PID. Chi tiết phép tính nằm trong `src/vlm_probe/scores.py`. Ghi chú về nguồn gốc
PID nằm trong [tài liệu v1](archive/v1/PID_PAPER_NOTES.md).

## Hợp đồng đầu ra

| File | Nội dung |
|---|---|
| `embeddings.npz` | `image` có kích thước N × D. `text` có kích thước P × C × D, mỗi hàng P là một cặp ngôn ngữ và template. |
| `run.json` | Revision, hệ số logit, thứ tự lớp và ảnh, nhãn, hash, prompt pool, nguồn dữ liệu và kết quả kiểm tra forward pass. |
| `predictions.csv` | Một dòng mỗi ảnh và điều kiện prompt, có dự đoán, đúng/sai và cosine margin. |
| `metrics.json` | Accuracy và macro F1 theo điều kiện. So sánh cặp ngôn ngữ được ghi khi prompt pool có đủ điều kiện. |

Dùng `load_run` để giữ đúng thứ tự ảnh, lớp và template khi đọc embeddings.

```python
from vlm_probe import load_run

run = load_run("examples/smoke/siglip2_b16")
logits = run.logits(run.template_rows("en"))
```

Mỗi run đối chiếu logits dựng lại với forward pass trên tối đa bốn ảnh đầu. Đầu ra được ghi
vào thư mục tạm `<output>.partial` rồi đổi tên khi hoàn tất. Chọn thư mục mới cho mỗi lượt chạy.

## Cache embeddings ảnh

`--cache-dir` lưu vector theo checkpoint revision và SHA-256 ảnh, ghi sau mỗi lô tối đa 512
ảnh mới. Dùng lại cache để tiếp tục sau khi runtime bị ngắt. Khi đổi preprocessing, dùng cache
mới và giữ cache riêng cho các tiến trình chạy đồng thời cùng checkpoint. Text embeddings được
tính cho prompt pool của mỗi run.
