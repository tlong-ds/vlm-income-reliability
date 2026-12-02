# E1 · bài IEEE (5 trang, hai cột)

`main.tex` dùng class `IEEEtran` (conference). Số liệu trong bài lấy từ các báo cáo dưới
[`reports/`](../../reports/). Bản hiện tại không còn chỗ nào chờ kết quả.

```bash
# từ thư mục gốc repo: vẽ lại hình từ embeddings đã lưu và ảnh preview của bộ audit
uv run --locked python paper/e1-ieee/scripts/make_figures.py \
  --runs "<MyDrive>/vlm-data/results/e1/c9bdfa100011/kaggle-v4/runs" \
  --previews outputs/e1-audit/draft2/reviewer_pack/images
# biên dịch
cd paper/e1-ieee && latexmk -pdf main.tex
```

| Hình/bảng | Nguồn |
|---|---|
| Fig. 1 ảnh ví dụ | `make_figures.py`, chọn theo quy tắc cố định ghi trong chú thích; ảnh Gapminder Dollar Street, CC BY 4.0 |
| Fig. 2 protocol | `figures/fig_protocol.tikz` |
| Fig. 3 accuracy theo lớp | `make_figures.py` từ embeddings (biến thể `all`, 15 lớp có ở cả L1 và L4-test) |
| Fig. 4 risk–coverage | `make_figures.py` từ embeddings, cùng protocol với `vlm-probe analyze` |
| Fig. 5 thu nhập liên tục | `reports/2026-12-01__exploratory__e1-income-continuous/bins.csv` |
| Bảng I, II, IV | báo cáo RQ1–RQ3, báo cáo rà nhãn và báo cáo tổng hợp E1 |
| E-AURC (RQ2) | `reports/2026-12-02__exploratory__e1-eaurc/eaurc.csv` |
| CI có fit lại nhiệt độ và ngưỡng | `reports/2026-12-02__exploratory__e1-calibration-bootstrap/calibration_bootstrap.csv` |
| Bảng III ba ngưỡng | `gaps.csv` và `fit.json` của lượt phân tích chung (`coverage_0.8`, `coverage_0.5`, `risk_0.2`) |

Mọi mục trong `ref.bib` đã được đối chiếu với trang của nhà xuất bản hoặc arXiv ngày 01/12/2026. Tên hội nghị viết
tắt theo IEEE; danh sách hơn sáu tác giả in thành "et al." (`IEEEtranBSTCTL` trong `ref.bib`).
