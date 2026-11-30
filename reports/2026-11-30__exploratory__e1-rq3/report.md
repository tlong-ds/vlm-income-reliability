# Phân tích độ nhạy theo thành phần lớp của kết quả E1 trên Dollar Street

## Tóm tắt

Nghiên cứu này kiểm tra mức độ bền vững của kết quả E1 khi thay đổi thành phần dữ liệu. E1 so sánh khả năng của điểm tin cậy MSP trong việc phân biệt dự đoán đúng và dự đoán sai giữa nhóm hộ thu nhập thấp nhất (L1) và nhóm hộ thu nhập cao nhất dùng để đánh giá (L4-test). Hai mô hình được khảo sát là CLIP ViT-L/14 và SigLIP 2 B/16, trên cùng 5.171 ảnh thuộc 396 hộ. Xem xét hai nguồn sensitivity: bước lọc ảnh theo metadata và việc giới hạn phép so sánh vào các lớp đối tượng chung giữa hai nhóm.

Các kết quả chính như sau: Thứ nhất, bước lọc metadata chỉ loại 1,4% ảnh, hầu như không đổi AUROC_f của L1, nhưng làm AUROC_f của L4-test tăng (+0,009 với CLIP và +0,020 với SigLIP), vì các ảnh bị loại có tỉ lệ sai cao ở L4. Thứ hai, khoảng cách giữa L1 và L4-test luôn âm ở cả hai mô hình và mọi thiết lập, từ −0,115 đến −0,235, và khoảng tin cậy 95% đều không chứa 0. Thứ ba, cơ cấu lớp không giải thích được khoảng cách này: giới hạn vào 15 lớp chung chỉ làm khoảng cách đổi tối đa 0,003, còn chuẩn hoá theo lớp vẫn cho khoảng cách âm nhưng dựa trên rất ít lớp nên kém chắc chắn. Thứ tư, lỗi ở L1 tập trung vào một số ít lớp, đặc biệt là `light_fixture`, `spices`, `stove` và `plate_of_food`.

## Tóm tắt kết quả

**Các số liệu chính** (AUROC_f với điểm tin cậy MSP, target L1, so với L4-test)

| Chỉ số | CLIP ViT-L/14 | SigLIP 2 B/16 |
|-|-|-|
| AUROC_f của L1, chưa lọc (all) | 0,825 | 0,791 |
| AUROC_f của L1, đã lọc metadata (audited) | 0,827 | 0,789 |
| AUROC_f của L4-test, chưa lọc | 0,940 | 0,915 |
| AUROC_f của L4-test, đã lọc | 0,949 | 0,935 |
| Chênh L1 so với L4-test, chưa lọc | −0,115 | −0,125 |
| Chênh L1 so với L4-test, đã lọc | −0,122 | −0,146 |
| Chênh khi chỉ giữ 15 lớp chung | −0,120 | −0,142 |
| Chênh khi chuẩn hoá theo lớp | −0,146 (8 lớp) | −0,235 (7 lớp) |
| Khoảng tin cậy 95% của chênh, đã lọc | −0,169 đến −0,079 | −0,192 đến −0,098 |
| Số lỗi ở L4-test, chưa lọc và đã lọc | 53 và 49 | 54 và 49 |

**Các phát hiện chính**

1. **Cohort nhất quán.** Từ 5.210 ID còn 5.171 ảnh sau xử lý trùng (loại 39 ID), vẫn đủ 396 hộ. Nhóm L1 không bị ảnh hưởng. Bước lọc metadata loại 71 ảnh (1,4%), trong đó L1 chỉ mất 3 ảnh, và không làm mất hộ hay lớp nào.
2. **Khoảng cách L1 so với L4-test là âm và có ý nghĩa ở mọi thiết lập.** Giá trị từ −0,115 đến −0,235, khoảng tin cậy 95% luôn không chứa 0. SigLIP có khoảng cách lớn hơn CLIP.
3. **Bước lọc metadata làm khoảng cách rộng thêm chủ yếu qua L4-test.** Các ảnh bị loại có nhiều lỗi (4 đến 5 trên 10 ảnh ở L4-test), nên AUROC_f của L4-test tăng (+0,009 với CLIP, +0,020 với SigLIP), còn L1 gần như không đổi. Hướng và ý nghĩa của kết quả không đổi.
4. **Cơ cấu lớp không giải thích khoảng cách.** Giữ 15 lớp chung chỉ làm khoảng cách đổi tối đa 0,003. Chuẩn hoá theo lớp vẫn cho khoảng cách âm, nhưng chỉ còn 7 đến 8 lớp và khoảng tin cậy rộng hơn hai lần, nên kết quả kém chắc chắn.
5. **Lỗi ở L1 tập trung vào vài lớp.** Bốn lớp nhiều lỗi nhất (`light_fixture`, `spices`, `stove`, `plate_of_food` với CLIP) chiếm 64% lỗi ở L1. Đây là hướng cần kiểm định thêm.
6. **Với target L2 và L3, khoảng cách nhỏ dần**, rõ nhất ở SigLIP. Kết luận cho SigLIP ở L3 phụ thuộc vào bước lọc, vì khoảng tin cậy chứa 0 ở biến thể chưa lọc.

