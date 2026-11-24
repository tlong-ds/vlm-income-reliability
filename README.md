# VLM Cultural Reliability

**When does confidence fail?** Mini-research Topic 14 (Computer Vision) theo
[proposal v3](docs/proposal/v3.md): trên Dollar Street, khi chuyển từ hộ thu nhập cao (L4) sang hộ
thu nhập thấp (L1), confidence của zero-shot VLM chỉ lệch ngưỡng hay thực sự kém đi trong việc
xếp dự đoán sai xuống cuối?

| RQ | Câu hỏi | Phép đo |
|---|---|---|
| RQ1 (chính) | AUROC_f ở L1 có thấp hơn L4 sau label audit, class control và suy luận theo hộ? | AUROC_f gap, household-bootstrap CI, hai checkpoint |
| RQ2 | Threshold chọn ở L4 có giữ risk/coverage ở L1? Có đi kèm AUROC_f giảm không? | Risk/coverage tại threshold nguồn |
| RQ3 | Phần nào của gap đổi sau audit nhãn và kiểm soát thành phần lớp? | Biến thể `all`/`audited`, common-class, class-standardized |

GeoDE, Babel-ImageNet, E2 (geometry) và E3 (nhãn/ngôn ngữ) là đối chứng hoặc chẩn đoán, không phải
đóng góp độc lập. Kế hoạch v1 (văn hoá Việt, Food-101 → 30VNFoods) nằm ở
[docs/archive/v1/](docs/archive/v1/README.md).

## Trạng thái (24/11/2026)

**Đã có:** inference CLIP/SigLIP 2 đóng băng (embedding + logit scalars, `forward_check`, cache);
prompt pool đọc từ file; adapter Dollar Street (mức thu nhập theo hộ, vai trò hộ, thống kê topic,
manifest); protocol bản nháp; phân tích E1 trên CPU (msp, entropy, margin, agreement, PID;
temperature chỉ fit trên nguồn; AUROC_f, AUGRC, AURC, risk tại threshold nguồn và tại coverage;
household-cluster bootstrap; class control; biến thể trước/sau audit).

Protocol bản nháp 2 theo quy tắc của Gate A: mức thu nhập Gapminder (38 / 99 / 118 / 148 hộ),
ảnh gốc từ HF `iamshnoo/dollarstreet` (pin revision), class map 19 topic / 17 lớp. Gate A đã được
đưa vào nguyên trạng ([experiments/gate_a/](experiments/gate_a/README.md)). E1 chạy trên GPU bằng
[notebooks/e1_colab_kaggle.ipynb](notebooks/e1_colab_kaggle.ipynb).

**Chưa có / đang chờ:**

- Lần chạy E1 đầu tiên trên Colab/Kaggle (chưa chạy; máy local không đủ đĩa cho ~18 GB ảnh).
- Hai người audit `class_map.csv` và `label_audit.csv`; nhóm xác nhận các giá trị tạm.
- Freeze protocol (`protocol-v1`), rồi mới chạy E1 xác nhận.
- Adapter GeoDE, Babel-ImageNet; E2, E3; ma trận prior work
  ([docs/literature/](docs/literature/prior_work_matrix.md)).

## Cấu trúc

```
protocol/           mọi lựa chọn của phân tích xác nhận (freeze bằng git tag)
  dollarstreet/     protocol.json, class_map.csv, label_audit.csv, households.csv, topic_stats.csv
  prompts/          prompt pool theo ngôn ngữ
src/vlm_probe/      thư viện: model, run (inference) · datasets/ (adapter) ·
                    scores, reliability, bootstrap, analysis (E1, CPU)
experiments/        gate_a (exploratory) · e1_core · e2_geometry · e3_semantic
reports/            bảng/hình nhỏ cho báo cáo (commit); run và output lớn để ở Drive
docs/               proposal/, literature/, MODEL, CODE, DATA_FORMAT, VALIDATION, archive/v1/
configs/            checkpoint + revision cố định
tests/              unit + end-to-end với encoder giả (không tải model)
examples/smoke/     hai run thật trên 20 ảnh CIFAR, chỉ để thử code
```

Quy trình E1 từng bước: [experiments/e1_core/README.md](experiments/e1_core/README.md).
Quy tắc protocol và cách freeze: [protocol/README.md](protocol/README.md).

## Cài đặt và kiểm tra

Cần Python 3.11/3.12 và `uv`.

```bash
uv sync --locked
uv run pytest -q
uv run ruff check src tests
```

Smoke test inference (tải 20 ảnh CIFAR và checkpoint lần đầu):

```bash
uv run vlm-probe prepare-demo --output data/smoke
uv run vlm-probe run --config configs/clip_b32.json --manifest data/smoke/manifest.csv \
  --output outputs/clip-smoke --device cpu
```

Không có `--split` thì run mã hoá mọi dòng của manifest; `--prompts <pool.json>` chọn prompt pool
(mặc định: 3 template Anh, 3 Việt, Việt bỏ dấu). Thư mục output phải mới. `--cache-dir` trên Drive
để tái dùng embedding ảnh và chạy tiếp khi runtime bị ngắt. Notebook Colab/Kaggle:
[notebooks/quickstart.ipynb](notebooks/quickstart.ipynb) (smoke, chưa kiểm chứng trên GPU cloud).

## Đầu ra một run

| File | Nội dung |
|---|---|
| `embeddings.npz` | `image` N × D, `text` P × C × D (mỗi hàng p là một cặp ngôn ngữ–template), đã chuẩn hoá L2 |
| `run.json` | model, `logit_scale`, `logit_bias`, thứ tự lớp/ảnh (kèm cột thêm như `household`), prompt pool, `forward_check`, provenance |
| `predictions.csv` | một dòng mỗi (ảnh, điều kiện) |
| `metrics.json` | accuracy, macro F1 mỗi điều kiện |

```python
from vlm_probe import load_run
run = load_run("outputs/clip-smoke")
logits = run.logits(run.template_rows("en"))   # T x N x C = logit_scale * cosine (+ logit_bias)
```

Logits và softmax không phải xác suất đã hiệu chuẩn. Chi tiết: [docs/MODEL.md](docs/MODEL.md),
[docs/CODE.md](docs/CODE.md), [docs/DATA_FORMAT.md](docs/DATA_FORMAT.md),
[docs/VALIDATION.md](docs/VALIDATION.md).

## Quy tắc chung

- Không chọn prompt, score, temperature hay threshold bằng nhãn target/test; mọi lựa chọn nằm ở
  `protocol/` và được chốt trước phân tích xác nhận.
- Chia và bootstrap theo **hộ**, không theo ảnh.
- CI rộng không phải bằng chứng hai nhóm tương đương; risk tăng tại một threshold không phải bằng
  chứng ranking kém đi.
- Dữ liệu, trọng số, run và cache ở ngoài Git. Không commit ảnh chưa rõ giấy phép.
