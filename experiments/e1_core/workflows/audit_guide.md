# Rà nhãn E1 · Hướng dẫn nhanh

> **Lượt nộp 03/12 dùng rà nhãn tự động**, xem mục cuối. Quy trình chấm bằng người bên dưới vẫn giữ
> để kiểm tra lại hoặc dùng cho lượt sau.

Bộ `draft2` có 1.101 ảnh: 415 ảnh L1 và 686 ảnh L4-test. Thứ tự đã được xáo và người chấm không
thấy nhóm thu nhập, hộ hay dự đoán của model. Với trang chấm bằng phím, mỗi người dự kiến mất
khoảng 1–1,5 giờ.

## Người chấm

1. Giải nén `reviewer_pack`, mở `review.html` bằng Chrome hoặc Safari. Trang chạy offline, không cần
   mạng hay server.
2. Nhập tên rồi chấm theo rubric hiện trên trang. Phím `1`–`5` chọn cờ và tự sang ảnh kế, `N` để
   ghi chú, `U` để tới ảnh chưa chấm, `Z` để xem ảnh kích thước thật.
3. Tiến độ tự lưu trong trình duyệt. Nên bấm **Xuất CSV** (`⌘/Ctrl S`) sau mỗi khoảng 200 ảnh để có
   bản sao.
4. Chấm đủ thì xuất `review_<tên>.csv` và gửi cho Long. Không trao đổi cờ với người chấm kia trước
   khi gộp.

## Gộp và chạy lại (Long)

Chạy từ thư mục gốc repo:

```bash
audit=outputs/e1-audit/draft2
uv run --locked python experiments/e1_core/workflows/e1_audit.py merge \
  --queue $audit/reviewer_pack/queue.csv \
  --review-a $audit/review_Trang.csv --review-b $audit/review_Hoà.csv \
  --output $audit/proposed_label_audit.csv
```

Mở `proposed_label_audit.csv`. Với các hàng `exclude` còn trống, hai người chấm cùng xem lại và
điền `0` (giữ ảnh) hoặc `1` (loại ảnh), kèm lý do trong `note`. Sau đó:

```bash
uv run --locked python experiments/e1_core/workflows/e1_audit.py validate \
  --queue $audit/reviewer_pack/queue.csv --audit $audit/proposed_label_audit.csv
cp $audit/proposed_label_audit.csv protocol/dollarstreet/label_audit.csv
runs="<MyDrive>/vlm-data/results/e1/c9bdfa100011/kaggle-v4/runs"
MPLBACKEND=Agg uv run --locked vlm-probe analyze \
  --run "$runs/siglip2_b16__dollarstreet__en3" --run "$runs/clip_l14__dollarstreet__en3" \
  --protocol protocol/dollarstreet --output outputs/e1-analysis-audited
```

Bước `analyze` mất khoảng 1 phút trên CPU. Biến thể `audited` khi đó loại cả ảnh có cờ
`multi_topic` lẫn ảnh có `exclude=1`. Ghi số đã chấm, phân bố cờ theo nhóm, tỷ lệ đồng thuận và
Cohen's κ vào mục 6 của [báo cáo tổng hợp](../../../reports/2026-12-01__exploratory__e1-synthesis/report.md).

Trang chấm được sinh lại bằng
`uv run --locked python experiments/e1_core/workflows/audit_review_page.py <reviewer_pack>`.

## Rà nhãn tự động (lượt nộp 03/12)

[`e1_auto_audit_kaggle.py`](e1_auto_audit_kaggle.py) chạy trên Kaggle GPU, notebook private
`ltl1603/e1-auto-label-audit`. Script dựng lại đúng 1.101 ID của bộ `draft2` từ HF mirror trong
protocol (mã băm danh sách ID phải khớp `scope.csv`). Hai VLM khác họ với CLIP và SigLIP, là
Qwen2.5-VL-7B (A) và InternVL3-8B (B), chấm từng ảnh theo rubric ở trên. Cả hai không thấy nhóm thu
nhập, hộ hay dự đoán của model E1. Đầu ra `review_<model>.csv` có cùng định dạng với phiếu của người.

Luật phân xử được chốt trước khi xem kết quả ([`audit_auto_adjudicate.py`](audit_auto_adjudicate.py)):
`consensus` (chính) loại ảnh khi cả hai mô hình gắn cờ khác `ok`; `any` (độ nhạy) loại ảnh khi ít nhất
một mô hình gắn cờ khác `ok`.

```bash
audit=outputs/e1-audit/auto
uv run --locked python experiments/e1_core/workflows/e1_audit.py merge \
  --queue outputs/e1-audit/draft2/reviewer_pack/queue.csv \
  --review-a $audit/review_qwen2.5-vl-7b.csv --review-b $audit/review_internvl3-8b.csv \
  --reviewer-a qwen2.5-vl-7b --reviewer-b internvl3-8b --output $audit/merged.csv
uv run --locked python experiments/e1_core/workflows/audit_auto_adjudicate.py \
  --merged $audit/merged.csv --rule consensus --output $audit/label_audit_consensus.csv
```

Sau đó chạy `validate`, chép file vào `protocol/dollarstreet/label_audit.csv` và chạy `analyze` như phần
trên. Khi báo cáo, ghi rõ đây là rà nhãn tự động, kèm tỷ lệ gắn cờ theo nhóm và kết quả của cả hai luật.