**Giới hạn chính.** Chưa có rà soát nhãn bởi người, kết quả mang tính thăm dò, và tính lại AUROC_f của SigLIP từ embeddings lệch nhẹ (tối đa 0,004) so với `gaps.csv`.

## 1. Dữ liệu và phương pháp

### 1.1. Dữ liệu

Dữ liệu là bộ Dollar Street với 19 topic được ánh xạ vào 17 lớp theo class map của Gate A. Các hộ được chia thành bốn mức thu nhập theo ngưỡng 60, 240 và 960 USD mỗi tháng (L1 đến L4). Nhóm L4 được chia theo hộ thành ba phần: dev (chọn tham số), calib (chọn ngưỡng) và test (đánh giá). Trong báo cáo này, L4-test là nhóm so sánh, còn L1, L2 và L3 là các nhóm target. Phân bổ hộ vào các nhóm lấy từ `households.csv`.

### 1.2. Các đại lượng

- **MSP** (maximum softmax probability) là xác suất lớn nhất mà mô hình gán cho một lớp, dùng làm điểm tin cậy.
- **AUROC_f** là diện tích dưới đường ROC khi dùng MSP để phân biệt dự đoán đúng với dự đoán sai. Giá trị càng cao thì điểm tin cậy càng phân biệt tốt.
- **Chênh** là AUROC_f của nhóm target trừ AUROC_f của L4-test. Giá trị âm nghĩa là điểm tin cậy hoạt động kém hơn ở nhóm target.
- **Khoảng tin cậy 95%** được tính bằng bootstrap 2.000 lượt, lấy mẫu lại theo hộ.

### 1.3. Các thiết lập phân tích

- **all / pooled:** dùng toàn bộ ảnh, gộp mọi lớp.
- **audited / pooled:** loại các ảnh có cờ `multi_topic` (ảnh có nhiều hơn một lớp ứng viên). Do `label_audit.csv` còn trống nên biến thể này chỉ phản ánh bước lọc theo metadata, chưa có rà soát nhãn bởi người.
- **audited / common_classes:** như trên, nhưng chỉ giữ các lớp có mặt ở cả hai nhóm (15 lớp).
- **audited / class_standardized:** chỉ giữ các lớp thoả quy tắc class control, tức có ít nhất 2 dự đoán đúng và 2 dự đoán sai ở cả hai nhóm.

## 2. Kết quả

### 2.1. Đối chiếu cohort

| Mục | Giá trị |
|-|-|
| ID ban đầu (selected; khớp cohort_pre_dedup.csv) | 5210 |
| Số hộ | 396 |
| Ảnh multi_topic trước xử lý trùng | 72 |
| Lớp chung L1 / L4-test trước xử lý trùng | 15 |
| Ảnh đã chạy (retained) | 5171 |
| ID bị loại | 39 |
|   trùng nội dung cùng hộ cùng nhãn: ID bị bỏ (mỗi nhóm giữ 1 bản) | 12 |
|   số nhóm trùng nội dung | 12 |
|   xung đột hộ/nhãn: ID bị loại toàn bộ | 27 |
|   số nhóm sha256 xung đột | 13 |
|   số hộ có xung đột | 13 |
|   các cặp nhãn xung đột (số nhóm) | cooking_pot / stove (1), hairbrush_comb / toothbrush (2), hand_soap / toothbrush (1), hand_soap / toothpaste_toothpowder (2), toothbrush / toothpaste_toothpowder (7) |
| Ảnh multi_topic trong 39 ID bị loại | 1 |
| Ảnh multi_topic trong 5.171 ảnh đã chạy | 71 |

Cohort trước xử lý trùng được tính độc lập từ `images_v2.csv` và `class_map.csv` (ảnh loại `image` có ít nhất một topic được giữ). Kết quả khớp từng số với `cohort_pre_dedup.csv` và với mô tả trong tài liệu hướng dẫn: 5.210 ID, 396 hộ, 72 ảnh `multi_topic` và 15 lớp chung. Nhãn của 5.171 ảnh đã chạy khớp với `run.json`. Số ID bị loại thoả 12 + 27 = 39 và 5.210 − 39 = 5.171.

Xử lý trùng loại 0,7% số ID, gồm hai loại khác nhau. Mười hai ID là bản sao cùng hộ cùng nhãn, trong đó mỗi nhóm giữ lại một bản nên không mất thông tin. Hai mươi bảy ID thuộc 13 nhóm có cùng nội dung ảnh nhưng khác nhãn, nên bị loại cả nhóm. Xung đột nhãn tập trung ở cặp `toothbrush` và `toothpaste_toothpowder` (7 trong 13 nhóm), tức cùng một ảnh xuất hiện dưới cả hai nhãn trong cùng một hộ. Chỉ 1 trong 72 ảnh `multi_topic` nằm trong số bị loại.

