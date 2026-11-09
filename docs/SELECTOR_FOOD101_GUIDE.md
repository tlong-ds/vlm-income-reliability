# Input và quy trình selector trên Food-101

Ghi chú đối chiếu nguồn ngày 09/11/2026.
Các quy mô dev và ví dụ số bên dưới là đề xuất minh họa cho repo, không phải kết quả chạy model hoặc protocol đã tái lập.
Chi tiết PID và khác biệt paper/code nằm trong [PID_PAPER_NOTES.md](PID_PAPER_NOTES.md).

## Dữ liệu gốc và prompt

Food-101 gồm 101 lớp, 101.000 ảnh, 750 ảnh train và 250 ảnh test mỗi lớp.
Test đã được rà thủ công; train có nhiễu nhãn; cạnh dài nhất của ảnh là 512 pixel theo [trang tác giả](https://data.vision.ee.ethz.ch/cvl/datasets_extra/food-101/).
[Loader torchvision](https://github.com/pytorch/vision/blob/main/torchvision/datasets/food101.py) đọc `meta/train.json` hoặc `meta/test.json`, nối đường dẫn ảnh trong `images/` và trả về `(image, label)`.
Dataset gốc không cung cấp pool prompt cho VLM.
[CLIP cung cấp riêng](https://github.com/openai/CLIP/blob/main/data/prompts.md#food101) danh sách tên lớp và một template dành cho Food-101.
Repo hiện dùng ba template mỗi ngôn ngữ trong `src/vlm_probe/prompts.py`, không phải pool của paper PID.
Tên tiếng Việt trong `classes.json` phải được chuẩn bị và rà riêng nếu dùng runner hiện tại.

## Hình dạng input

Gọi N là số ảnh của một split, C là số lớp ứng viên và P là số template trong một điều kiện ngôn ngữ.
Với C=101 và P=3, có 303 chuỗi text, dùng chung cho mọi ảnh.
Mỗi template phải được điền đủ 101 tên lớp; không chỉ điền nhãn đúng của ảnh.
Encoder ảnh chạy N ảnh và encoder text chạy P*C chuỗi; tính toàn bộ cặp bằng nhân ma trận embedding.
Logits cần giữ theo dạng `L[N,P,C]`, ví dụ `L[1010,3,101]` cho pilot 10 ảnh mỗi lớp.
Đây là quy mô pilot minh họa, chưa đủ để suy ra độ tin cậy của một mức lỗi nhỏ.

```python
# I[N,D], T[P,C,D] đã chuẩn hóa L2.
L = scale * np.einsum('nd,pcd->npc', I, T) + bias
```

Trong repo, lấy I từ `image_embeddings.npy`, T từ `text_embeddings.npy`, scale/bias từ `model_meta.json`.
Lọc T theo `text_index.json` nếu chỉ đánh giá một ngôn ngữ.
Đối chiếu thứ tự ảnh và lớp bằng `provenance.json`, `text_index.json` và manifest.
`scores.npz` chứa cosine, không phải logits; cần scale trước khi tính softmax.

## Selector cần gì

Phải cố định bộ phân loại trước, tức quy tắc tạo prediction cuối cùng.
Runner hiện chuẩn hóa lại trung bình embedding text; trung bình logits và trung bình xác suất là các quy tắc khác.
Nếu so selector, dùng cùng prediction cuối để tránh trộn thay đổi bộ phân loại với thay đổi cách từ chối.

| Phương pháp | Input để tính điểm | Cần nhiều template? |
|---|---|---|
| Max cosine | Score cuối `S[N,C]` | Không |
| Max softmax | Logits cuối `Z[N,C]`, softmax trên trục lớp | Không |
| Margin cosine | Hai cosine lớn nhất từ `S[N,C]` | Không |
| Vote agreement đơn giản | Prediction từng template, dẫn xuất từ `L[N,P,C]` | Có, ít nhất hai |
| PID | Phân phối từng template và thống kê/trọng số prompt theo đúng paper | Có; lấy đúng pool nếu tái lập |

Ví dụ agreement tự thiết kế là tỷ lệ template bỏ phiếu cho prediction cuối.
Với ba template, tỷ lệ này chỉ có các mức 0, 1/3, 2/3, 1 nên phải xử lý ties theo nhóm khi chọn threshold.
Agreement này không phải PID.
Một ma trận logits đã ensemble không đủ để phục hồi disagreement giữa template.

Để tính điểm và quyết định giữ/từ chối ở baseline, không cần nhãn thật hay đọc lại ảnh sau khi đã lưu đủ score.
Để chọn ngưỡng theo lỗi mục tiêu và đánh giá, cần thêm `y[N]`, prediction cuối, ID ảnh và thông tin split.
Để fit PID, còn cần nhãn dev và các tham số/phép tính riêng được đối chiếu trong ghi chú paper.

## Quy trình đề xuất cho repo

1. Cố định checkpoint, preprocessing, class order, template và quy tắc ensemble.
2. Chọn source-dev từ train Food-101, ví dụ 100 ảnh/lớp với seed cố định, rồi rà nhãn và loại gần trùng trước khi chạy test.
3. Giữ official test Food-101 làm source-test độc lập; không nhầm tên `validation` của một số wrapper với quyền dùng nó để tune rồi báo test trên chính nó.
4. Chạy inference và lưu score/metadata cho từng split.
5. Tính score selector; nếu có tham số cần fit thì fit trên dev.
6. Với mức lỗi mục tiêu định trước, tìm threshold có coverage lớn nhất trong các threshold đạt risk mục tiêu trên dev.
7. Xét toàn bộ nhóm score bằng nhau cùng lúc; không lấy một phần nhóm dựa trên nhãn.
8. Lưu threshold cùng model, score definition, template, class order, split/seed, số mẫu giữ và lỗi trên dev.
9. Áp dụng nguyên cấu hình lên source-test và target-test, không dùng nhãn test để sửa selector hoặc threshold.
10. Dùng nhãn test để báo accuracy, risk/coverage tại ngưỡng đã chốt, risk-coverage/AURC và khoảng tin cậy phù hợp.

Nếu không giữ mẫu nào, risk không xác định.
Risk thực nghiệm trên dev không phải bảo đảm thống kê cho test hoặc miền Việt.
Nếu lựa chọn giữa nhiều selector và tune nhiều tham số, cần tách phần dev để fit/tune hoặc dùng validation nội bộ phù hợp.

## Ví dụ số giả lập

Giả sử score selector là cosine margin của prediction ensemble cuối.

| Ảnh | Gold | Prediction | Margin | Giữ tại t=0,04 |
|---|---|---|---:|---|
| A | pizza | pizza | 0,12 | Có |
| B | ramen | pho | 0,01 | Không |
| C | apple pie | apple pie | 0,07 | Có |
| D | sushi | sashimi | 0,05 | Có |
| E | pho | pho | 0,02 | Không |

Ở t=0,04, giữ 3/5 ảnh nên coverage=60%, có 1 lỗi/3 ảnh giữ nên risk=33,3%.
Ở t=0,06, giữ A và C nên coverage=40%, risk thực nghiệm=0%.
Trên dev giả lập này, nếu mục tiêu risk<=5%, ngưỡng 0,06 là một ngưỡng đạt coverage lớn nhất; có thể chọn quy ước lưu 0,07 là score quan sát nhỏ nhất được giữ.
Hai mẫu được giữ không đủ để kết luận hệ thống đạt lỗi thật dưới 5%.
Đây là phép tính minh họa bằng tên lớp Food-101, không phải output thực từ ảnh Food-101.

## Khi chuyển sang 30 lớp Việt

Thay class list bằng 30 lớp đích và sinh P*30 text; lớp thật phải có trong tập ứng viên.
Giữ score definition, checkpoint, template protocol và threshold nguồn.
Số lớp đổi từ 101 sang 30 có thể làm thay đổi softmax confidence và margin; phải báo ảnh hưởng này và cân nhắc đối chứng khớp số lớp.
Không gọi sự thay đổi kết quả là tác động nhân quả của văn hóa vì cả nguồn ảnh và tập lớp đều thay đổi.
