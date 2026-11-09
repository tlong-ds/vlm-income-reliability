# Kế hoạch tái lập có phạm vi

## Ba giai đoạn

1. **Baseline kỹ thuật:** kiểm tra encoder, score, manifest và metric; smoke CIFAR chỉ phục vụ bước này.
2. **Tái lập:** chọn một bảng/figure/thí nghiệm đã công bố, giữ đúng dataset/split, checkpoint, prompt, công thức và cách đo trong phạm vi đã chọn.
3. **Mở rộng:** dùng phương pháp đã kiểm chứng để khảo sát chuyển ngưỡng sang miền Việt. Food-101 → 30VNFoods thuộc giai đoạn này.

## Ứng viên paper

[You Are What You Prompt: Prompt Quality, Domain Shift, and Uncertainty in Agrifood Vision-Language Models](https://arxiv.org/abs/2608.18116), DOI preprint [10.48550/arXiv.2608.18116](https://doi.org/10.48550/arXiv.2608.18116).

Abstract mô tả CLIP/SigLIP, ZPE và PID dùng bất đồng prompt để phát hiện lỗi khi chuyển miền. Đây là ứng viên tái lập, chưa phải lựa chọn đã được kiểm chứng qua toàn văn/code.

## Việc cần chốt trước khi chạy tái lập

| Hạng mục | Trạng thái |
|---|---|
| Toàn văn, phiên bản paper, code chính thức và commit | Cần kiểm tra |
| Bảng/figure và kết quả số cụ thể muốn tái lập | Chưa chọn |
| Dataset, bản phát hành, split và preprocessing | Chưa xác nhận |
| Checkpoint và revision | Nhóm chọn SigLIP 2, lệch với P1 (SigLIP v1), nên phần SigLIP là thí nghiệm điều chỉnh; CLIP giữ B/32, B/16, L/14. Chưa đối chiếu biến thể với toàn văn. Xem [MODEL.md](MODEL.md) |
| Pool prompt, weighting ZPE và công thức PID | Cần đọc và đối chiếu code |
| Baseline confidence, calibration và metric | Chưa chốt theo paper |
| Seed, precision, cỡ mẫu, tiêu chí so sánh và sai khác cho phép | Chốt trước test |

Thay SigLIP bằng SigLIP2 hoặc đổi dataset/prompt là thí nghiệm điều chỉnh, không gọi là tái lập đúng cấu hình. Nếu không có code hoặc dữ liệu gốc, ghi rõ phần tự triển khai và giới hạn đối chiếu.

Mỗi run cần config, provenance, score thô, dự đoán, metric và trạng thái hoàn thành. Bảng đối chiếu cuối ghi: kết quả tác giả, kết quả nhóm, khác biệt cấu hình và phần chưa giải thích được. Không điền số tác giả khi chưa đọc nguồn.

## Mốc khung đầu tiên

Trước 11/11/2026: chạy được tầng suy luận, xác định bài/thí nghiệm tái lập khả thi và chuẩn bị kế hoạch selector. Các kết quả mới hoặc tuyên bố gap không phải điều kiện để gọi smoke test thành công. Khả năng chạy GPU và thí nghiệm selective prediction cần nghiệm thu riêng.