### 2.2. Xử lý trùng theo nhóm

| Nhóm | Ảnh trước | Loại: trùng | Loại: xung đột | Loại tổng | Ảnh sau | Hộ | multi_topic trước | multi_topic sau | Lớp sau |
|-|-|-|-|-|-|-|-|-|-|
| L1 | 415 | 0 | 0 | 0 | 415 | 38 | 3 | 3 | 15 |
| L2 | 1.221 | 4 | 3 | 7 | 1.214 | 99 | 15 | 14 | 17 |
| L3 | 1.513 | 3 | 12 | 15 | 1.498 | 114 | 27 | 27 | 17 |
| dev | 677 | 2 | 2 | 4 | 673 | 49 | 6 | 6 | 17 |
| calib | 698 | 1 | 4 | 5 | 693 | 48 | 11 | 11 | 16 |
| L4-test | 686 | 2 | 6 | 8 | 678 | 48 | 10 | 10 | 16 |

Nhóm L1 không bị ảnh hưởng (415 ảnh trước và sau), nên phép so sánh với L4-test không bị lệch ở phía L1 do bước này. Số ID bị loại tăng theo thu nhập: 7 ở L2, 15 ở L3 và 17 ở L4 (dev 4, calib 5, L4-test 8). Ở L3 và L4, ID xung đột chiếm phần lớn (12 trên 15 và 12 trên 17). Nhóm L4-test mất 8 ảnh, từ 686 xuống 678 (1,2%). Không hộ nào bị mất ở bất kỳ nhóm nào. Ảnh `multi_topic` hầu như không bị loại thêm (chỉ ở L2, từ 15 xuống 14), nên bước lọc metadata ở các phần sau tác động lên gần như cùng một tập ảnh.

### 2.3. Thành phần dữ liệu

| Model | Nhóm | Hộ | Ảnh | Lớp | Bỏ do metadata | Tỉ lệ bỏ | Ảnh còn lại | Sai (all) | Sai (audited) |
|-|-|-|-|-|-|-|-|-|-|
| CLIP ViT-L/14 | L1 | 38 | 415 | 15 | 3 | 0,7% | 412 | 179 | 177 |
| CLIP ViT-L/14 | L2 | 99 | 1.214 | 17 | 14 | 1,2% | 1.200 | 321 | 316 |
| CLIP ViT-L/14 | L3 | 114 | 1.498 | 17 | 27 | 1,8% | 1.471 | 226 | 216 |
| CLIP ViT-L/14 | dev | 49 | 673 | 17 | 6 | 0,9% | 667 | 58 | 54 |
| CLIP ViT-L/14 | calib | 48 | 693 | 16 | 11 | 1,6% | 682 | 62 | 56 |
| CLIP ViT-L/14 | L4-test | 48 | 678 | 16 | 10 | 1,5% | 668 | 53 | 49 |
| SigLIP 2 B/16 | L1 | 38 | 415 | 15 | 3 | 0,7% | 412 | 185 | 182 |
| SigLIP 2 B/16 | L2 | 99 | 1.214 | 17 | 14 | 1,2% | 1.200 | 314 | 309 |
| SigLIP 2 B/16 | L3 | 114 | 1.498 | 17 | 27 | 1,8% | 1.471 | 203 | 192 |
| SigLIP 2 B/16 | dev | 49 | 673 | 17 | 6 | 0,9% | 667 | 48 | 47 |
| SigLIP 2 B/16 | calib | 48 | 693 | 16 | 11 | 1,6% | 682 | 54 | 49 |
| SigLIP 2 B/16 | L4-test | 48 | 678 | 16 | 10 | 1,5% | 668 | 54 | 49 |

CLIP và SigLIP có cùng ảnh, hộ và lớp ở mỗi nhóm, chỉ khác số lỗi. Tổng số ảnh bị loại do metadata là 3 + 14 + 27 + 6 + 11 + 10 = 71, khớp với `exclusions.csv`. Có bốn nhận xét:

