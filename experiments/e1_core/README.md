# E1 — core mini-research

RQ1: AUROC_f(L1) − AUROC_f(L4) sau label audit, class control và household-cluster inference.
RQ2: threshold chọn ở L4 có giữ risk/coverage ở L1 không. RQ3: phần nào của gap đổi sau audit
và class control. Checkpoint: CLIP ViT-L/14 (`configs/clip_l14.json`) và SigLIP 2 B/16
(`configs/siglip2_b16.json`), cùng ảnh và class ID.

## Phạm vi và trạng thái

E1 là phần nộp môn CV. Pipeline đã tính được accuracy, AUROC_f, risk ở ngưỡng nguồn và ở coverage
tương đương, bootstrap theo hộ, class control và biến thể `all`/`audited`. Repo chưa có run E1
đầy đủ, tag protocol hay audit nhãn ảnh. Gate A dùng ngưỡng GeoDE châu Âu trong các run còn lưu.

Kiểm kê theo metadata đã kiểm tra SHA-256 và class map hiện tại. Các số dưới đây tính ảnh duy nhất
có ít nhất một topic `keep=1`, trước khi kiểm tra ảnh tải được và audit.

| Tập | Ảnh | Hộ | Lớp có nhãn |
|---|---:|---:|---:|
| L1 | 415 | 38 | 15 |
| L2 | 1.221 | 99 | 17 |
| L3 | 1.513 | 114 | 17 |
| L4-dev | 677 | 49 | 17 |
| L4-calib | 698 | 48 | 16 |
| L4-test | 686 | 48 | 16 |
| Tổng | 5.210 | 396 | 17 |

L1 và L4-test có 15 lớp chung trước audit và chỉ có hai nước xuất hiện ở cả hai nhóm (Ấn Độ
3/8 hộ, Tanzania 1/1 hộ, lần lượt L1/L4-test). So sánh trong cùng nước chỉ phù hợp để mô tả
support ở cấu hình hiện tại. Trong E1, income là biến quan sát và có thể đi cùng khác biệt địa lý.

## Chạy

**Colab/Kaggle (đường chính):** [notebooks/e1_colab_kaggle.ipynb](../../notebooks/e1_colab_kaggle.ipynb).
Notebook tải `images_v2.csv` (kiểm tra hash), tải ảnh gốc của các topic giữ lại từ HF (khoảng 18 GB
cho 19 topic hiện tại), tạo manifest, chạy hai checkpoint trên GPU, chạy `analyze` và đóng gói bảng
kết quả. Thiếu đĩa thì tự chia 4 lô và gộp bằng `merge-runs`.

Để lưu ảnh E1 vào Drive trước, dùng [notebook tải Dollar Street](../../notebooks/download_dollarstreet_colab.ipynb)
trên Colab. Khi tạo manifest từ dữ liệu đã lưu, đặt `--images` là thư mục
`MyDrive/vlm-data/dollarstreet/e1-full/` và `--metadata` là file `images_v2.csv` trong thư mục đó.

Kaggle cần GPU, Internet và secret `GITHUB_TOKEN` cấp quyền đọc repo private. Notebook tải riêng
CSV Dollar Street phiên bản 4 và xác minh SHA-256. Ảnh và hai model lấy từ Hugging Face theo
revision đã pin. Chạy qua CLI có thể dùng bản lưu private với `--no-run` để thiết lập secret
trước khi chạy. Kết quả nằm trong `/kaggle/working/e1/<commit>/`.

Các lệnh tương đương (máy nào có GPU và đủ đĩa):

