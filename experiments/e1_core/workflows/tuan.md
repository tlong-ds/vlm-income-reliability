# Tuấn · Phân tích error ranking và độ bất định

**Đầu vào** gồm revision cấu hình và ít nhất một run đủ 5.210 ảnh nếu giữ Draft 2. Có thể bắt
đầu từ bộ test trong khi Long1 chạy GPU. Dùng cùng cấu hình khi bổ sung checkpoint thứ hai.

## 1. Chuẩn bị trước khi có run

```bash
uv sync --locked
uv run --locked pytest -q tests/test_analysis.py tests/test_reliability.py
```

Chuẩn bị bảng accuracy và AUROC_f có hàng L4-test, L1 và chênh lệch L1 − L4-test với CI 95%.
Chốt score chính MSP với nhóm. Chuẩn bị đối chiếu số đúng, sai, số hộ và số lượt bootstrap hợp lệ
để đánh giá độ ổn định của AUROC_f.

## 2. Kiểm tra và chạy phân tích khi có kết quả

Nhận run đầu tiên từ Long1, gồm embeddings và `run.json`. Kiểm tra revision của checkpoint,
hash class map, số ID, nhãn và hộ. Notebook E1 có thể đã chạy `analyze`. Lệnh dưới tái lập
trên CPU từ run SigLIP 2 đầu tiên. Chạy từ checkout chứa cùng protocol và đặt `runs_root`
thành thư mục chứa run đã tải về hoặc đã mount.

```bash
runs_root="outputs/e1-runs"
uv run --locked vlm-probe analyze \
  --run "$runs_root/siglip2_b16__dollarstreet__en3" \
  --protocol protocol/dollarstreet \
  --output outputs/e1-analysis-exploratory-siglip2
```

Khi có CLIP ViT-L/14, thêm `--run "$runs_root/clip_l14__dollarstreet__en3"` và đổi thư mục đầu ra.
Trước khi phân tích chung, kiểm tra hai run dùng cùng thứ tự ID, class IDs và household.

Phân tích dùng L4-dev cho temperature/PID, L4-calib cho ngưỡng, L4-test và L1 cho phép so sánh
chính. L2–L3 dùng để mô tả. Dùng tag, trạng thái Git và các hash trong `fit.json` để truy vết
kết quả. CI hiện tại có điều kiện trên score và ngưỡng đã fit. [Bảng đầu ra E1](../README.md#bảng-proposal--output-của-analyze).
Gửi thư mục `analyze` chung và đường dẫn tới run gốc cho Hoà và Trang ngay khi có output.

## 3. Hoàn thiện bảng và diễn giải

- Trong `gaps.csv`, dùng `target=L1`, `variant=all`, `analysis=pooled`, `score=msp` và
  `metric` là `accuracy` hoặc `auroc_f`. Đối chiếu `groups.csv` để báo số đúng/sai và số hộ trong
  mỗi nhóm. Báo `valid_resamples` cùng CI. AUROC_f cần có cả dự đoán đúng lẫn sai.
- Dùng bảng chuyển ngưỡng của Trang và phân tích theo lớp của Hoà để đối chiếu với nhận định
  về ranking. Nếu nhóm muốn kiểm tra thêm một confidence score, dùng các dòng `margin` có sẵn
  từ cùng run và trình bày như phân tích độ nhạy.
- Nếu hoàn thành bảng chính sớm, bổ sung `log2(income)` trên CPU
  từ embeddings và vai trò hộ. [Kế hoạch thu nhập liên tục](../README.md#bổ-sung-thu-nhập-liên-tục)
- Viết kết luận về ranking. Nếu CI còn bao gồm cả mức giảm đáng kể và
  giá trị gần 0, ghi **chưa đủ bằng chứng về suy giảm ranking**. Khi báo hai checkpoint, nêu rằng
  chúng dùng chung các hộ.

Bàn giao bảng accuracy/AUROC_f, thư mục kết quả chung và tóm tắt kết luận.
Đặt bản nhỏ dùng cho báo cáo dưới [`reports/`](../../../reports/README.md).