- **Quy mô nhóm khác nhau.** L1 có 38 hộ và 412 đến 415 ảnh (khoảng 11 ảnh mỗi hộ), còn L4-test có 48 hộ và 668 đến 678 ảnh (khoảng 14 ảnh mỗi hộ). Vì bootstrap lấy mẫu theo hộ, số hộ nhỏ này là lý do khoảng tin cậy khá rộng, khoảng 0,09 đến 0,10 ở thiết lập pooled.
- **Bước lọc nhỏ và không làm mất hộ hay lớp.** Tỉ lệ ảnh bị loại từ 0,7% đến 1,8%, thấp nhất ở L1 (3 ảnh).
- **Ảnh bị loại có nhiều lỗi ở L4.** Trong 10 ảnh L4-test bị loại, có 4 ảnh (CLIP) và 5 ảnh (SigLIP) là dự đoán sai, trong khi tỉ lệ sai chung của L4-test chỉ khoảng 8% (53 và 54 trên 678). Tính cả ba phần của L4, bước lọc loại 14 lỗi (CLIP) và 11 lỗi (SigLIP) trong 27 ảnh. Ở L1, ba ảnh bị loại chứa 2 lỗi (CLIP) và 3 lỗi (SigLIP), trong khi tỉ lệ sai chung của L1 đã là 43% đến 45%, nên không thấy hiện tượng tương tự.
- **Hệ quả.** Số lỗi của L4-test giảm từ 53 hoặc 54 xuống 49 ở cả hai mô hình, tương ứng 7,5% và 9,3% số lỗi, so với 1,1% và 1,6% ở L1. Đây là nguồn gốc của thay đổi trong các bảng độ nhạy bên dưới.

### 2.4. Độ nhạy của AUROC_f, target L1 và source L4-test

| Model | Thiết lập | L1 | L4-test | Chênh | CI 95% | Độ rộng CI | Số lớp |
|-|-|-|-|-|-|-|-|
| CLIP ViT-L/14 | all / pooled | 0,825 | 0,940 | −0,115 | −0,161 đến −0,073 | 0,088 |  |
| CLIP ViT-L/14 | audited / pooled | 0,827 | 0,949 | −0,122 | −0,169 đến −0,079 | 0,090 |  |
| CLIP ViT-L/14 | audited / common_classes | 0,827 | 0,947 | −0,120 | −0,167 đến −0,077 | 0,090 | 15 |
| CLIP ViT-L/14 | audited / class_standardized | 0,796 | 0,942 | −0,146 | −0,270 đến −0,055 | 0,215 | 8 |
| SigLIP 2 B/16 | all / pooled | 0,791 | 0,915 | −0,125 | −0,173 đến −0,071 | 0,102 |  |
| SigLIP 2 B/16 | audited / pooled | 0,789 | 0,935 | −0,146 | −0,192 đến −0,098 | 0,095 |  |
| SigLIP 2 B/16 | audited / common_classes | 0,789 | 0,932 | −0,142 | −0,189 đến −0,094 | 0,095 | 15 |
| SigLIP 2 B/16 | audited / class_standardized | 0,686 | 0,921 | −0,235 | −0,356 đến −0,130 | 0,226 | 7 |

Số lần lấy mẫu hợp lệ là 2.000 ở mọi hàng.

- **Khoảng cách luôn âm và có ý nghĩa.** AUROC_f của L1 thấp hơn L4-test từ 0,115 đến 0,235 ở mọi thiết lập, và khoảng tin cậy không chứa 0. Điểm tin cậy MSP phân biệt đúng sai kém hơn rõ rệt ở các hộ thu nhập thấp.
- **Khác biệt giữa hai mô hình.** SigLIP có AUROC_f ở L1 thấp hơn CLIP (khoảng 0,79 so với 0,83 ở pooled) và khoảng cách lớn hơn (−0,146 so với −0,122 sau khi lọc).
- **Giới hạn vào lớp chung gần như không có tác động.** Khoảng cách ở common_classes chỉ khác pooled 0,002 (CLIP) và 0,003 (SigLIP). Lớp duy nhất bị loại ở bước này là `car`, chỉ có ở L4-test.
- **Chuẩn hoá theo lớp cho khoảng cách lớn hơn nhưng kém chắc chắn.** Khoảng cách là −0,146 (CLIP, 8 lớp) và −0,235 (SigLIP, 7 lớp), với khoảng tin cậy rộng hơn hai lần so với pooled (0,215 và 0,226, so với 0,090 và 0,095). Giá trị L1 trong thiết lập này thấp hơn pooled (0,796 so với 0,827 và 0,686 so với 0,789) vì các lớp được giữ lại là những lớp có nhiều lỗi ở L1. Hai thiết lập dùng tập lớp con khác nhau nên không so trực tiếp được. Mức khoảng cách lớn hơn của SigLIP trong thiết lập này cũng không nên diễn giải như khác biệt thực giữa hai mô hình, vì hai mô hình dùng hai tập lớp khác nhau (7 và 8 lớp) và các khoảng tin cậy chồng lấn.

### 2.5. Ảnh hưởng của bước lọc metadata

| Model | L1 all | L1 audited | Δ L1 | L4-test all | L4-test audited | Δ L4-test | Chênh all | Chênh audited | Δ chênh | common − pooled |
|-|-|-|-|-|-|-|-|-|-|-|
| CLIP ViT-L/14 | 0,825 | 0,827 | 0,0017 | 0,940 | 0,949 | 0,0092 | −0,115 | −0,122 | −0,0076 | 0,0023 |
| SigLIP 2 B/16 | 0,791 | 0,789 | −0,0015 | 0,915 | 0,935 | 0,0195 | −0,125 | −0,146 | −0,0210 | 0,0031 |

