# E1 · Rà nhãn: sàng lọc kép và phân xử

> Phạm vi: bộ `draft2`, gồm 1.101 ID (415 ảnh L1 và 686 ảnh L4-test, trong đó có 8 ID đã bị loại khi xử lý
> trùng). Hai VLM sàng lọc toàn bộ. Mọi ảnh bị ít nhất một VLM gắn cờ đều do người xem và quyết định.
> Người chấm và VLM đều không thấy nhóm thu nhập, hộ hay dự đoán của CLIP/SigLIP.
> Script: `experiments/e1_core/workflows/e1_auto_audit_kaggle.py`, `audit_human_adjudicate.py`,
> `e1_auto_audit_apply.sh`, `audit_auto_adjudicate.py`, `audit_spotcheck_compare.py`,
> `e1_class_dropout.py`, `e1_relabel_class.py`. Chạy lại phân tích sau phân xử: `e1_human_audit_apply.sh`
> (kết quả `outputs/e1-audit/human/`); prompt "light source": `e1_light_source_rerun.sh` với
> [`class_map_light_source.csv`](class_map_light_source.csv) (kết quả `outputs/e1-relabel-light-source/`).

## Tóm tắt

- **Người quyết định loại 91/415 ảnh L1 (22%) và 20/678 ảnh L4-test (3%).** Tỷ lệ loại ở L1 cao hơn theo quy trình này.
- **Vai trò trong bài.** Rà nhãn kiểm tra độ nhạy của kết quả với ảnh bị gắn cờ vì nhãn không khớp hoặc mơ hồ.
  Ảnh bị loại chiếm 40% (CLIP) và 36% (SigLIP 2) lỗi ở L1,
  nhưng đa số là lỗi **ít tự tin**: chỉ 4 và 6 lỗi có MSP ≥ 0,9, so với 17 và 33 lỗi tự tin trên các ảnh L1 còn
  lại. Sau khi loại, chênh lệch accuracy thu hẹp và chênh lệch AUROC_f gộp vẫn âm.
- **Sau rà nhãn, khoảng cách vẫn rõ:** ΔAUROC_f CLIP −0,104 [−0,154; −0,054], SigLIP 2 −0,141 [−0,193; −0,089].
  Risk tại ngưỡng L4-calib vẫn tăng +0,120 và +0,151.
- **Kết hợp audit và chuẩn hoá theo lớp.** Còn sáu lớp đủ đúng/sai cho mỗi checkpoint. CI của CLIP chứa 0.
  CI của SigLIP 2 vẫn nằm dưới 0, trên tập lớp hẹp và nhạy với support trong bootstrap.
- **Phần lớn cờ của VLM bị người bác** (215/326), chủ yếu do VLM chấm theo *tên* lớp thay vì định nghĩa topic.
  Ví dụ đèn dầu dưới nhãn "light fixture". Vì vậy luật thuần VLM loại quá tay: luật đồng thuận loại 167 ảnh L1,
  so với 91 ảnh mà người loại.
- **Tên lớp "light fixture" không khớp ảnh L1,** nhưng không giải thích được khoảng cách. Bỏ hẳn lớp này, hoặc
  prompt bằng tên topic "light source", khoảng cách vẫn âm và CI loại 0.

## 1. Thiết kế

| Bước | Ai | Phạm vi | Ghi chú |
|---|---|---|---|
| Sàng lọc A | Qwen2.5-VL-7B-Instruct | 1.101 ảnh | Tên lớp và rubric 5 cờ |
| Sàng lọc B | InternVL3-8B | 1.101 ảnh | Tên lớp và rubric 5 cờ |
| **Quyết định** | **Người (Long)** | **326 ảnh bị A hoặc B gắn cờ** | Trang chấm offline, xáo thứ tự (seed 20261203), hiện tên lớp **kèm định nghĩa theo topic** |
| Giữ nguyên | không cần xem | 773 ảnh cả A và B chấm `ok` | `exclude=0` |
| Mẫu kiểm tra | Người (Long) | 60 ảnh ngẫu nhiên (seed 20261202) | Chấm trước, chỉ hiện tên lớp; dùng để ước lượng số sót |
| Tham khảo | Qwen3-VL-8B-Instruct | 1.101 ảnh | Có định nghĩa lớp; chỉ là độ nhạy |

Hai ID bị A hoặc B gắn cờ đã bị loại khi xử lý trùng, nên không đưa vào gói chấm. Chúng nằm ngoài cohort phân tích.
Quyết định cuối nằm trong `label_audit_human.csv` (cột `human_flag`, `exclude`). Phiếu chấm gốc là
`human_review_flagged.csv`; khoá nhóm và cờ VLM nằm trong `human_review_scope.csv`.
`protocol/dollarstreet/label_audit.csv` **không** bị sửa: phân tích chạy trên một bản sao protocol, nên biến thể
`audited` trong báo cáo của các thành viên vẫn chỉ có nghĩa là lọc theo metadata.