```bash
uv sync --locked --extra fetch
uv run vlm-probe dollarstreet-fetch --metadata <images_v2.csv> --images <ảnh>        # --topics a,b để chia lô
uv run vlm-probe dollarstreet-manifest --metadata <images_v2.csv> --images <ảnh> --output <manifest>
uv run vlm-probe run --config configs/clip_l14.json --manifest <manifest>/manifest.csv \
  --prompts protocol/prompts/dollarstreet.json --cache-dir <cache> --output <runs>/clip_l14__dollarstreet__en3 --device cuda
uv run vlm-probe run --config configs/siglip2_b16.json --manifest <manifest>/manifest.csv \
  --prompts protocol/prompts/dollarstreet.json --cache-dir <cache> --output <runs>/siglip2_b16__dollarstreet__en3 --device cuda
uv run vlm-probe analyze --run <runs>/clip_l14__dollarstreet__en3 --run <runs>/siglip2_b16__dollarstreet__en3 \
  --output <kết quả>
```

Chia lô: chạy fetch → manifest → run cho từng nhóm topic (xoá ảnh giữa các lô), rồi
`vlm-probe merge-runs --part <run lô 1> --part <run lô 2> ... --output <run gộp>` cho mỗi checkpoint.

Dùng `--allow-missing` khi tạo manifest từng lô. Đối chiếu hợp các ID sau khi gộp với tập ID dự kiến
từ metadata. Nếu thiếu ảnh, ghi số và lý do theo nhóm/lớp trước khi diễn giải kết quả.

## Thứ tự thực hiện

1. **Hai người audit.** Chốt ánh xạ topic→class, lấy ảnh và kiểm tra nhãn độc lập trước khi xem
   dự đoán. Ghi ID đã xem, phạm vi ảnh đã audit theo nhóm, cờ từng người và lý do loại sau khi
   xử lý bất đồng. Nếu audit theo mẫu vì thời gian, chốt cách lấy mẫu trước và ghi rõ phạm vi
   khi báo biến thể `audited`. Bảng trống chỉ cho biết chưa có loại trừ thủ công được ghi lại.
2. **Chốt protocol.** Đề xuất MSP làm score chính và mốc 80% coverage trên L4-calib làm ngưỡng
   trình bày chính. Báo margin, entropy, agreement, PID và các ngưỡng còn lại trong bảng độ nhạy.
   Giữ L1−L4-test là so sánh chính và báo L2–L3 mô tả. Chốt score,
   coverage/risk targets, quy tắc audit và class control trước khi xem E1 target. Ghi lựa chọn
   vào [protocol](../../protocol/README.md) rồi tag `protocol-v1`.
3. **Chạy E1.** Đổi `REPO_REF` của notebook sang tag chứa protocol đã audit trước khi phân tích
   xác nhận. Notebook lưu run theo commit. Xác nhận hai checkpoint có cùng ID, nhãn và vai trò hộ.
4. **Làm bảng và diễn giải.** Báo số ảnh, hộ, đúng và sai theo lớp × nhóm × checkpoint, cả trước
   và sau audit. Ghi số hộ có ít nhất một dự đoán đúng và số hộ có ít nhất một lỗi ở các lớp
   được dùng. Trình bày accuracy, AUROC_f cùng risk và coverage ở ngưỡng nguồn. Dùng đường
   risk–coverage và coverage thực đạt để so sánh ở các điểm coverage đã định trước.

Nhóm hai người làm audit, một người chuẩn bị dữ liệu/chạy GPU và một người làm bảng/CI, có thể
làm song song phần chuẩn bị trước khi freeze.

## Bảng proposal → output của `analyze`

| Proposal | Ở đâu |
|---|---|
| T1 fixed-threshold L4→L1: retained risk/coverage | `gaps.csv`, `metric` = `<kind>_<value>_risk` / `_coverage`; mục RQ2 của `report.md` |
| T2 AUROC_f gap (chính), AUGRC, accuracy | `gaps.csv`, `analysis=pooled`, `metric` = `auroc_f`, `augrc`, `accuracy` |
| T3 class-controlled | `gaps.csv`, `common_classes` giới hạn về support chung, `class_standardized` lấy trung bình AUROC_f trong lớp với trọng số chung tại điểm ước lượng. Bảng theo lớp/nhóm cần bổ sung riêng. |
| T4 label-audit sensitivity | `variant` = `all` vs `audited`; tỉ lệ loại theo mức ở `exclusions.csv` |
| T5 household-bootstrap CI, cross-checkpoint | `ci_low`/`ci_high`/`valid_resamples` mọi bảng; một `run` mỗi checkpoint, draw dùng chung |
| Số hộ, số đúng/sai theo nhóm | `groups.csv` |
| Temperature, PID, threshold đã fit | `fit.json` |
| Matched-coverage risk | `summary.csv` / `gaps.csv`, `metric` = `risk_at_<c>` và `coverage_at_<c>` (coverage thực đạt) |

