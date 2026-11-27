# Hoà · Phân tích độ nhạy theo thành phần lớp

**Đầu ra chính** là bảng thành phần dữ liệu và một bảng độ nhạy giải thích kết quả E1 còn giữ đến
đâu sau lọc theo metadata và giới hạn về lớp chung.

## Bắt đầu bằng metadata

1. Dùng CSV chính thức khớp SHA-256 trong protocol. Nếu máy chưa có CSV, lấy file
   `dataset_dollarstreet/images_v2.csv` từ ZIP đã xác minh. Dùng class map và `households.csv`
   cùng revision Long1 chọn. Kiểm tra ID duy nhất, mỗi hộ chỉ thuộc một vai trò, số ảnh và hộ theo
   nhóm, số lớp, lớp chung L1/L4-test và số ảnh có cờ `multi_topic`.
2. Dùng đoạn dưới để xuất bảng nhóm với CSV ở đường dẫn mặc định của repo. Có thể đổi `metadata`
   sang đường dẫn CSV đã lấy từ ZIP. Cột `multi_topic` đếm ảnh có nhiều lớp ứng viên từ metadata.

```bash
uv run --locked python - <<'PY'
from pathlib import Path
from collections import defaultdict
from runpy import run_path
from vlm_probe.datasets.dollarstreet import read_metadata, read_spec

protocol = Path('protocol/dollarstreet')
metadata = Path('data/raw/dollarstreet/images_v2.csv')
select = run_path('experiments/e1_core/workflows/e1_audit.py')['scoped_rows']
cohort = [scope for scope, _, _ in select(read_metadata(metadata, read_spec(protocol)), protocol)]
assert len({row['id'] for row in cohort}) == len(cohort)
by_group = defaultdict(list)
by_household = defaultdict(set)
for row in cohort:
    by_group[row['group']].append(row)
    by_household[row['household']].add(row['group'])
assert all(len(groups) == 1 for groups in by_household.values())
print('group,images,households,classes,multi_topic')
for group, rows in sorted(by_group.items()):
    print(group, len(rows), len({r['household'] for r in rows}),
          len({r['class_id'] for r in rows}), sum(r['multi_topic'] for r in rows), sep=',')
print('L1/L4-test shared classes:', len({r['class_id'] for r in by_group['L1']} &
                                          {r['class_id'] for r in by_group['L4-test']}))
PY
```

Draft 2 hiện cho 5.210 ID, 396 hộ, 15 lớp chung ở L1/L4-test và 72 ảnh có cờ `multi_topic` trên
cả cohort, gồm 3 ở L1 và 10 ở L4-test. Kiểm tra lại các số này khi đầu vào đổi.

## Khi nhận run và thư mục phân tích từ Tuấn

- Dùng `groups.csv`, `exclusions.csv` và `gaps.csv` để ghi ảnh/hộ/lớp còn lại, số bỏ do metadata
  và số bỏ theo người chấm nếu có. Nếu `label_audit.csv` còn trống, gọi biến thể `audited` của code
  là **lọc theo metadata**. Các trường hợp có cả hai cờ chỉ tính một lần trong tổng số ảnh loại.
- Trong `gaps.csv`, chọn `target=L1`, `score=msp` và `metric=auroc_f`. So `all/pooled` với
  `audited/pooled` để ghi độ nhạy của pipeline sau lọc. Trong cùng biến thể `audited`, so tiếp
  `pooled`, `common_classes` và `class_standardized`, kèm số lớp và `valid_resamples`. Khi quá ít
  hộ hoặc không đủ cả dự đoán đúng và sai trong một lớp, ghi giới hạn ngay trong bảng.
- Xuất bảng số đúng, sai và số hộ theo lớp cho L1 và L4-test nếu cần giải thích lớp nào thiếu
  support. Có thể tái dùng `prepare` và `selections` trong `src/vlm_probe/analysis.py` để lấy
  đúng chỉ số hàng, nhãn và trạng thái đúng/sai mà `analyze` đã dùng.
- Bàn giao code tổng hợp, bảng ảnh/hộ/lớp, bảng AUROC_f độ nhạy và đoạn diễn giải cho cả nhóm.
  Nếu cùng Trang rà một mẫu nhỏ, chốt ID trước khi xem dự đoán và ghi số đã xem trên số mục tiêu.
  Báo đây là kiểm tra mô tả trong mẫu.

## Phụ lục gộp phiếu nếu nhóm thực hiện human review

Sao chép phiếu B riêng. Đợi cả hai reviewer hoàn thành trên cùng tập ID, rồi mới gộp theo ID.

Từ thư mục gốc repo, sau khi đồng bộ môi trường `uv sync --locked`, đặt các đường dẫn trong lệnh
sau theo nơi đã tải bộ audit và hai file chấm:

```bash
audit_dir="outputs/e1-audit/draft2"
uv run --locked python experiments/e1_core/workflows/e1_audit.py merge \
  --queue "$audit_dir/reviewer_pack/queue.csv" \
  --review-a "$audit_dir/review_a.csv" \
  --review-b "$audit_dir/review_b.csv" \
  --output "$audit_dir/proposed_label_audit.csv"
```

Script kiểm tra thiếu, dư, trùng ID và cờ không hợp lệ. Hàng thống nhất được điền `exclude`
theo cờ, còn hàng bất đồng để trống cho hai reviewer xử lý. Chỉ chép bảng vào
[`protocol/dollarstreet/label_audit.csv`](../../../protocol/dollarstreet/label_audit.csv) sau khi
mọi hàng đã có quyết định 0 hoặc 1, Trang đã duyệt và lệnh sau chạy thành công:

```bash
uv run --locked python experiments/e1_core/workflows/e1_audit.py validate \
  --queue "$audit_dir/reviewer_pack/queue.csv" \
  --audit "$audit_dir/proposed_label_audit.csv"
```
