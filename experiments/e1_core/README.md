# E1 · Độ tin cậy dưới thay đổi nhóm thu nhập

E1 so sánh **L1 và L4-test trên Dollar Street** với CLIP ViT-L/14 và SigLIP 2 B/16. Hai
checkpoint dùng cùng ảnh, lớp ứng viên và prompt pool. Phân tích tách ba đại lượng.

| Đại lượng | Cách đọc |
|---|---|
| Accuracy | Tỷ lệ đúng trên toàn bộ ảnh của nhóm |
| AUROC_f | Xác suất một dự đoán đúng có confidence cao hơn một dự đoán sai, cộng nửa trọng số cho đồng hạng |
| Risk và coverage tại ngưỡng nguồn | Tỷ lệ sai trong số dự đoán giữ lại và tỷ lệ dự đoán được giữ khi dùng cùng ngưỡng trên L4-test và L1 |

Rank tốt hơn giúp ưu tiên loại dự đoán sai. Hiệu quả khi chuyển ngưỡng còn phụ thuộc vào phân
phối confidence và accuracy của từng nhóm. Báo cả ba đại lượng để kiểm tra các cách giải thích.

## Phạm vi và trạng thái

Draft 2 dùng các mốc thu nhập hộ 60, 240 và 960 USD/tháng. L4-dev dùng để fit tham số score.
L4-calib dùng để chọn ngưỡng. L4-test và L1 là hai nhóm đánh giá chính. L2–L3 phục vụ mô tả.
[Protocol E1](../../protocol/README.md) ghi quy tắc chọn và cố định các tập theo hộ.

Số dưới đây tính từ metadata đã kiểm tra SHA-256 và class map Draft 2, trước kiểm tra tệp
ảnh và rà nhãn.

| Tập | Ảnh | Hộ | Lớp có nhãn |
|---|---:|---:|---:|
| L1 | 415 | 38 | 15 |
| L2 | 1.221 | 99 | 17 |
| L3 | 1.513 | 114 | 17 |
| L4-dev | 677 | 49 | 17 |
| L4-calib | 698 | 48 | 16 |
| L4-test | 686 | 48 | 16 |
| **Tổng** | **5.210** | **396** | **17** |

L1 và L4-test có 15 lớp chung. Hai nhóm chỉ có hộ ở cùng hai nước, gồm Ấn Độ (3/8 hộ) và
Tanzania (1/1 hộ), theo thứ tự L1/L4-test. So sánh trong cùng nước chỉ dùng để mô tả với cỡ mẫu
hiện tại. Thu nhập và địa lý cùng thay đổi trong cohort này.

Notebook và pipeline phân tích đã có. Draft 2 đang ở giai đoạn thăm dò, bảng audit ảnh hiện
chỉ có header. [Gate A](../gate_a/README.md) lưu các lượt pilot trước E1 dùng ngưỡng GeoDE châu
Âu. [Reports](../../reports/README.md) là nơi công bố các bảng và hình có thể truy vết.

## Chạy E1

### Colab hoặc Kaggle

1. Mở [notebook E1](../../notebooks/e1_colab_kaggle.ipynb) trên runtime GPU có Internet và cấp
   notebook secret `GITHUB_TOKEN` có quyền đọc repo. Chọn `REPO_REF` theo commit hoặc tag chứa
   protocol của lượt chạy. Draft 2 được pin sẵn trong notebook.
2. Trên Colab, notebook ưu tiên ZIP Dollar Street v4 trong `MyDrive/vlm-data/dollarstreet/` hoặc
   thư mục con `official-v4/`. Khi chạy trên Kaggle hoặc Colab thiếu ZIP, notebook lấy CSV từ
   Kaggle và ảnh từ Hugging Face. [Hướng dẫn nguồn dữ liệu](../../docs/DATA_FORMAT.md).
3. Chọn checkpoint trong `MODELS`. Để có kết quả đầu tiên, chạy `siglip2_b16` trên đủ cohort.
   Chạy `clip_l14` trên cùng đầu vào để đối chiếu độ bền theo checkpoint. Khi chia lô, kiểm tra
   hợp các ID sau gộp với manifest dự kiến.
4. Lấy run và thư mục phân tích ở `MyDrive/vlm-runs/e1/<commit>/<nguồn>/` trên Colab hoặc
   `/kaggle/working/e1/<commit>/<nguồn>/` trên Kaggle. Bàn giao cả `run.json`, embeddings và
   kết quả phân tích. [Workflow nhóm](workflows/README.md).

### Dòng lệnh

Tại thư mục gốc repo, lưu CSV v4 chính thức ở đường dẫn `metadata` bên dưới. Các lệnh minh hoạ
một lượt SigLIP 2 dùng ảnh từ Hugging Face. Phần phân tích chạy trên CPU từ run đã lưu.

```bash
uv sync --locked --extra fetch
metadata=data/raw/dollarstreet/images_v2.csv
images=data/raw/dollarstreet/hf
manifest=outputs/e1-manifest
run_dir=outputs/e1-runs/siglip2_b16__dollarstreet__en3

uv run --locked --extra fetch vlm-probe dollarstreet-fetch \
  --metadata "$metadata" --images "$images"
uv run --locked vlm-probe dollarstreet-manifest \
  --metadata "$metadata" --images "$images" --output "$manifest"
uv run --locked vlm-probe run --config configs/siglip2_b16.json \
  --manifest "$manifest/manifest.csv" --prompts protocol/prompts/dollarstreet.json \
  --cache-dir outputs/e1-cache --output "$run_dir" --device cuda
uv run --locked vlm-probe analyze --run "$run_dir" \
  --protocol protocol/dollarstreet --output outputs/e1-analysis-exploratory
```

