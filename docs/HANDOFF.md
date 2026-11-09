# Bàn giao phần mô hình

Cập nhật 09/11/2026. Phần mô hình giao ra **một hợp đồng đầu ra** (bốn file trong mỗi thư mục
run) và một cách đọc nó (`vlm_probe.load_run`). Đọc code nhanh: [CODE.md](CODE.md). Chi tiết hợp đồng, checkpoint và cache nằm
ở [MODEL.md](MODEL.md). Output mẫu để làm việc ngay không cần tải model: `examples/smoke/`.

## Dùng chung

```bash
git pull
uv sync --locked
uv run pytest -q
```

```python
from vlm_probe import load_run

run = load_run("outputs/<tên run>")       # lỗi nếu file không khớp nhau
run.image_ids, run.class_ids, run.labels  # thứ tự ảnh/lớp, nhãn gold
run.extra                                 # cột thêm của manifest, ví dụ {"domain": [...]}
logits = run.logits(run.template_rows("en"))   # T x N x C
```

- Logits = `logit_scale · cosine (+ logit_bias)`. Không phải xác suất đã hiệu chuẩn. Softmax
  hay sigmoid thô cũng vậy.
- `outputs/` và `cache/` **không nằm trong git**. Run thật phải để ở thư mục chung của nhóm
  (Drive); nhóm chốt đường dẫn rồi ghi vào đây.
- Tên run: `<config>__<dataset>__<split>`, ví dụ `siglip2_so400m14__food101__dev`. Thư mục
  output phải mới, chương trình từ chối ghi đè.
- Mỗi lần chạy chỉ một split (`--split dev` hoặc `--split test`); dùng chung `--cache-dir`.
- Không chọn prompt, ngưỡng hay selector bằng nhãn test.

## Theo người

### Thành viên 1 — dữ liệu
Giao: `manifest.csv`, `classes.json`, `source.json` theo [DATA_FORMAT.md](DATA_FORMAT.md).
Kiểm tra: `uv run vlm-probe validate <manifest>` rồi một run `clip_b32`.

- `classes.json` bắt buộc có cả `en` và `vi` cho **mọi** lớp, kể cả Food-101 (101 lớp). Thay `_`
  bằng dấu cách trong tên lớp (P1 ghi việc này ảnh hưởng mạnh trên Beans).
- Cột thêm trong manifest (ví dụ `domain`) được chép sang `predictions.csv`, `run.json` và
  `run.extra`. Tên cột không được trùng cột của predictions (`correct`, `condition`, `gold`, ...).
- Source-dev dùng cột `dev_role=fit/calibration`; test để trống vai trò.
  Selector và metric RQ1-RQ2 đã có; xem [SELECTOR.md](../SELECTOR.md).
- Hash chỉ chặn ảnh trùng tuyệt đối. Ảnh gần trùng giữa dev và test phải tự rà.

### Thành viên 3 — selector
Selector và metric chạy CPU trên output; không cần GPU hay model. Baseline cần làm: luôn dự đoán, max
confidence, margin, disagreement/PID, risk–coverage, AURC (xem [BASELINES.md](BASELINES.md)).

- **Ensemble:** runner gộp template bằng **trung bình embedding rồi chuẩn hoá lại**, còn PID
  của P1 là trung bình các **phân phối softmax** (μ = Σ w_p q_p). Hai cách có thể cho argmax
  khác nhau. Chọn một, ghi rõ trong báo cáo; đừng để `predictions.csv` và selector dùng hai
  định nghĩa mà không nói.
- Runner hiện chỉ có 3 template mỗi ngôn ngữ. PID cần pool lớn; thử trước với 3 template.
- Thang điểm khác giữa CLIP (`logit_scale` ≈ 100, không bias) và SigLIP 2 (≈ 112,7, bias
  ≈ −16,8). Không so ngưỡng thô giữa hai model.

### Thành viên 4 — literature và phân tích
- Đối chiếu P1 qua **toàn văn**. Phần mô hình mới đọc P1 qua tóm tắt tự động, nên cần xác nhận:
  biến thể SO400M (đang chọn bản 384px), công thức PID và D(x), cách giữ 20% tập đánh giá,
  baseline max-conf, nhóm pool prompt.
- Rà cặp prompt Anh–Việt và bản dịch tên lớp. Template hiện nằm trong `prompts.py`; sắp chuyển
  sang file cấu hình, nên gửi bản sửa dưới dạng danh sách chứ chưa sửa code.
- Phân tích lỗi: điền `error_type`, `reviewer`, `note` trên **bản sao** `predictions.csv`.
- SigLIP 2 là quyết định của nhóm, lệch với P1 (dùng SigLIP v1): ghi trong mọi so sánh với P1.

### Người tái lập
Chạy lại từ môi trường sạch theo [README](../README.md), rồi đối chiếu `run.json`: `model`
(revision, scalar), `git`, `data` (hash manifest/lớp), thứ tự ảnh/lớp và `forward_check`.

## Phần mô hình còn lại

1. Đọc pool template từ file (`configs/prompts/*.json`), số template Anh và Việt bằng nhau.
2. Chạy GPU trên Colab, đo VRAM và thời gian cho 4 checkpoint chưa chạy
   (`clip_b16`, `clip_l14`, `siglip2_l16`, `siglip2_so400m14`).
3. Chạy dữ liệu thật khi có manifest và đưa output lên thư mục chung.
4. Sửa validator/CLI theo quyết định split của thành viên 1.

## Chưa kiểm chứng

Chưa chạy trên GPU hay trên dữ liệu thật; cache mới kiểm tra với smoke trên CPU; bốn
checkpoint mới chỉ được kiểm tra tải được config và processor. Smoke 20 ảnh không đủ để rút
kết luận nghiên cứu.

Run dùng cho selector cần `resolved_revision` và `image_processor` trong `run.json`.
Các smoke run đã lưu trước thay đổi metadata vẫn đọc bằng loader model, nhưng phải tạo lại để fit/apply selector.