## 2. Quyết định của người

| Nhóm | Đã xem | ok | mismatch | ambiguous | multi_topic | Loại / cả nhóm |
|---|---:|---:|---:|---:|---:|---:|
| L1 | 218 | 127 | 50 | 38 | 3 | **91 / 415 (22%)** |
| L4-test | 108 | 88 | 3 | 8 | 9 | **20 / 678 (3%)** |

Các lớp bị loại nhiều nhất:
- **L1:** `light_fixture` 17/56, `spices` 14/24, `toothbrush` 12/16, `hand_soap` 11/29, `light_switch` 10/12,
  `front_door` 7/15, `toy` 7/13.
- **L4-test:** `light_fixture` 16/22, `hand_soap` 3/20.

**Cờ VLM bị người bác** (người chấm `ok`):
- L1: 127 ảnh, nhiều nhất `light_fixture` 39, `stove` 26, `hand_soap` 18.
- L4-test: 88 ảnh.

Trong 212 ảnh cả A và B cùng gắn cờ, người loại 97 ảnh. Trong 114 ảnh chỉ một VLM gắn cờ, người loại 14 ảnh.

**Độ nhất quán và số sót:**
- 21 ảnh xuất hiện ở cả mẫu 60 ảnh lẫn gói 326 ảnh. Hai lần chấm khớp nhau ở 16/21 ảnh về quyết định `ok` hay
  không. Cả 5 ca đổi đều theo hướng từ có cờ sang `ok`: 3 ảnh `light_fixture`, 1 `stove`, 1 `light_switch`.
  Nguyên nhân là gói 326 ảnh có hiện định nghĩa lớp.
- Trong mẫu 60 ảnh, những ảnh cả A và B đều chấm `ok` gồm 12 ảnh L1 và 27 ảnh L4-test. Người gắn cờ 2/12 ảnh L1
  (1 `stove` ambiguous, 1 `toothbrush` multi_topic) và 0/27 ảnh L4-test. Vậy vẫn có thể còn một ít nhãn nhiễu
  trong 197 ảnh L1 không được người xem.

## 3. Ảnh hưởng tới các so sánh chính

Biến thể đã lọc metadata rồi loại thêm ảnh theo rà nhãn. Gộp lớp, MSP; CI 95% bootstrap 2.000 lượt theo hộ.

| Bộ lọc | Ảnh L1 / L4-test | Mô hình | ΔAccuracy | ΔAUROC_f | ΔCoverage | ΔRisk |
|---|---|---|---|---|---|---|
| Chỉ lọc metadata | 412 / 668 | CLIP | −0,356 [−0,404; −0,308] | −0,122 [−0,169; −0,079] | −0,350 [−0,407; −0,288] | +0,141 [0,093; 0,187] |
| | | SigLIP 2 | −0,368 [−0,416; −0,319] | −0,146 [−0,192; −0,098] | −0,372 [−0,424; −0,321] | +0,174 [0,114; 0,231] |
| **Rà nhãn (người quyết định)** | **323 / 648** | CLIP | −0,270 [−0,323; −0,216] | **−0,104 [−0,154; −0,054]** | −0,276 [−0,330; −0,219] | +0,120 [0,070; 0,170] |
| | | SigLIP 2 | −0,307 [−0,359; −0,250] | **−0,141 [−0,193; −0,089]** | −0,298 [−0,350; −0,247] | +0,151 [0,094; 0,206] |

Sau rà nhãn, accuracy L1 là 0,669 (CLIP) và 0,635 (SigLIP 2); ở L4-test là 0,938 và 0,941. Trên 15 lớp chung,
ΔAUROC_f là −0,102 và −0,138. Chuẩn hoá theo lớp chỉ còn 6 lớp: CLIP −0,115 [−0,252; +0,001],
SigLIP 2 −0,193 [−0,346; −0,063].

CI của CLIP tương thích với cả suy giảm đáng kể và chênh lệch gần 0. Trong 739/2.000 lượt bootstrap của CLIP
và 723/2.000 lượt của SigLIP 2, hai nhóm dùng các tập lớp khác nhau. Khi một lớp trong lượt lấy mẫu mất hết
dự đoán đúng hoặc sai, AUROC_f của lớp đó không xác định và trọng số được chuẩn hoá lại trên các lớp còn lại
trong từng nhóm. [Kết quả theo nhóm và biến thể](../../outputs/e1-audit/human/analysis/gaps.csv)