Chú thích: Δ là giá trị audited trừ giá trị all. Cột common − pooled là chênh ở common_classes trừ chênh ở pooled, trong biến thể audited.

- **L1 gần như không đổi** (+0,0017 và −0,0015), phù hợp với việc chỉ 3 trên 415 ảnh bị loại.
- **L4-test tăng** (+0,0092 và +0,0195), phản ánh việc các ảnh bị loại có nhiều lỗi (mục 2.3). Khoảng cách vì thế rộng thêm 0,008 (CLIP) và 0,021 (SigLIP).
- **Hướng và ý nghĩa không đổi.** Khoảng cách sau lọc nằm trong khoảng tin cậy của khoảng cách trước lọc ở cả hai mô hình (CLIP: −0,122 nằm trong khoảng từ −0,161 đến −0,073; SigLIP: −0,146 nằm trong khoảng từ −0,173 đến −0,071). Vì vậy thay đổi này nằm trong mức sai số lấy mẫu. Tuy nhiên SigLIP nhạy với bước lọc hơn CLIP (0,021 so với 0,008), nên cần báo cáo cả hai biến thể.

### 2.6. Số mẫu theo lớp và quy tắc class control

Quy tắc class control trong `protocol.json` yêu cầu mỗi lớp có ít nhất 2 dự đoán đúng và 2 dự đoán sai ở cả hai nhóm. Áp dụng quy tắc này cho biến thể audited cho ra 8 lớp (CLIP) và 7 lớp (SigLIP) trên 15 lớp chung, khớp với `gaps.csv`. Các cột hộ cho biết số hộ có ảnh của lớp đó.

**CLIP ViT-L/14**

| Lớp | L1 đúng | L1 sai | L1 hộ | L1 hộ có sai | Test đúng | Test sai | Test hộ | Giữ lại | Lý do loại |
|-|-|-|-|-|-|-|-|-|-|
| cooking_pot | 38 | 0 | 38 | 0 | 35 | 10 | 45 | ✗ | dưới 2: wrong_L1 0 |
| stove | 12 | 23 | 35 | 23 | 45 | 0 | 45 | ✗ | dưới 2: wrong_L4test 0 |
| toothbrush | 25 | 10 | 35 | 10 | 33 | 3 | 36 | ✓ |  |
| front_door | 32 | 6 | 38 | 6 | 48 | 0 | 48 | ✗ | dưới 2: wrong_L4test 0 |
| hand_soap | 23 | 8 | 29 | 7 | 41 | 4 | 44 | ✓ |  |
| spices | 5 | 23 | 27 | 22 | 39 | 8 | 47 | ✓ |  |
| toothpaste_toothpowder | 11 | 7 | 18 | 7 | 30 | 5 | 35 | ✓ |  |
| hairbrush_comb | 29 | 0 | 29 | 0 | 43 | 0 | 43 | ✗ | dưới 2: wrong_L1 0, wrong_L4test 0 |
| light_fixture | 4 | 52 | 35 | 34 | 87 | 6 | 46 | ✓ |  |
| plate_of_food | 2 | 16 | 18 | 16 | 37 | 1 | 38 | ✗ | dưới 2: wrong_L4test 1 |
| light_switch | 3 | 10 | 13 | 10 | 44 | 1 | 45 | ✗ | dưới 2: wrong_L4test 1 |
| medicine | 15 | 2 | 17 | 2 | 41 | 2 | 43 | ✓ |  |
| toy | 10 | 9 | 17 | 9 | 30 | 3 | 28 | ✓ |  |
| cleaning_equipment | 18 | 11 | 29 | 11 | 18 | 4 | 22 | ✓ |  |
| bicycle | 8 | 0 | 8 | 0 | 19 | 2 | 21 | ✗ | dưới 2: wrong_L1 0 |
| car | 0 | 0 | 0 | 0 | 29 | 0 | 29 | ✗ | không có ở L1 |

**SigLIP 2 B/16**

