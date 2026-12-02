# E1 · bài IEEE (5 trang, hai cột)

[`main.pdf`](main.pdf) trình bày E1 ở mức thăm dò theo [protocol Draft 2](../../protocol/dollarstreet/protocol.json)
và trích dẫn repository. Nộp kèm [`supplement.pdf`](supplement.pdf), gồm các bảng độ nhạy, pilot concept
frequency và các tệp CSV, JSON, Markdown được nhúng. Mở tab **Attachments** trong trình đọc PDF để tải tệp.
[Báo cáo tổng hợp](../../reports/2026-12-01__exploratory__e1-synthesis/report.md) nối tới các kết quả chi tiết.

```bash
# từ thư mục gốc repo: vẽ lại hình từ embeddings đã lưu và ảnh preview của bộ audit
uv run --locked python paper/e1-ieee/scripts/make_figures.py \
  --runs "<MyDrive>/vlm-data/results/e1/c9bdfa100011/kaggle-v4/runs" \
  --previews outputs/e1-audit/draft2/reviewer_pack/images
# biên dịch
cd paper/e1-ieee && latexmk -pdf main.tex supplement.tex
```

Để tính lại kiểm tra support lớp, audit giữ nguyên ngưỡng và dấu chấm cuối prompt SigLIP 2, chạy từ thư mục gốc.
Lệnh dùng embeddings đã lưu của hai run Kaggle v4 và checkpoint SigLIP 2 được ghi trong `run.json`. Thay đường
dẫn `--runs` bằng thư mục chứa hai run nếu embeddings được lưu ở nơi khác.

```bash
uv run --locked python paper/e1-ieee/scripts/supplement_checks.py \
  --runs outputs/kaggle-e1-clip-saved/e1/c9bdfa100011/kaggle-v4/runs \
  --audit reports/2026-12-01__exploratory__e1-label-audit/label_audit_human.csv \
  --output paper/e1-ieee/supplement_checks.json
```

| Hình/bảng | Nguồn |
|---|---|
| Fig. 1 ảnh ví dụ | `make_figures.py`, chọn theo quy tắc cố định ghi trong chú thích; ảnh Gapminder Dollar Street, CC BY 4.0 |
| Fig. 2 protocol | `figures/fig_protocol.tikz` |
| Fig. 3 accuracy theo lớp | `make_figures.py` từ embeddings (biến thể `all`, 15 lớp có ở cả L1 và L4-test) |
| Fig. 4 risk–coverage | `make_figures.py` từ embeddings, cùng protocol với `vlm-probe analyze` |
| Fig. 5 thu nhập liên tục | `reports/2026-12-01__exploratory__e1-income-continuous/bins.csv` |
| Bảng I, II | [Báo cáo tổng hợp E1](../../reports/2026-12-01__exploratory__e1-synthesis/report.md#2-dữ-liệu-và-protocol), [thành phần lớp theo nhóm](../../reports/2026-11-30__exploratory__e1-rq3/analysis/06_class_support_long.csv) và [CI theo nhóm](../../outputs/e1-audit/human/analysis/summary.csv) |
| Bảng IV | [Phân tích độ nhạy](../../reports/2026-11-30__exploratory__e1-rq3/report.md) và [rà nhãn](../../reports/2026-12-01__exploratory__e1-label-audit/report.md), gồm kết quả kết hợp audit và chuẩn hoá theo lớp |
| E-AURC (RQ2) | `reports/2026-12-02__exploratory__e1-eaurc/eaurc.csv` |
| CI có fit lại nhiệt độ và ngưỡng | `reports/2026-12-02__exploratory__e1-calibration-bootstrap/calibration_bootstrap.csv` |
| Bảng III ba ngưỡng | `gaps.csv` và `fit.json` của lượt phân tích chung (`coverage_0.8`, `coverage_0.5`, `risk_0.2`) |
| Supplement | [Kiểm tra độ nhạy E1](supplement_checks.json) và [pilot concept frequency](../../docs/proposal/concept_frequency_feasibility.md#kết-quả-pilot-02122026). Danh mục tệp kèm nằm ở cuối PDF. |

Các tài liệu học thuật trong `ref.bib` được đối chiếu với trang của nhà xuất bản hoặc arXiv. Tên hội nghị viết
tắt theo IEEE; danh sách hơn sáu tác giả in thành "et al." (`IEEEtranBSTCTL` trong `ref.bib`).
