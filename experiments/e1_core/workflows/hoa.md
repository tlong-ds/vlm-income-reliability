# Hoà · Phân tích độ nhạy theo thành phần lớp

**Đầu ra chính** là bảng thành phần dữ liệu và một bảng độ nhạy giải thích kết quả E1 còn giữ đến
đâu sau lọc theo metadata và giới hạn về lớp chung.

## Việc làm ngay với hai lượt chạy

1. Mở `cohort_flow.json` và `duplicate_content.csv` ở [thư mục lượt chạy](https://drive.google.com/drive/folders/1bP0LZ1UxIbSNLWAI_12aV7YZhlEIbbq4).
   Đối chiếu 5.210 ID ban đầu, 5.171 ảnh đã chạy và 39 ID bị loại. Tách các nhóm giữ một bản
   cùng hộ cùng nhãn khỏi các nhóm bị loại toàn bộ do xung đột hộ hoặc nhãn.
2. Dùng `images` trong `run.json` để đếm ảnh, hộ, lớp và đối chiếu các nhóm bị ảnh hưởng.
   Hai lượt dùng cùng cohort. [CLIP ViT-L/14](https://drive.google.com/drive/folders/1va3-ZJYRYQftKiR3rsaLAS8uZSjQX0DN) ·
   [SigLIP 2 B/16](https://drive.google.com/drive/folders/1Yv_5HuOyDRBIuNc36GNKXgfTd45RMzbj).
3. Dùng `groups.csv`, `exclusions.csv` và `gaps.csv` để đối chiếu số ảnh/hộ và độ nhạy.
   `L4` trong `groups.csv` là L4-test. [Bảng phân tích hai model](https://drive.google.com/drive/folders/1MQQqB_MkanjtuJjnBevN6MbF-0hmBzMw).

## Đối chiếu cohort trước xử lý trùng

Dùng `images_v2.csv` từ `vlm-data/dollarstreet/`, cùng class map và `households.csv` theo
snapshot `c9bdfa100011`. Đoạn dưới kiểm tra ID duy nhất, vai trò hộ, thành phần lớp và cờ
`multi_topic` trước xử lý trùng. Đổi `metadata` theo vị trí CSV đã tải hoặc mount.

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

Metadata Draft 2 có 5.210 ID, 396 hộ, 15 lớp chung ở L1/L4-test và 72 ảnh có cờ `multi_topic`
trước xử lý trùng. Dùng `groups.csv` để lấy số sau xử lý trùng.

## Phân tích độ nhạy theo lớp

- Dùng `groups.csv`, `exclusions.csv` và `gaps.csv` để ghi ảnh/hộ/lớp còn lại, số bỏ do metadata
  và số bỏ theo người chấm nếu có. Nếu `label_audit.csv` còn trống, gọi biến thể `audited` của code
  là **lọc theo metadata**. Các trường hợp có cả hai cờ chỉ tính một lần trong tổng số ảnh loại.
- Trong `gaps.csv`, tách hai checkpoint theo cột `run`. Chọn `target=L1`, `score=msp` và
  `metric=auroc_f` cho mỗi checkpoint. So `all/pooled` với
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
