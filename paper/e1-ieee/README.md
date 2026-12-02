# E1 · bài IEEE (5 trang, hai cột)

[`main.pdf`](main.pdf) trình bày E1 ở mức thăm dò theo [protocol Draft 2](../../protocol/dollarstreet/protocol.json)
và trích dẫn repository. Nộp kèm [`supplement.pdf`](supplement.pdf), gồm các bảng độ nhạy, pilot concept
frequency và các tệp CSV, JSON, Markdown được nhúng. Mở tab **Attachments** trong trình đọc PDF để tải tệp.
[Báo cáo tổng hợp](../../reports/2026-12-01__exploratory__e1-synthesis/report.md) nối tới các kết quả chi tiết.

## Tái lập

Mọi số, bảng và hình trong bài và supplement được tính lại trên CPU từ hai run Kaggle v4 đã lưu, rồi so với các
file đã commit. Chạy từ thư mục gốc repo:

```bash
uv sync --locked --group concept
bash paper/e1-ieee/scripts/fetch_embeddings.sh             # hai embeddings.npz từ GitHub release, có kiểm tra SHA-256
HF_HUB_OFFLINE=1 bash paper/e1-ieee/scripts/reproduce.sh   # đầu ra: outputs/paper-repro/ (git bỏ qua)
```

`reproduce.sh` kiểm tra SHA-256 của hai run, chạy 14 bước dưới đây (log trong `outputs/paper-repro/logs/`) rồi gọi
[`compare_outputs.py`](scripts/compare_outputs.py). Ô chữ phải trùng khớp, ô số được lệch tối đa `1e-10`, Markdown sinh
tự động phải trùng khớp, hình PNG phải giống từng pixel. Lượt chạy ngày 02/12/2026 trên M1 Pro cho kết quả khớp mọi
file, hết khoảng **8 phút**. Bỏ `HF_HUB_OFFLINE=1` nếu máy chưa có hai checkpoint trong cache Hugging Face.

### Đầu vào không có trong git

