# Đối chiếu PID với nguồn gốc

Kiểm tra ngày 09/11/2026, chỉ đọc nguồn và mã, chưa chạy tái lập.

## Bài báo

[Toàn văn, §3-5](https://arxiv.org/html/2608.18116) mô tả:

- Pool-Food: 51 template; Pool-247: 247; Pool-426: 426; Pool-Agri: 52.
- ZPE tính điểm template từ logits toàn tập không dùng nhãn, nên có tính transductive.
- `tau` chọn bằng accuracy validation.
- `q[p,i,:] = softmax(logits[p,i,:])`.
- `mu[i,:] = sum_p w_pred[p] * q[p,i,:]`.
- `D[i] = sum_p w_agree[p] * KL(q[p,i,:] || mu[i,:])`.
- `kappa[i] = c / D[i]`; cao hơn nghĩa là giữ ưu tiên.
- `w_pred = softmax(s_norm/tau)`; `w_agree = softmax(s_norm/tau_a)`.
- `tau_a` chọn bằng AUROC dự đoán đúng/sai trên validation; validation chiếm 20%.
- Bài nói fit `c` bằng Dirichlet-Categorical NLL.
- Đánh giá chính PID so với max-confidence bằng correctness AUROC.

§4.1 ghi Food-101 có 1.000 ảnh test/lớp; cần đối chiếu split chính thức trước tái lập.

## Mã nguồn và các điểm cần quyết định

[Mã ZPE chính chủ](https://github.com/ugritai/pid_agrifood/blob/main/models/zpe_full.py), hàm `run_batch`, tính logits `[P,N,C]`, các điểm `scores_norm[P]` và lưu `single_probs[P,N,C]`.
`ensemble_probs` gộp logits rồi softmax.
Vòng lặp `TAU_GRID` tính accuracy bằng toàn bộ `true_labels` và lưu temperature tốt nhất.
[Mã PID](https://github.com/ugritai/pid_agrifood/blob/main/analysis/pid.py), hàm `evaluate`, lấy temperature có accuracy cao nhất từ JSONL, sau đó mới chia validation/test 20/80.
Theo luồng mã này, nhãn phần test tham gia chọn `tau_pred`; đây là khác biệt với mô tả held-out validation trong bài.
Không sao chép luồng chọn temperature này cho thí nghiệm test độc lập.

`compute_bma` trong mã PID gộp xác suất, khác phép gộp logits của ZPE.
Hai phép gộp có thể cho argmax khác nhau; phải chốt dự đoán nền khi so selector.
`compute_D` chặn xác suất và disagreement ở `1e-10` để tránh log/chia cho 0.
`fit_tau_a` dùng nhãn validation để tối đa correctness AUROC của `1/D`.
`selective_prediction_curve` giữ top mẫu theo confidence và xuất accuracy theo coverage; chưa phải chọn một ngưỡng nguồn để chuyển miền.

## Điểm chưa được giải quyết

Trong [hàm `fit_c`](https://github.com/ugritai/pid_agrifood/blob/main/analysis/pid.py), docstring thừa nhận Dirichlet-Categorical NLL của một nhãn bằng `-log(mu_y)` và không phụ thuộc `c`.
Hàm mục tiêu thực tế dùng hiệu `gammaln`, cũng rút gọn về biểu thức đó khi không clipping.
Đây là suy luận đại số từ mã, chưa được xác nhận với tác giả.
Do đó không nên coi `c` trả về là tham số đã được xác định vững bằng mục tiêu này.
Với xếp hạng, nhân `1/D` với một `c > 0` cố định không đổi AUROC hoặc thứ tự giữ mẫu.
Chuyển ngưỡng giữa miền cần giữ nhất quán cả thang điểm và tham số.

Không truy cập được `prompts/domain_pools.py` và `data/loaders.py` qua công cụ web trong phiên này.
Chưa xác minh toàn bộ chuỗi template, loader `food101_full`, commit ứng với bài, hay tập ảnh cụ thể dùng để tạo số liệu công bố.
