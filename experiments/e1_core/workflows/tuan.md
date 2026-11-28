# Tuấn · Phân tích error ranking và độ bất định

**Đầu vào đã có** gồm hai lượt chạy trên cùng 5.171 ảnh. Đọc `gaps.csv`, `groups.csv` và
`fit.json` rồi chọn từng checkpoint theo cột `run`.
[Bảng phân tích hai model](https://drive.google.com/drive/folders/1MQQqB_MkanjtuJjnBevN6MbF-0hmBzMw).

Embeddings và `run.json` nằm trong thư mục riêng của từng model.
[CLIP ViT-L/14](https://drive.google.com/drive/folders/1va3-ZJYRYQftKiR3rsaLAS8uZSjQX0DN) ·
[SigLIP 2 B/16](https://drive.google.com/drive/folders/1Yv_5HuOyDRBIuNc36GNKXgfTd45RMzbj).

## 1. Lập bảng chính từ kết quả đã có

Dùng accuracy và AUROC_f của MSP ở biến thể `all` để lập bảng theo checkpoint, ghi L4-test, L1 và chênh lệch
L1 − L4-test với CI 95%. Trong `groups.csv`, nhóm `L4` là L4-test. Đối chiếu 415 ảnh ở 38 hộ L1
và 678 ảnh ở 48 hộ L4-test. Báo số đúng, sai và số lượt bootstrap hợp lệ.

## 2. Tái lập trên CPU khi cần

Kiểm tra checkpoint revision, hash class map, thứ tự ID và hộ trong hai `run.json`. Chạy từ checkout
có protocol khớp `fit.json`, rồi đặt `runs_root` thành thư mục chứa hai run đã tải hoặc mount.
Lệnh dưới đọc embeddings đã lưu và tạo lại các bảng, hình và khoảng tin cậy.

```bash
runs_root="outputs/e1-runs"
MPLBACKEND=Agg uv run --locked vlm-probe analyze \
  --run "$runs_root/siglip2_b16__dollarstreet__en3" \
  --run "$runs_root/clip_l14__dollarstreet__en3" \
  --protocol protocol/dollarstreet \
  --output outputs/e1-analysis-paired-clip-siglip2
```

Phân tích dùng L4-dev cho temperature/PID, L4-calib cho ngưỡng, L4-test và L1 cho phép so sánh
chính. L2–L3 dùng để mô tả. Dùng tag, trạng thái Git và các hash trong `fit.json` để truy vết
kết quả. CI hiện tại có điều kiện trên score và ngưỡng đã fit. [Bảng đầu ra E1](../README.md#đọc-đầu-ra-của-analyze).
Khi bàn giao bảng chính, dẫn Hoà và Trang về thư mục phân tích đã dùng.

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
  chúng dùng chung ảnh và hộ. CI của mỗi checkpoint mô tả chênh lệch giữa hai nhóm thu nhập.

Bàn giao bảng accuracy/AUROC_f, thư mục kết quả chung và tóm tắt kết luận.
Đặt bản nhỏ dùng cho báo cáo dưới [`reports/`](../../../reports/README.md).