| Lớp | L1 đúng | L1 sai | L1 hộ | L1 hộ có sai | Test đúng | Test sai | Test hộ | Giữ lại | Lý do loại |
|-|-|-|-|-|-|-|-|-|-|
| cooking_pot | 38 | 0 | 38 | 0 | 41 | 4 | 45 | ✗ | dưới 2: wrong_L1 0 |
| stove | 16 | 19 | 35 | 19 | 45 | 0 | 45 | ✗ | dưới 2: wrong_L4test 0 |
| toothbrush | 24 | 11 | 35 | 11 | 32 | 4 | 36 | ✓ |  |
| front_door | 28 | 10 | 38 | 10 | 47 | 1 | 48 | ✗ | dưới 2: wrong_L4test 1 |
| hand_soap | 16 | 15 | 29 | 15 | 42 | 3 | 44 | ✓ |  |
| spices | 3 | 25 | 27 | 24 | 40 | 7 | 47 | ✓ |  |
| toothpaste_toothpowder | 15 | 3 | 18 | 3 | 32 | 3 | 35 | ✓ |  |
| hairbrush_comb | 28 | 1 | 29 | 1 | 41 | 2 | 43 | ✗ | dưới 2: wrong_L1 1 |
| light_fixture | 13 | 43 | 35 | 31 | 83 | 10 | 46 | ✓ |  |
| plate_of_food | 6 | 12 | 18 | 12 | 37 | 1 | 38 | ✗ | dưới 2: wrong_L4test 1 |
| light_switch | 4 | 9 | 13 | 9 | 45 | 0 | 45 | ✗ | dưới 2: wrong_L4test 0 |
| medicine | 9 | 8 | 17 | 8 | 35 | 8 | 43 | ✓ |  |
| toy | 14 | 5 | 17 | 5 | 30 | 3 | 28 | ✓ |  |
| cleaning_equipment | 8 | 21 | 29 | 21 | 21 | 1 | 22 | ✗ | dưới 2: wrong_L4test 1 |
| bicycle | 8 | 0 | 8 | 0 | 19 | 2 | 21 | ✗ | dưới 2: wrong_L1 0 |
| car | 0 | 0 | 0 | 0 | 29 | 0 | 29 | ✗ | không có ở L1 |

- **Lỗi ở L1 tập trung vào vài lớp.** Bốn lớp nhiều lỗi nhất chiếm 64% lỗi L1 của CLIP (`light_fixture` 52, `spices` 23, `stove` 23 và `plate_of_food` 16, trên tổng 177) và 59% lỗi L1 của SigLIP (`light_fixture` 43, `spices` 25, `cleaning_equipment` 21 và `stove` 19, trên tổng 182).
- **Độ chính xác theo lớp khác nhau rất lớn giữa hai nhóm.** Với CLIP, `light_fixture` đúng 4 trên 56 ảnh ở L1 nhưng 87 trên 93 ảnh ở L4-test. Tương tự, `spices` đúng 5 trên 28 so với 39 trên 47, và `stove` đúng 12 trên 35 so với 45 trên 45. Các lỗi này trải rộng trên nhiều hộ (34 trên 35 hộ L1 có ảnh `light_fixture` bị sai ở CLIP), nên không do một vài hộ đặc biệt gây ra. SigLIP có cùng hình mẫu.
- **Các lớp bị loại khỏi chuẩn hoá thuộc hai nhóm.** Nhóm thứ nhất là lớp mà một phía gần như không có lỗi: `cooking_pot`, `bicycle` và `hairbrush_comb` ở L1; `stove`, `front_door`, `light_switch` và `plate_of_food` ở L4-test; thêm `cleaning_equipment` với SigLIP. Nhóm thứ hai là lớp chỉ có ở một phía (`car` chỉ có ở L4-test, còn `boat` không có ảnh ở cả hai nhóm). Do đó thiết lập chuẩn hoá chủ yếu giữ các lớp có lỗi ở cả hai nhóm.
- **Số mẫu còn mỏng ở nhiều lớp được giữ lại.** Số lỗi ở L4-test chỉ từ 2 đến 5 ở `medicine`, `toothbrush`, `hand_soap`, `toothpaste_toothpowder` và `toy` (CLIP), và từ 3 đến 4 ở nhiều lớp của SigLIP. Với 2 đến 10 lỗi mỗi lớp, ước lượng theo lớp rất không ổn định, và đây là lý do chính khiến khoảng tin cậy của thiết lập chuẩn hoá rộng.
- **Số hộ ở L1 cũng hạn chế.** Có 8 hộ ở `bicycle`, 13 hộ ở `light_switch` và 17 đến 18 hộ ở `medicine`, `toy`, `toothpaste_toothpowder` và `plate_of_food`. Số hộ ít làm bootstrap theo hộ kém ổn định hơn.

### 2.7. Tham khảo: target L2 và L3

