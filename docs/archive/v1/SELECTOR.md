# Selector

Bốn phương pháp chấm độ tin cậy và giữ/từ chối prediction ensemble hiện có; không chạy lại model.
Chưa kiểm chứng trên Food-101 hoặc dữ liệu Việt thật.

## Input và cấu hình

Dùng run model bốn file, đọc bằng loader chung, có revision thực và image processor trong `run.json`.
Run cũ thiếu metadata này cần tạo lại; artifact selector cũ cần fit lại (version mới: 2).
Logits được dựng lại theo công thức model đã kiểm chứng; cosine không được coi là xác suất.
Chọn một ngôn ngữ và ba template hiện có, không trộn ngôn ngữ.

[Manifest mẫu](examples/selectors/source/manifest.csv) và [target](examples/selectors/target/manifest.csv) chỉ minh họa schema, không chạy được vì chưa có ảnh/hash thật.
Mỗi bên có classes và source metadata riêng.
Source-dev bắt buộc có `dev_role=fit/calibration`; test để trống vai trò.
Không có tỷ lệ chia hoặc seed mặc định; target-dev chưa được dùng để hiệu chỉnh.

Điền đủ `language` (`en`, `vi`, `vi_nodiac`), `tau_grid`, `tau_a_grid` (danh sách số dương) và `target_risk` (0 đến 1) trong [config mẫu](examples/selectors/config.example.json).
Các giá trị null là placeholder, không phải cấu hình chạy được.

## Phương pháp

| Score | Ý nghĩa |
|---|---|
| max_confidence | Max softmax của logits ensemble |
| margin | Chênh hai cosine ensemble đứng đầu |
| agreement | Tỷ lệ template có prediction trùng ensemble |
| pid | `1/max(D,1e-10)`, D là KL disagreement có trọng số |

Tất cả score cao hơn nghĩa là ưu tiên giữ.
PID tính chất lượng template bằng ZPE-norm trên source-dev/fit, tìm cặp tau/tau_a tối đa correctness AUROC của prediction runner; đồng hạng chọn cặp nhỏ nhất theo thứ tự số.
Đóng băng chất lượng template và tham số sau fit; không tính lại từ test.
Đây là biến thể project, không phải tái lập đầy đủ paper: pool ba template, giữ prediction runner, tối ưu cả cặp theo AUROC và không fit c.
Xem [đối chiếu paper](docs/PID_PAPER_NOTES.md).

Threshold dùng source-dev/calibration: chọn coverage lớn nhất đạt risk mục tiêu, giữ khi score >= threshold và không tách nhóm score bằng nhau.
Nếu không có nghiệm giữ ít nhất một mẫu, phương pháp unavailable; không coi risk tập rỗng là 0.
Nếu fit chỉ có đúng hoặc chỉ có sai, PID unavailable, ba baseline vẫn chạy.
Risk calibration không bảo đảm risk test hoặc miền Việt; kết quả có thể chịu ảnh hưởng số lớp khác nhau.

## Sử dụng và output

```bash
uv run vlm-probe fit-selectors --run <source-dev-run> --config <config.json> --output <fit-dir>
uv run vlm-probe apply-selectors --run <test-run> --artifact <fit-dir>/selectors.json --output <apply-dir>
```

Thư mục output phải mới.
Fit xuất `selectors.json`: cấu hình, tham số PID, threshold, risk/coverage calibration, trạng thái và provenance.
Apply xuất `selector_scores.csv`: ID ảnh, domain/split, gold, prediction, correct, bốn score và cột `<method>_keep`.
`metadata.json` lưu artifact và provenance để truy lại cách tính.
Score/keep unavailable để trống khi không tính được; lý do nằm trong metadata.
Mismatch model/template hoặc thứ tự ảnh/lớp gây lỗi rõ, không tự đổi protocol; target được khác lớp và số lớp.

Phase metric dùng `correct` và `<method>_keep` để tính coverage và risk tại ngưỡng nguồn.
Dùng score để xếp hạng khi tính risk-coverage/AURC; không dùng nhãn test để chọn lại ngưỡng.
Lệnh `evaluate-transfer` bên dưới tính metric và biểu đồ RQ1-RQ2.

## Kiểm tra

Unit test dùng tensor và run giả, không tải model/dataset.
Chạy `uv run pytest -q` và `uv run ruff check src tests`.

## Metric và chuyển ngưỡng

```bash
uv run vlm-probe evaluate-transfer --source <source-test-apply-dir> --target <target-test-apply-dir> --config <metrics-config.json> --output <report-dir>
```

Điền `coverage_grid`, `bootstrap_resamples` (ít nhất 2), `bootstrap_seed` (số nguyên không âm) trong `examples/selectors/metrics.example.json`.
Hai input phải là test, cùng artifact nguồn; hash ảnh không trùng source-dev hoặc nhau.
Không dùng target-dev hoặc chọn lại ngưỡng bằng test.

Output gồm `metrics.json`, `summary.csv`, `curves.csv`, `comparisons.csv`, `report.md`, `risk_coverage.png` và `threshold_transfer.png`.
JSON lưu cấu hình và provenance; CSV dùng để làm bảng nghiên cứu.
RQ1 dùng accuracy, đường risk-coverage, AURC và risk tại coverage yêu cầu.
RQ2 dùng coverage/risk thực tế, chênh lệch so với target risk và target trừ source tại ngưỡng nguồn.

Ties được giữ cả nhóm; AURC = tổng risk mỗi nhóm nhân phần coverage tăng.
Coverage đạt được là mức lớn nhất không vượt yêu cầu; không gọi là cùng coverage nếu hai mức thực tế khác nhau.
Giữ 0 ảnh thì risk=null, không phải 0.
Threshold unavailable vẫn tính metric xếp hạng nếu có score.
CI 95% bootstrap ảnh trong lớp, ghép cặp giữa selector và độc lập giữa miền; artifact nguồn cố định.
Risk bootstrap không xác định bị bỏ, có số lượt hợp lệ; dưới 2 lượt thì CI=null.
CI không bao gồm bất định bước hiệu chỉnh source-dev.
Khác số lớp, độ chi tiết nhãn và chất lượng ảnh có thể gây nhiễu khi so hai miền.