| Đầu vào | Vị trí mặc định | Lấy ở đâu |
|---|---|---|
| `embeddings.npz` của hai run (mỗi file 15 MB) | `outputs/kaggle-e1-clip-saved/e1/c9bdfa100011/kaggle-v4/runs/<run>/` (các file khác của run đã có trong git) | GitHub release [`e1-embeddings-v1`](https://github.com/tlong-ds/vlm-cultural-reliability/releases/tag/e1-embeddings-v1), tải bằng [`fetch_embeddings.sh`](scripts/fetch_embeddings.sh). Nguồn gốc (notebook Kaggle, commit, checkpoint, dữ liệu, định dạng, giấy phép CC BY-SA 4.0): [`EMBEDDINGS.md`](../../outputs/kaggle-e1-clip-saved/e1/c9bdfa100011/kaggle-v4/EMBEDDINGS.md). SHA-256 ghi trong [`verification.json`](../../outputs/e1-cpu-verification/verification.json). Đặt `RUNS=<thư mục>` nếu lưu chỗ khác |
| Checkpoint `openai/clip-vit-large-patch14` @ `32bd6428`, `google/siglip2-base-patch16-224` @ `75de2d55` | cache Hugging Face | Tự tải lần đầu. Chỉ bước 9–10 cần; đặt `SKIP_HF=1` để bỏ qua |
| `images_v2.csv` của Dollar Street | `data/raw/dollarstreet/images_v2.csv` | SHA-256 trong `protocol.json`. Chỉ bước 4 và 14 cần; thiếu thì hai bước này được bỏ qua |
| Ảnh preview của bộ audit (Fig. 1) | `outputs/e1-audit/draft2/reviewer_pack/images/` | `experiments/e1_core/workflows/e1_audit.py prepare`. Thiếu thì bước 11 chỉ bỏ Fig. 1 |

Suy luận tạo embeddings không nằm trong `reproduce.sh`: `bash scripts/run_all.sh` chạy nó từ dữ liệu gốc và đối chiếu
với hai run đã phát hành trong ngưỡng sai số. Sàng lọc nhãn bằng VLM và phân xử của người không chạy lại; đầu ra của
chúng có trong `outputs/e1-audit/` và báo cáo rà nhãn.

Bước loại ảnh trùng nội dung (5.210 → 5.171 ảnh) chạy trong notebook Kaggle `ltl1603/dollar-street-e1` version 4, ngay
sau khi tạo manifest. Mã của bước này là hàm `remove_duplicate_content` trong
`src/vlm_probe/datasets/dollarstreet.py` (lệnh `vlm-probe dollarstreet-dedup`, bước `e1-cohort` của `scripts/run_all.sh`). Luật: nếu nhiều ảnh có cùng SHA-256 và cùng hộ, cùng nhãn thì giữ ID nhỏ nhất. Nếu
chúng khác hộ hoặc khác nhãn thì loại cả nhóm. Bước 14 dựng lại manifest 5.210 dòng từ `images_v2.csv`, rồi áp hàm này
để tạo lại `duplicate_content.csv`, `cohort_flow.json` và `cohort_pre_dedup.csv`. Hash của 39 ảnh bị loại lấy từ chính `duplicate_content.csv`,
vì file ảnh của chúng không có trong run. Hash của 12 ảnh trùng được đối chiếu với hash ảnh được giữ trong `run.json`.

### Nguồn của từng mục trong bài

| Mục | Bước trong `reproduce.sh` | File đã commit |
|---|---|---|
| Bảng I (ảnh, hộ, lớp, lỗi), Bảng II, các số RQ1 (L2, L3, entropy, margin, PID, agreement, AUGRC), Bảng IV hàng 1–4 | 1 `vlm-probe analyze` | `outputs/e1-cpu-verification/cpu/` (bản Kaggle: `outputs/kaggle-e1-clip-saved/.../analysis/paired-clip-siglip2/`) |
| Bảng IV hàng audit, tỷ lệ accuracy sau audit, S1 hỗ trợ sau audit, các tệp `e1-*.csv` nhúng | 2 [`e1_human_audit_apply.sh`](../../experiments/e1_core/workflows/e1_human_audit_apply.sh) | `outputs/e1-audit/human/analysis/` |
| Bảng III ba ngưỡng, risk ở coverage tương đương (bài và S1) | 3 `e1_abstention_threshold_transfer.py` | `reports/2026-12-01__exploratory__e1-rq4/analysis/` |
| Đối chiếu cohort, hiệu ứng lọc metadata, support theo lớp | 4 `sensitivity_analysis.py` | `reports/2026-11-30__exploratory__e1-rq3/analysis/` |
| E-AURC 40% và 45% | 5 `e1_eaurc.py` | `reports/2026-12-02__exploratory__e1-eaurc/eaurc.csv` |
| CI có fit lại nhiệt độ và ngưỡng ("tối đa 17%", bảng S2) | 6 `e1_calibration_bootstrap.py` | `reports/2026-12-02__exploratory__e1-calibration-bootstrap/` |
| Thu nhập liên tục, Fig. 5 | 7 `e1_income_continuous.py` | `reports/2026-12-01__exploratory__e1-income-continuous/` |
| Bảng IV hàng "No light fixture", dải khi bỏ từng lớp | 8 `e1_class_dropout.py` | `reports/2026-12-01__exploratory__e1-label-audit/class_dropout.csv` |
| S1 giữ ngưỡng gốc sau audit, S2 support lớp và dấu chấm prompt, dải khi bỏ từng hộ, 36–37% lượt bootstrap | 9 [`supplement_checks.py`](scripts/supplement_checks.py) | [`supplement_checks.json`](supplement_checks.json) |
| Bảng IV hàng "Light source" prompt, accuracy L4-test giảm 3 và 7 điểm | 10 [`e1_light_source_rerun.sh`](../../experiments/e1_core/workflows/e1_light_source_rerun.sh) | `outputs/e1-relabel-light-source/` |
| Fig. 1, 3, 4, 5 | 11 [`make_figures.py`](scripts/make_figures.py) | `figures/*.png` (Fig. 2 là `figures/fig_protocol.tikz`) |
| S3 pilot concept frequency | 12 `cf_pilot.py`, `cf_liw.py`, `cf_proxy.py` | `reports/2026-12-0{1,2}__exploratory__concept-frequency-*/analysis/` |
| Số trong lời văn: số nước (Bảng I), accuracy theo lớp, các cặp nhầm lẫn, lỗi có MSP > 0,9 (6–11 lần), risk gấp 12–14 lần, 3.805 ảnh gộp, ảnh bị lọc theo metadata, số lỗi ở ảnh bị audit loại, spot-check 2/12 và 0/27 | 13 [`paper_facts.py`](scripts/paper_facts.py) | [`paper_facts.json`](paper_facts.json) |
| Cohort 5.210 → 5.171 ảnh (12 ảnh trùng, 27 ảnh mâu thuẫn metadata) | 14 [`e1_dedup_check.py`](../../experiments/e1_core/workflows/e1_dedup_check.py) | `outputs/kaggle-e1-clip-saved/.../kaggle-v4/{duplicate_content.csv,cohort_flow.json}` |

Chạy riêng từng bước bằng đúng lệnh trong `reproduce.sh`. Khi không có `--out-dir`, script của bước 3 và 4 ghi đè
thư mục báo cáo tương ứng; muốn chỉ kiểm tra thì truyền một thư mục mới.

### Biên dịch

```bash
cd paper/e1-ieee && latexmk -pdf main.tex supplement.tex
```

`supplement.tex` nhúng nhiều file ở bảng trên (danh mục ở cuối PDF) từ đường dẫn trong repo, nên biên dịch lại sau
khi cập nhật chúng.

Các tài liệu học thuật trong `ref.bib` được đối chiếu với trang của nhà xuất bản hoặc arXiv. Tên hội nghị viết
tắt theo IEEE; danh sách hơn sáu tác giả in thành "et al." (`IEEEtranBSTCTL` trong `ref.bib`).