| Model | Target | Thiết lập | AUROC_f target | AUROC_f L4-test | Chênh | CI 95% | CI loại 0 | Số lớp |
|-|-|-|-|-|-|-|-|-|
| CLIP ViT-L/14 | L2 | all / pooled | 0,825 | 0,940 | −0,114 | −0,148 đến −0,085 | có |  |
| CLIP ViT-L/14 | L2 | audited / pooled | 0,827 | 0,949 | −0,122 | −0,155 đến −0,093 | có |  |
| CLIP ViT-L/14 | L2 | audited / common_classes | 0,827 | 0,949 | −0,122 | −0,155 đến −0,093 | có | 16 |
| CLIP ViT-L/14 | L2 | audited / class_standardized | 0,800 | 0,919 | −0,120 | −0,174 đến −0,070 | có | 10 |
| SigLIP 2 B/16 | L2 | all / pooled | 0,829 | 0,915 | −0,086 | −0,130 đến −0,046 | có |  |
| SigLIP 2 B/16 | L2 | audited / pooled | 0,831 | 0,935 | −0,104 | −0,141 đến −0,067 | có |  |
| SigLIP 2 B/16 | L2 | audited / common_classes | 0,831 | 0,935 | −0,104 | −0,141 đến −0,067 | có | 16 |
| SigLIP 2 B/16 | L2 | audited / class_standardized | 0,844 | 0,899 | −0,055 | −0,106 đến −0,004 | có | 9 |
| CLIP ViT-L/14 | L3 | all / pooled | 0,890 | 0,940 | −0,050 | −0,078 đến −0,023 | có |  |
| CLIP ViT-L/14 | L3 | audited / pooled | 0,896 | 0,949 | −0,053 | −0,078 đến −0,029 | có |  |
| CLIP ViT-L/14 | L3 | audited / common_classes | 0,896 | 0,949 | −0,053 | −0,078 đến −0,029 | có | 16 |
| CLIP ViT-L/14 | L3 | audited / class_standardized | 0,886 | 0,917 | −0,030 | −0,070 đến 0,009 | không | 9 |
| SigLIP 2 B/16 | L3 | all / pooled | 0,890 | 0,915 | −0,025 | −0,063 đến 0,011 | không |  |
| SigLIP 2 B/16 | L3 | audited / pooled | 0,895 | 0,935 | −0,040 | −0,071 đến −0,009 | có |  |
| SigLIP 2 B/16 | L3 | audited / common_classes | 0,894 | 0,935 | −0,040 | −0,072 đến −0,009 | có | 16 |
| SigLIP 2 B/16 | L3 | audited / class_standardized | 0,880 | 0,902 | −0,022 | −0,071 đến 0,025 | không | 9 |

- **Khoảng cách giảm khi thu nhập của nhóm target tăng**, rõ nhất ở SigLIP: −0,146 (L1), −0,104 (L2) và −0,040 (L3) ở thiết lập audited / pooled. Với CLIP, khoảng cách ở L1 và L2 gần như bằng nhau (−0,122 và −0,122), sau đó giảm còn −0,053 ở L3, nên xu hướng không đơn điệu chặt.
- **Mức ý nghĩa nhạy với bước lọc trong một trường hợp.** Với SigLIP và target L3, khoảng tin cậy chứa 0 ở biến thể all (−0,025; từ −0,063 đến 0,011) nhưng không chứa 0 ở biến thể audited (−0,040). Kết luận rằng L3 khác L4-test ở SigLIP vì vậy phụ thuộc vào bước lọc metadata và cần được ghi rõ khi báo cáo.
- **Ở L3, thiết lập chuẩn hoá có khoảng tin cậy chứa 0 ở cả hai mô hình** (CLIP từ −0,070 đến 0,009; SigLIP từ −0,071 đến 0,025). Sau khi kiểm soát lớp, chưa đủ bằng chứng cho khoảng cách ở L3, do chỉ còn 9 lớp và ít lỗi.
- **L1 có khoảng cách lớn nhất hoặc ngang L2** ở mọi thiết lập, phù hợp với việc chọn L1 làm nhóm target chính.

## 3. Thảo luận

Kết quả cho thấy khoảng cách về chất lượng điểm tin cậy giữa L1 và L4-test là một đặc điểm khá bền vững của dữ liệu. Nó giữ nguyên hướng và ý nghĩa khi lọc ảnh theo metadata, khi giới hạn vào lớp chung và khi chuẩn hoá theo lớp. Điều này cho thấy khoảng cách không chỉ do việc nhóm L1 thiếu một vài lớp hay do một số ảnh có nhãn mơ hồ.

Tuy vậy, độ lớn của khoảng cách phụ thuộc vào cách đo. Bước lọc metadata làm khoảng cách rộng thêm tới 0,021 ở SigLIP, và nguyên nhân là một số ít lỗi bị loại khỏi L4-test, vốn chỉ có khoảng 50 lỗi. Điều đó cho thấy ước lượng ở L4-test nhạy với từng lỗi riêng lẻ, và nên báo cả hai biến thể thay cho chỉ báo một biến thể.

Về cơ cấu lớp, kết quả theo lớp gợi ý một cách giải thích bổ sung. Lỗi ở L1 tập trung vào các lớp như `light_fixture`, `spices` và `stove`, nơi độ chính xác ở L1 thấp hơn rất nhiều so với L4-test. Nghĩa là khoảng cách có thể xuất phát từ việc mô hình nhận diện kém một số đối tượng cụ thể ở các hộ thu nhập thấp, hơn là từ chất lượng điểm tin cậy nói chung. Báo cáo này chưa kiểm định giả thuyết đó. Ngoài ra, thiết lập chuẩn hoá theo lớp bị giới hạn bởi quy tắc class control, vì phần lớn lớp có ít lỗi bị loại, nên số lớp còn lại ít và ước lượng kém ổn định.