**Tham khảo: các luật thuần VLM, không có người quyết định.** Các luật này chỉ dùng để so sánh, không phải kết quả rà nhãn.

| Luật | Ảnh L1 / L4-test | ΔAUROC_f CLIP | ΔAUROC_f SigLIP 2 |
|---|---|---|---|
| A ∧ B (cả hai gắn cờ) | 248 / 623 | −0,068 [−0,116; −0,023] | −0,083 [−0,134; −0,034] |
| A ∨ B (một trong hai) | 197 / 562 | −0,038 [−0,102; 0,018] | −0,043 [−0,081; −0,004] |
| C · Qwen3-VL có định nghĩa | 331 / 644 | −0,104 [−0,145; −0,064] | −0,150 [−0,204; −0,098] |

Hai luật A ∧ B và A ∨ B loại nhiều ảnh L1 mà người giữ lại, đặc biệt là đèn và bếp, nên làm khoảng cách nhỏ hơn
so với khi người quyết định. Mô hình C có định nghĩa lớp cho kết quả gần với người nhất.

## 4. Lớp "light fixture" (hậu kiểm)

Ba topic "Light source" của Dollar Street được gộp vào tên lớp "light fixture". Ảnh L1 của lớp này là đèn pin,
đèn dầu và bếp lửa.

| Phân tích (biến thể `all`) | CLIP | SigLIP 2 |
|---|---|---|
| Kết quả chính | −0,115 [−0,161; −0,071] | −0,125 [−0,177; −0,072] |
| Bỏ hẳn `light_fixture` | −0,113 [−0,157; −0,069] | −0,108 [−0,164; −0,051] |
| Prompt bằng tên topic "light source" | −0,110 [−0,157; −0,067] | −0,108 [−0,153; −0,057] |
| Khoảng giá trị khi bỏ một lớp bất kỳ | −0,083 (bỏ `stove`) đến −0,150 (bỏ `cooking_pot`) | −0,094 (bỏ `stove`) đến −0,167 (bỏ `cooking_pot`) |

Prompt "light source" dùng lại embedding ảnh và chỉ mã hoá lại 3 prompt. Mô hình trên máy tái tạo đúng embedding
chữ cũ, sai số dưới 5e-7. Tên mới giúp L1 rất ít: ảnh đèn L1 đoán đúng tăng từ 13 lên 18/56 với SigLIP 2. Đổi lại
L4-test tệ đi: đèn trần bị đoán thành "light switch" (17 ảnh với CLIP, 40 ảnh với SigLIP 2), nên accuracy L4-test
giảm từ 0,922 xuống 0,892 và từ 0,920 xuống 0,854. Kết quả nằm trong `analysis_light_source/` và `class_dropout.csv`.

## 5. Rà ánh xạ topic → lớp

Long xem 19 ánh xạ topic → lớp trên trang `classmap_review_page.py`: tên lớp dùng trong prompt, số ảnh theo mức
thu nhập và 6 ảnh ngẫu nhiên mỗi nhóm L1, L4-test. Trang không hiện dự đoán. Kết quả (`classmap_review.csv`): 18
ánh xạ đúng, kể cả ba topic đèn gộp vào `light_fixture`; topic `Boat` không có ảnh L1 hay L4-test (chỉ 5 ảnh ở
L2, L3, L4-dev) nên không đánh giá và không ảnh hưởng so sánh chính. Không sửa class map.

## 6. Đọc kết quả

- **Khoảng cách accuracy thu hẹp** sau khi loại ảnh theo audit. ΔAccuracy tiến từ khoảng −0,36 về −0,27 và −0,31.
- **Khoảng cách error ranking gộp vẫn âm** sau rà nhãn, với CI nằm dưới 0 cho cả hai checkpoint. Các ảnh được
  hai VLM cho qua vẫn có thể chứa nhãn mơ hồ. Sau khi đồng thời chuẩn hoá theo lớp, kết quả CLIP chưa đủ rõ.
- **Confidence của ảnh bị loại.** Ở L1, CLIP sai 71/91 ảnh bị loại và chỉ 4 lỗi có MSP ≥ 0,9. Trên 324
  ảnh còn lại có 17 lỗi như vậy (SigLIP 2: 6 so với 33). AUROC_f L1 chỉ tăng từ 0,825 lên 0,845 (CLIP) và từ 0,791
  lên 0,805 (SigLIP 2) khi bỏ các ảnh này (biến thể `all`).
- **VLM không thay được người trong việc quyết định nhãn:** nó chấm theo tên lớp và loại quá tay ở L1. VLM chỉ
  phù hợp làm bước sàng lọc.
