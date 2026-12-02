# Bàn giao · 02/12/2026

Tình trạng dự án khi bàn giao cho nhóm. Chi tiết số liệu nằm trong từng báo cáo; file này chỉ chỉ chỗ.

## 1. Bài nộp E1

- **Bài IEEE:** [bản PDF](../paper/e1-ieee/main.pdf), 5 trang tính cả tài liệu tham khảo. Bản chính trích dẫn repository.
  Nguồn: `main.tex`, `ref.bib`, `figures/`; vẽ lại hình bằng `paper/e1-ieee/scripts/make_figures.py`
  (cách chạy trong `paper/e1-ieee/README.md`).
- **Tài liệu bổ sung:** [Supplementary Materials](../paper/e1-ieee/supplement.pdf) chứa bảng hỗ trợ E1, phân tích
  pilot và các tệp đính kèm. Nộp file này cùng bản IEEE. Có thể tải các tệp dữ liệu tổng hợp từ tab **Attachments**.
- **Báo cáo tổng hợp:** [`reports/2026-12-01__exploratory__e1-synthesis/report.md`](../reports/2026-12-01__exploratory__e1-synthesis/report.md).
  Báo cáo này nối tới mọi báo cáo thành phần.

| Phần | Báo cáo |
|---|---|
| RQ1 · Tuấn | `reports/2026-11-29__exploratory__e1-rq1/` |
| RQ2 · Trang | `reports/2026-12-01__exploratory__e1-rq4/analysis/` |
| RQ3 · Hoà | `reports/2026-11-30__exploratory__e1-rq3/` |
| Thu nhập liên tục | `reports/2026-12-01__exploratory__e1-income-continuous/` |
| Rà nhãn (sàng lọc kép và phân xử), rà class map, đổi tên "light source" | `reports/2026-12-01__exploratory__e1-label-audit/` |
| CI có fit lại nhiệt độ và ngưỡng | `reports/2026-12-02__exploratory__e1-calibration-bootstrap/` |
| E-AURC (tách phần do accuracy và phần do xếp hạng) | `reports/2026-12-02__exploratory__e1-eaurc/` |

## 2. Hướng sau môn: concept frequency

Các phân tích hiện tại chưa cho thấy giá trị dự báo tăng thêm của count ngoài accuracy theo lớp.
[Kết quả và quyết định sau pilot](proposal/concept_frequency_feasibility.md).

| Nhánh | Báo cáo |
|---|---|
| ImageNet, OpenCLIP LAION-400M | `reports/2026-12-01__exploratory__concept-frequency-pilot/` |
| Let It Wag!, OpenCLIP LAION-400M | `reports/2026-12-02__exploratory__concept-frequency-liw/` |
| Proxy trên hai checkpoint E1 | `reports/2026-12-02__exploratory__concept-frequency-proxy/` |

## 3. File output để đối chiếu

Mọi thí nghiệm có output dạng CSV/JSON trong git (`outputs/`). Embedding, ảnh và gói chấm không đưa vào git vì
nặng; xem `.gitignore`.

| Thư mục | Nội dung | File nặng nằm ở |
|---|---|---|
| `outputs/kaggle-e1-clip-saved/e1/c9bdfa100011/kaggle-v4/` | Hai run E1 (`predictions.csv`, `run.json`, `metrics.json`) và phân tích chung `analysis/paired-clip-siglip2/` | `embeddings.npz`: GitHub release `e1-embeddings-v1` (nguồn gốc trong `EMBEDDINGS.md` cùng thư mục); bản sao trên Drive `vlm-data/results/e1/c9bdfa100011/kaggle-v4/runs/` |
| `outputs/e1-cpu-verification/` | Chạy lại phép kiểm tra trên CPU của Tuấn, `diffs.csv` | Bản sao trên Drive `.../kaggle-v4/cpu-verification/` |
| `outputs/e1-audit/` | Phiếu chấm của VLM và người, quyết định cuối, phân tích theo từng luật | Ảnh xem trước: chạy lại `e1_audit.py prepare`; gói zip trên máy Long |
| `outputs/e1-relabel-light-source/` | Run E1 với prompt "light source" và phân tích | `embeddings.npz`: tạo lại bằng `e1_relabel_class.py` |
| `outputs/concept-frequency/{pilot-v1,liw-v1,proxy-imagenet,proxy-liw}/` | Dự đoán từng ảnh, `run.json`, `mapping.csv` | Embedding: output các notebook Kaggle bên dưới |

Notebook Kaggle (private, tài khoản `ltl1603`): `dollar-street-e1`, `e1-auto-label-audit*`,
`concept-frequency-pilot-imagenet`, `concept-frequency-pilot-let-it-wag`, `concept-frequency-proxy-imagenet`,
`concept-frequency-proxy-let-it-wag`. Dữ liệu cuộc thi ImageNet phải gắn bằng giao diện Kaggle (Add Input);
đẩy version mới qua API sẽ làm mất phần đã gắn.

## 4. Việc còn mở cho nhóm

- Cả nhóm đọc lại bài và báo cáo tổng hợp trước khi nộp.
- **Tái lập bài:** `bash paper/e1-ieee/scripts/reproduce.sh` chạy lại mọi số, bảng và hình từ embeddings đã lưu rồi
  so với file đã commit ([hướng dẫn](../paper/e1-ieee/README.md#tái-lập)). Việc còn chặn người ngoài tái lập: repo GitHub
  đang private trong khi bài trích dẫn nó; cần public (hoặc snapshot có DOI) trước khi nộp.

  Hai `embeddings.npz` nằm ở GitHub release `e1-embeddings-v1` (tag trỏ vào commit `c9bdfa1` đã tạo ra chúng). Lấy về
  bằng `bash paper/e1-ieee/scripts/fetch_embeddings.sh`. Nguồn gốc ghi trong
  `outputs/kaggle-e1-clip-saved/e1/c9bdfa100011/kaggle-v4/EMBEDDINGS.md`. Release vẫn private cho tới khi repo public.

  Mã loại ảnh trùng nội dung (5.210 → 5.171 ảnh) đã được lấy từ notebook Kaggle `dollar-street-e1` version 4 và đưa vào
  repo: hàm `remove_duplicate_content` (lệnh `vlm-probe dollarstreet-dedup`) và cell 4 của `notebooks/e1_colab_kaggle.ipynb`.
  Bước 14 của `reproduce.sh` tạo lại đúng từng byte `duplicate_content.csv` và `cohort_flow.json`.
- Hoà: phần tính lại MSP đã được sửa để chia cho nhiệt độ (commit `102d985`).
- `protocol/dollarstreet` vẫn là Draft 2, chưa freeze; `label_audit.csv` giữ nguyên. Kết quả rà nhãn chỉ nằm trong
  báo cáo rà nhãn.
- `uv run --locked ruff check .` sạch; `experiments/gate_a` được loại khỏi lint vì là bản sao nguyên trạng của pilot.
  GitHub Actions (`.github/workflows/ci.yml`) chạy lint và test ở mỗi push lên `main` và mỗi pull request. Muốn chạy lại
  bài thì mở tab Actions, chọn CI → Run workflow và tick `reproduce`. Job này chưa chạy lần nào trên GitHub.
- Lưu ý khi chạy SigLIP qua transformers: chuẩn hoá prompt như mã chính thức (chữ thường, bỏ `_` và dấu câu).
  Tên lớp E1 đã đúng dạng này.