Với CLIP, dùng `configs/clip_l14.json` và một thư mục run riêng. Thêm một `--run` cho
checkpoint thứ hai khi phân tích chung. Các run phải khớp thứ tự ID ảnh, lớp và hộ. Chọn một
thư mục đầu ra mới cho mỗi lần chạy phân tích.

Khi tải theo lô, dùng `dollarstreet-fetch --topics` và `dollarstreet-manifest --allow-missing`
cho từng lô, rồi gộp bằng `vlm-probe merge-runs --part RUN_1 --part RUN_2 --output RUN_GỘP`.
Các lô phải rời nhau theo ID. Đối chiếu đủ ID sau gộp; ghi số ảnh thiếu và lý do theo nhóm, lớp.

## Đọc đầu ra của analyze

Bảng chính dùng `variant=all`, `analysis=pooled`, `target=L1` và `score=msp`. E1 fit
temperature trên L4-dev và chọn ngưỡng MSP với coverage mục tiêu 80% trên L4-calib. Bảng chuyển
ngưỡng ghi coverage thực đạt cùng risk của từng nhóm.

| File | Dùng để |
|---|---|
| `gaps.csv` | Ước lượng L1 − L4-test và CI theo hộ cho accuracy, AUROC_f và các phép đo chuyển ngưỡng |
| `summary.csv` | Metric theo nhóm. `risk_at_<c>` và `coverage_at_<c>` cho so sánh ở coverage tương đương |
| `groups.csv`, `exclusions.csv` | Số ảnh, hộ, đúng/sai và số ảnh loại theo nhóm |
| `fit.json` | Revision, hash protocol, tham số confidence, ngưỡng và cấu hình bootstrap |
| `risk_coverage.png` | Đường MSP trên biến thể lọc. Ghi cohort trong chú thích nếu dùng hình này cạnh bảng chính |

Các dòng `coverage_0.8_risk` và `coverage_0.8_coverage` trong `gaps.csv` giữ cố định ngưỡng từ
L4-calib. So sánh tại coverage tương đương dùng ngưỡng riêng theo nhóm và mô tả một phép đo khác.

## Các kiểm tra độ nhạy

- **Lọc ảnh.** `audited` áp các cờ loại từ protocol. Khi bảng audit chỉ có header, đây là lọc cờ
  `multi_topic` từ metadata. Nếu rà nhãn một mẫu, ghi số và phạm vi ảnh thật sự đã xem. Cohort
  1.101 ảnh ở L1 và L4-test là phạm vi cho lượt rà đầy đủ. Chọn ID và tiêu chí rà trước khi
  xem dự đoán của mô hình.
- **Thành phần lớp.** Trong biến thể lọc, so `pooled`, `common_classes` và `class_standardized`.
  Tập lớp chung vẫn có thể khác tỷ trọng. Bản chuẩn hóa lấy trung bình AUROC_f trong lớp theo
  trọng số chung ở điểm ước lượng. Mỗi draw bootstrap bỏ lớp khi thiếu một outcome và chuẩn hóa
  lại trọng số, nên cần kiểm tra support trước khi diễn giải CI theo lớp.
- **Tham số.** `analyze` fit lại confidence và ngưỡng theo từng biến thể, nên chênh lệch giữa
  chúng đo độ nhạy của cả pipeline. Muốn cô lập tác động lọc ảnh đánh giá, giữ score và ngưỡng
  đã fit cố định. `margin`, `entropy`, `agreement` và `pid` hỗ trợ kiểm tra độ nhạy theo score.

## Suy luận và độ bất định

Báo CI 95%, số lượt bootstrap hợp lệ, số hộ và số đúng/sai. Bootstrap lấy mẫu lại theo hộ và giữ
cố định tham số cùng ngưỡng đã fit. Với 38 hộ L1, CI rộng có thể tương thích với cả suy giảm
đáng kể lẫn mức gần 0. Khi đó ghi chưa đủ bằng chứng để xác định mức suy giảm. Hai checkpoint
dùng chung các hộ, nên kết quả đối chiếu phản ánh độ bền theo mô hình trên cohort này.

## Bổ sung thu nhập liên tục

Metadata có thu nhập dương và hữu hạn ở 403 hộ. Class map giữ ảnh của 396 hộ, gồm tối đa
299 hộ đánh giá trong L1–L3 và L4-test. Tính `log2(income)` để biểu diễn mỗi lần thu nhập tăng
gấp đôi. Đây là phần bổ sung có thể tính từ embeddings và `households.csv` trên CPU.

1. Trên các hộ đánh giá, ước lượng xác suất đúng theo confidence, `log2(income)`, tương tác
   giữa hai biến và hiệu ứng cố định theo lớp. Báo CI theo hộ và mô tả accuracy theo thu nhập.
   Tương tác đo thay đổi trong liên hệ giữa confidence và đúng/sai.
2. Với phân tích thăm dò trên mọi hộ còn ảnh, có thể dùng cosine margin, một score tính trực tiếp
   từ độ tương đồng cosine. Báo cỡ mẫu và độ bất định; dùng biểu đồ mô tả nếu support quá thấp.

Mô hình thu nhập liên tục và bảng đúng/sai theo từng lớp là phần phân tích bổ sung ngoài đầu ra
hiện tại của `analyze`.
