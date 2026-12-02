# Kiểm tra khả thi hướng concept frequency

> Does pretraining concept frequency predict confidence-based failure detection beyond its association with zero-shot classification accuracy?

Đây là hướng bài báo sau môn CV. Long tự phụ trách [workflow Long2](long2.md) và ưu tiên bàn giao
run E1 đầu tiên cho nhóm trước khi chạy pilot. Dùng phương pháp và checkpoint của
Udandarao et al. (NeurIPS 2024) làm điểm xuất phát cho mối liên hệ với accuracy. Kiểm tra giá trị
dự báo tăng thêm của frequency là câu hỏi tiếp theo của nhóm. [Bài báo](https://arxiv.org/abs/2404.04125).

## Kiểm kê trước inference

Đối chiếu dữ liệu tại commit `11ef009f9d0d9c0d190b4ede58e07d378ef79d32` của repo tác giả. Cấu hình
`backboneViT-B-32_pretrainedlaion400m` tương ứng OpenCLIP ViT-B/32, `laion400m_e32`. Bảng dùng
caption đã lemmatize và image tagger RAM++ để ước lượng concept count trên LAION-400M. Số 0
nghĩa là phương pháp đếm chưa phát hiện concept. Hai checkpoint E1 là OpenAI CLIP và Google SigLIP 2.
LAION-400M counts chỉ là proxy nếu phân tích hai checkpoint đó.
[Mã chọn checkpoint](https://github.com/bethgelab/frequency_determines_performance/blob/11ef009f9d0d9c0d190b4ede58e07d378ef79d32/src/zero_shot_eval.py).

| Dataset | Đã xác minh | Phần còn thiếu |
|---|---|---|
| ImageNet-1k validation | Bảng count LAION-400M integrated, lemmatized, `i0.7` ghép theo tên được 1.000/1.000 lớp với accuracy công bố. Metadata có 184 count bằng 0. | Xác nhận quyền truy cập validation images, ghép WNID với tên công bố và chạy inference lưu score từng ảnh. |
| Let It Wag! | Dataset card công bố 290 lớp, 130.500 ảnh, khoảng 4,91 GB tải. Script cân bằng 450 ảnh/lớp. Từ các bảng count cùng estimator và corpus của tác giả, chuẩn hoá chữ hoa/thường, dấu cách và underscore ghép sơ bộ 288/290 tên accuracy có count integrated nhất quán. | Xác thực ghép concept ID ↔ label ID của bản HF, trong đó có các hậu tố như `_bird` hoặc `_aircraft`. Với estimator integrated, `stratified_texture` chưa ghép được và `Shih_Tzu` có hai count (121 và 2.708). |

Nguồn cho kiểm kê gồm [count ImageNet](https://github.com/bethgelab/frequency_determines_performance/blob/11ef009f9d0d9c0d190b4ede58e07d378ef79d32/search_counts/imagenet_laion400m_integrated_tlemmatized_i0.7_search_counts.json),
[các bảng count gốc](https://github.com/bethgelab/frequency_determines_performance/tree/11ef009f9d0d9c0d190b4ede58e07d378ef79d32/search_counts),
[accuracy ImageNet](https://github.com/bethgelab/frequency_determines_performance/blob/11ef009f9d0d9c0d190b4ede58e07d378ef79d32/zero_shot_evaluations/imagenet_ensemble_results.json),
[ảnh validation ImageNet](https://www.image-net.org/challenges/LSVRC/2012/2012-downloads.php),
[dataset card Let It Wag!](https://huggingface.co/datasets/bethgelab/let-it-wag),
[accuracy Let It Wag!](https://github.com/bethgelab/frequency_determines_performance/blob/11ef009f9d0d9c0d190b4ede58e07d378ef79d32/let_it_wag_datasets/evaluations/let_it_wag_ensemble_results.json)
và [script cân bằng](https://github.com/bethgelab/frequency_determines_performance/blob/11ef009f9d0d9c0d190b4ede58e07d378ef79d32/let_it_wag_datasets/class_balance_let_it_wag_datasets.py).

### Support đúng/sai từ kết quả công bố

ImageNet-1k validation có 50 ảnh/lớp. Quy đổi accuracy theo lớp của checkpoint trên ra số ảnh
đúng/sai. Chia lớp thành bốn nhóm gần tứ phân vị theo count, giữ các lớp có count bằng nhau
trong cùng nhóm. Đây là kiểm tra support dự kiến cho toàn bộ validation split.

| Count ước lượng | Lớp | Đúng | Sai | Lớp có cả đúng và sai |
|---|---:|---:|---:|---:|
| 0–5 | 254 | 7.088 | 5.612 | 249 |
| 6–358 | 246 | 7.099 | 5.201 | 245 |
| 362–4.256 | 250 | 7.791 | 4.709 | 247 |
| 4.308–500.147 | 250 | 8.141 | 4.359 | 249 |

Với Let It Wag!, accuracy công bố trên 290 lớp phù hợp với mẫu số 450 ảnh/lớp. Quy đổi cho
42.919 dự đoán đúng và 87.581 sai trên toàn benchmark. Trong 288 lớp ghép sơ bộ bằng estimator
integrated, **224 có count = 0**, nên chia bốn nhóm tần suất sẽ mất khả năng phân giải ở phần
thấp. Estimator chỉ dùng image tags (`rampp0.7`) cho 284 lớp ghép nhất quán và 75 count
bằng 0. Hai phép ghép sơ bộ cho support bên dưới. Chênh lệch này khiến lựa chọn estimator
và xác thực mapping là trọng tâm của pilot trên Let It Wag!.

| Estimator, count | Lớp | Đúng | Sai |
|---|---:|---:|---:|
| Integrated, 0 | 224 | 29.683 | 71.117 |
| Integrated, >0 | 64 | 12.766 | 16.034 |
| Image-only, 0 | 75 | 9.869 | 23.881 |
| Image-only, >0 | 209 | 31.833 | 62.217 |

Accuracy công bố ở cả hai dataset cho biết điểm tổng và điểm theo lớp. Muốn tính AUROC_f và CI
cần score đi cùng cờ đúng/sai cho từng ảnh. Bước kiểm kê hiện chưa chạy inference hay ước lượng
AUROC_f.

## Thiết kế pilot

1. **Một dataset, một checkpoint trước.** Ưu tiên ImageNet validation nếu đã có quyền truy
   cập, vì join tên với bảng count đã đầy đủ. Dùng toàn bộ 1.000 candidate classes trong mọi
   nhóm frequency, kể cả khi chỉ lấy mẫu ảnh trong một số lớp. Nếu dùng Let It Wag! trước,
   hoàn tất đối chiếu label ID và nhãn concept, giữ đủ 290 candidate classes và báo số lớp
   có count hợp lệ để phân tích.
2. **Cố định phép đo.** Pin checkpoint, preprocessing, prompts và estimator count. Lưu
   `dataset, image_id, true_class, predicted_class, correct, confidence`. Chọn trước một
   score như margin và dùng `log1p(count)` làm biến liên tục. Các nhóm count dùng để báo
   support, AUROC_f pooled và CI sơ bộ. Báo thêm số lớp đủ đúng/sai để tính AUROC_f trong lớp.
   Soát count bằng 0 và độ nhạy với estimator count khác cùng corpus.
3. **Kiểm tra thông tin tăng thêm ngoài accuracy.** So sánh hai mô hình dự báo AUROC_f
   **trong từng lớp** trên các lớp được giữ ngoài lúc fit. Baseline dùng class accuracy ước
   lượng trên một tập ảnh tách biệt, và covariate về độ khó nếu có. Mô hình thứ hai thêm
   `log1p(count)`. Đánh giá bằng sai số dự báo ngoài mẫu và CI bootstrap theo concept, với
   cùng fold cho hai mô hình. Báo số lớp bị loại vì thiếu outcome và phân bố frequency của
   chúng. Pooled AUROC_f theo nhóm là mô tả vì score có thể khác thang đo giữa các lớp.
4. **Đọc kết quả theo dataset.** So sánh trong từng benchmark với cùng candidate labels.
   Let It Wag! là kiểm tra trên tập long-tail đã tuyển chọn, với độ khó, nguồn ảnh và
   candidate label space riêng. Nếu đổi checkpoint, kiểm tra lại corpus và revision của
   bảng count trước khi gộp hoặc so sánh kết quả. Accuracy là biến dự báo, nên phân tích
   phát biểu về mối liên hệ có điều kiện. Độ khó còn sót và sai số đo frequency có thể
   ảnh hưởng kết quả.

**Quyết định sau E1.** Tiến tới nghiên cứu nếu (a) có dữ liệu score từng ảnh với mapping và
corpus truy vết được, (b) đủ lớp và cả hai outcome trên các nhóm tần suất, và CI đủ hẹp cho
cỡ hiệu ứng nhóm muốn phân biệt, (c) có thể chạy đối chiếu ngoài mẫu giữa hai mô hình dự báo
trên cùng các lớp. Chốt trước độ rộng CI mục tiêu và số ảnh/lớp của pilot sau khi chọn
dataset. Kết quả pilot phục vụ quyết định về thiết kế và nguồn lực. Nếu support sau chia
ảnh theo lớp quá thấp để dự báo AUROC_f ngoài mẫu, ưu tiên dataset có nhiều ảnh/lớp hoặc
thu hẹp câu hỏi trước khi cam kết bài báo. Dollar Street có thể dùng bổ trợ để mô tả hình
thái vật thể theo điều kiện sống, với bằng chứng riêng cho từng class và nhóm hộ.

## Kết quả pilot (02/12/2026)

| Yêu cầu của thầy | ImageNet-1k val | Let It Wag! |
|---|---|---|
| Dữ liệu và count đã công bố | Accuracy 60,24% so với 60,238% công bố; count ghép 1.000/1.000 lớp | Accuracy 32,904% so với 32,888%; count ghép 284/290 lớp (`rampp0.7`) |
| Support đúng/sai theo nhóm tần suất | 7.090–8.140 đúng, 4.360–5.610 sai mỗi nhóm. Dùng được 978 lớp, tương quan AUROC_f giữa hai nửa ảnh 0,61 | 8.267–12.028 đúng, 19.922–23.874 sai mỗi nhóm. Dùng được 272 lớp, tương quan 0,89 |
| Giá trị dự báo tăng thêm của count | ΔMSE −0,000007 [−0,000075; 0,000056] | ΔMSE −0,000132 [−0,000319; 0,000061] |
| Độ khó lớp và khác biệt dataset | Accuracy trên nửa ảnh riêng đại diện một phần cho độ khó. Đã kiểm tra thêm acc² và estimator khác | Ở mức accuracy tương đương, AUROC_f thấp hơn khoảng 0,03. Thêm count làm tăng sai số dự báo từ ImageNet sang Let It Wag! |

Phân tích độ nhạy trên hai checkpoint E1 (OpenAI CLIP L/14, SigLIP 2 B/16) dùng count LAION-400M làm proxy
vì WIT và WebLI không công khai. Phân tích này cũng chưa cho thấy giá trị dự báo tăng thêm
([báo cáo proxy](../../reports/2026-12-02__exploratory__concept-frequency-proxy/report.md)).

**Quyết định.** Dữ liệu đủ để chạy pilot. CI 95% của hai phân tích chính đều chứa 0. Cận trên tương ứng khoảng
0,4% sai số bình phương trung bình của mô hình nền trong hai thiết lập chính. Chưa ưu tiên phát triển câu hỏi
này thành nghiên cứu chính theo thiết kế hiện tại. Báo cáo gốc gồm
[ImageNet](../../reports/2026-12-01__exploratory__concept-frequency-pilot/report.md) ·
[Let It Wag!](../../reports/2026-12-02__exploratory__concept-frequency-liw/report.md).