## Suy luận và độ bất định

Bootstrap theo hộ, báo CI 95%, số lượt hợp lệ và số hộ có dữ liệu sau lọc. CI hiện tại có điều
kiện trên score và threshold đã fit ở L4. Với class-standardized AUROC_f, code hiện bỏ lớp có
AUROC_f không xác định và chuẩn hoá lại trọng số riêng mỗi nhóm trong mỗi draw. Trước khi dùng
CI này làm bằng chứng chính, kiểm tra số draw giữ được tập lớp cố định ở cả hai nhóm và bổ sung
phân tích với support và trọng số chung. Nếu quá ít draw hợp lệ, trình bày class control ở mức
mô tả và ghi giới hạn. Common-class pooled AUROC_f vẫn chịu ảnh hưởng của tỷ trọng lớp. Hai
checkpoint trên cùng hộ kiểm tra độ bền theo mô hình. CI riêng theo checkpoint chưa cho biết độ
bất định của chênh lệch giữa hai checkpoint.

`analyze` fit lại tham số score và threshold ở từng biến thể `all`/`audited` bằng L4-dev và
L4-calib tương ứng. Đọc chênh lệch giữa hai biến thể như độ nhạy của cả pipeline. Để kiểm
tra riêng tác động của việc loại ảnh đánh giá, dùng cùng score và ngưỡng đã fit cho cả hai.

Nếu fixed-threshold risk tăng, báo cỡ tăng và thay đổi coverage. Nếu CI của AUROC_f còn chứa cả
mức giảm đáng kể và mức gần 0, kết luận chưa đủ bằng chứng về ranking degradation. Khi accuracy
giảm, mức risk tại cùng coverage cũng có thể tăng dù ranking tương tự.

## Bổ sung thu nhập liên tục

Metadata có thu nhập USD/tháng dương và hữu hạn ở 403/403 hộ. Class map hiện có ảnh thuộc
396 hộ, gồm tối đa 299 hộ có vai trò đánh giá (L1–L3 và L4-test), trước tải và audit. Dùng
`log2(income)` để biểu diễn thu nhập tăng gấp đôi. Kế hoạch sau khi có dự đoán:

1. Trên tập đánh giá, với từng checkpoint, fit mô hình logistic mô tả xác suất đúng theo
   confidence, `log2(income)`, tương tác của hai biến và hiệu ứng cố định theo lớp. Báo tương
   tác và CI bootstrap theo hộ, cùng xu hướng accuracy theo income từ một fit chỉ dùng income
   và class. Tương tác đo mức thay đổi liên hệ score–đúng/sai. AUROC_f theo nhóm là phép
   đo ranking trực tiếp.
2. Dùng toàn bộ hộ còn ảnh sau audit trong một phân tích exploratory với cosine margin
   (score không fit tham số). Báo số hộ có dữ liệu, cỡ hiệu ứng và CI. Khi một mô hình khó
   ước lượng do thiếu support, ưu tiên biểu đồ mô tả và ghi số hộ, ảnh, đúng, sai theo từng
   khoảng thu nhập đã định trước.

Phân tích liên tục và bảng breakdown chưa có trong `analyze`. Có thể tính lại từ run embeddings
và `households.csv` trên CPU sau một lần inference cho mỗi checkpoint.