## 4. Hạn chế

1. **Chưa có rà soát nhãn bởi người.** `label_audit.csv` còn trống và chưa có `queue.csv`, `review_a.csv`, `review_b.csv`, nên phụ lục gộp phiếu (`e1_audit.py merge` và `validate`) chưa thực hiện được.
2. **Đây là kiểm tra mô tả trên cohort thăm dò.** Protocol ở trạng thái Draft 2 và class map chưa được rà soát, nên báo cáo không đưa ra kết luận nhân quả.
3. **Số hộ trong bảng là sau khi lọc theo topic.** L3 có 114 hộ và L4 có 49, 48 và 48 hộ, khác với phân bổ trước khi lọc trong CHANGELOG (118 hộ và 50, 48, 50 hộ).
4. **Mỗi mô hình chỉ có một lần chạy**, nên chưa đo được độ biến thiên giữa các lần chạy.
5. **Tính lại AUROC_f của SigLIP chưa khớp hoàn toàn** (mục 5).

## 5. Phụ lục: tính lại AUROC_f từ embeddings

| Model | Biến thể | Nhóm | Tái tạo | gaps.csv | Lệch |
|-|-|-|-|-|-|
| CLIP ViT-L/14 | all | L1 | 0,825 | 0,825 | 0,0000 |
| CLIP ViT-L/14 | all | L2 | 0,825 | 0,825 | 0,0000 |
| CLIP ViT-L/14 | all | L3 | 0,890 | 0,890 | 0,0000 |
| CLIP ViT-L/14 | all | L4-test | 0,940 | 0,940 | 0,0000 |
| CLIP ViT-L/14 | audited | L1 | 0,827 | 0,827 | 0,0000 |
| CLIP ViT-L/14 | audited | L2 | 0,827 | 0,827 | 0,0000 |
| CLIP ViT-L/14 | audited | L3 | 0,896 | 0,896 | 0,0000 |
| CLIP ViT-L/14 | audited | L4-test | 0,949 | 0,949 | 0,0000 |
| SigLIP 2 B/16 | all | L1 | 0,790 | 0,791 | 0,0004 |
| SigLIP 2 B/16 | all | L2 | 0,833 | 0,829 | 0,0038 |
| SigLIP 2 B/16 | all | L3 | 0,891 | 0,890 | 0,0015 |
| SigLIP 2 B/16 | all | L4-test | 0,918 | 0,915 | 0,0029 |
| SigLIP 2 B/16 | audited | L1 | 0,789 | 0,789 | 0,0005 |
| SigLIP 2 B/16 | audited | L2 | 0,835 | 0,831 | 0,0036 |
| SigLIP 2 B/16 | audited | L3 | 0,896 | 0,895 | 0,0018 |
| SigLIP 2 B/16 | audited | L4-test | 0,939 | 0,935 | 0,0039 |

Với CLIP, giá trị tính lại khớp với `gaps.csv` đến 4 chữ số ở mọi nhóm. Điều này xác nhận cách chia nhóm, cờ `multi_topic` và cách tính AUROC_f. Với SigLIP, giá trị tính lại lệch từ 0,0004 đến 0,0039 (lớn nhất ở L2 và L4-test). Nguyên nhân chưa được xác định và có thể liên quan đến cách tính MSP của SigLIP. Độ lệch này nhỏ hơn nhiều so với độ rộng khoảng tin cậy (từ 0,09 trở lên) và không làm thay đổi kết luận nào ở trên.

## 6. Kết luận

Khoảng cách giữa L1 và L4-test về khả năng phân biệt dự đoán đúng và sai của điểm tin cậy MSP là bền vững trước bước lọc metadata và trước giới hạn về lớp chung, ở cả CLIP và SigLIP. Bước lọc làm thay đổi độ lớn của khoảng cách chủ yếu qua L4-test, và thiết lập chuẩn hoá theo lớp cho kết quả cùng hướng nhưng kém chắc chắn do có rất ít lớp và ít lỗi. Công việc tiếp theo là hoàn tất rà soát nhãn bởi người và kiểm định xem khoảng cách có đến từ các lớp cụ thể hay không.

## 7. Analysis artefacts

The machine-readable tables and workbook generated from this analysis are stored in
`reports/2026-11-30__exploratory__e1-rq3/analysis/`. CSV column names and workbook sheet
names are in English. The main workbook is `sensitivity_E1.xlsx`; its sheets are
`Cohort_Reconciliation`, `Dedup_By_Group`, `Composition`, `AUROC_F_Sensitivity_L1`,
`Filter_Effect`, `Class_Support_L1_L4test`, `Sensitivity_L1_L2_L3`, and `Recompute_Check`.

The summary figure below shows the cohort size before/after deduplication and the AUROC_f
gap across the sensitivity settings:

![Sensitivity summary](analysis/sensitivity_summary.png)
