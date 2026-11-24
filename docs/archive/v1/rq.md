# Câu hỏi nghiên cứu: Độ tin cậy của VLM khi nhận diện khái niệm văn hoá Việt

> Bản đề xuất để nhóm thảo luận, ngày 07/11/2026. Các thí nghiệm dưới đây là kế hoạch, chưa phải kết quả. Paper nền được chọn từ 64 bài trong ma trận hiện có; mức đối chiếu hiện tại là nội dung ma trận và abstract trên trang nguồn, chưa phải đọc toàn văn.

## Trạng thái và ưu tiên hiện tại

Ưu tiên trước mắt là kiểm tra baseline và chọn một thí nghiệm cũ để tái lập có phạm vi. Food-101 → 30VNFoods là phương án mở rộng được đề xuất, chưa phải protocol tái lập đã xác nhận. RQ1–RQ2 là trọng tâm; RQ3 chỉ là đối chứng phụ. Nếu dùng chủ yếu món ăn, kết luận giới hạn ở ẩm thực Việt.

Mã hiện có hỗ trợ suy luận, bốn selector và metric RQ1-RQ2 cùng bootstrap và biểu đồ.
Chưa đánh giá trên dữ liệu nghiên cứu thật. Xem [kế hoạch tái lập](docs/REPRODUCTION.md) và [nguồn dữ liệu](docs/DATASETS.md).

## 1. Định hướng và phạm vi

**Tên tạm thời:** Selective Zero-Shot Classification of Vietnamese Cultural Concepts under Domain and Prompt-Language Shift.

Nhóm nghiên cứu khả năng phát hiện dự đoán sai và từ chối dự đoán của VLM khi phân loại ảnh về khái niệm văn hoá Việt. Mô hình vẫn thực hiện zero-shot classification; một bộ chọn dự đoán (selector) quyết định giữ lại hoặc từ chối kết quả dựa trên điểm tin cậy.

Hướng này bám yêu cầu môn học về probing VLM: đánh giá có hệ thống mô hình sai ở đâu. Thành phần tiếng Việt gồm nội dung ảnh văn hoá Việt và đối chứng prompt Anh–Việt. Prompt sensitivity là một yếu tố thí nghiệm; đầu ra chính là độ tin cậy của những dự đoán được giữ lại.

Điều kiện thực hiện: nhóm 4 người, Colab/Kaggle, mục tiêu có khung chạy thử vào 11/11/2026. Bản tối thiểu dùng encoder đóng băng và không yêu cầu fine-tuning.

## 2. Câu hỏi nghiên cứu

### RQ chính

> Các tín hiệu độ tin cậy có còn phát hiện được dự đoán sai và hỗ trợ từ chối dự đoán hiệu quả khi VLM chuyển từ khái niệm phổ biến sang khái niệm văn hoá Việt không?

### RQ1 — Độ tin cậy khi chuyển miền

**Ở cùng tỷ lệ giữ lại dự đoán, tỷ lệ lỗi thay đổi thế nào giữa nhóm khái niệm phổ biến và nhóm khái niệm văn hoá Việt?**

- So sánh confidence từ điểm ảnh–văn bản, chênh lệch điểm giữa hai lớp đứng đầu (margin), và mức bất đồng giữa các prompt.
- Báo cáo accuracy khi giữ toàn bộ dự đoán, đường risk–coverage và diện tích dưới đường này (AURC).
- Kiểm soát số lớp ứng viên, độ chi tiết của nhãn và chất lượng ảnh để tránh quy mọi khác biệt cho yếu tố văn hoá.

### RQ2 — Khả năng chuyển ngưỡng từ chối

**Ngưỡng từ chối chọn trên tập phát triển gồm khái niệm phổ biến còn đạt mức lỗi mục tiêu khi áp dụng sang khái niệm văn hoá Việt không?**

- Chọn ngưỡng trên tập phát triển nguồn theo một mức lỗi mục tiêu được định trước; cố định ngưỡng trước khi đánh giá tập đích.
- Báo cáo cả tỷ lệ lỗi và tỷ lệ giữ lại thực tế trên tập đích; mục tiêu ở tập phát triển không phải bảo đảm cho tập đích.
- Nếu đủ dữ liệu, thêm đối chứng dùng tập phát triển Việt Nam riêng để đo lợi ích của hiệu chỉnh theo miền. Không chọn ngưỡng bằng nhãn test.

### RQ3 — Ảnh hưởng của ngôn ngữ prompt

**Với cùng ảnh và lớp ứng viên, đổi prompt Anh sang Việt ảnh hưởng thế nào đến khả năng xếp hạng độ tin cậy và quyết định từ chối?**

- Dùng cặp prompt tương đương nghĩa, giữ số template bằng nhau và rà chất lượng bản dịch.
- Đánh giá riêng thay đổi accuracy, AURC và lỗi tại các mức coverage cố định.
- Khi xét chuyển ngưỡng giữa ngôn ngữ, chọn ngưỡng ở một điều kiện rồi giữ nguyên ở điều kiện còn lại. Không diễn giải chênh lệch thang điểm đơn thuần thành khác biệt về hiểu biết văn hoá.

**Ưu tiên:** RQ1 và RQ2 là trọng tâm; RQ3 là đối chứng mở rộng nếu dữ liệu và thời gian cho phép.

## 3. Khái niệm và cách đo

| Khái niệm | Định nghĩa trong project |
|---|---|
| Zero-shot classification | Encoder đóng băng; lớp được biểu diễn bằng văn bản; không huấn luyện bộ phân loại bằng ảnh gán nhãn của các lớp đích. |
| Selective prediction | Hệ thống giữ lại dự đoán khi điểm tin cậy đạt ngưỡng, còn lại trả về trạng thái từ chối. |
| Coverage | Số dự đoán được giữ lại chia cho tổng số mẫu đánh giá. |
| Selective risk | Số dự đoán sai trong tập được giữ lại chia cho số dự đoán được giữ lại. Khi không giữ mẫu nào, risk không xác định. |
| Risk–coverage / AURC | Đo sự đánh đổi giữa tỷ lệ giữ lại và tỷ lệ lỗi khi thay đổi ngưỡng; AURC thấp hơn thể hiện kết quả tốt hơn theo định nghĩa này. |
| Prompt disagreement | Mức khác nhau giữa dự đoán của các template cho cùng một ảnh; cần chốt công thức trước khi chạy đánh giá chính. |

Nếu selector hoặc temperature được hiệu chỉnh bằng nhãn dev, phải công bố điều đó. Encoder vẫn đóng băng, nhưng toàn bộ hệ thống không còn là quy trình hoàn toàn không dùng nhãn hiệu chỉnh.

So sánh AURC phải đi kèm accuracy toàn tập vì mức lỗi nền khác nhau có thể ảnh hưởng kết quả. Đường risk–coverage trên test dùng để đánh giá khả năng xếp hạng, không dùng để chọn ngưỡng triển khai.

## 4. Thiết kế tối thiểu đề xuất

| Thành phần | Phương án ban đầu |
|---|---|
| Mô hình | CLIP và SigLIP2 đóng băng; chạy lần lượt để phù hợp tài nguyên. Chốt checkpoint theo năng lực ngôn ngữ và bộ nhớ sau pilot. |
| Dữ liệu | Một nhóm khái niệm phổ biến và một nhóm khái niệm văn hoá Việt, có tập dev/test riêng và nguồn ảnh rõ ràng. Chưa chốt bộ dữ liệu hoặc quy mô. |
| Prompt | Một pool template tiếng Anh và bản tiếng Việt tương đương nghĩa; cố định trước test. |
| Baseline | Luôn dự đoán; selector dùng điểm cao nhất; selector dùng margin; selector dùng disagreement. |
| So sánh | Cùng ảnh, tập lớp ứng viên, template và model khi so các selector. Ghi rõ cách chuyển điểm ảnh–văn bản thành confidence cho từng model. |
| Đánh giá | Accuracy, risk–coverage, AURC; risk và coverage tại ngưỡng đã chọn trên dev. |
| Phân tích lỗi | Khái niệm dễ nhầm, nhãn quá chi tiết, dấu hiệu thị giác yếu, sai do cách gọi hoặc ngôn ngữ prompt. |

Khung ngày 11/11 cần chạy xuyên suốt: đọc manifest → mã hoá ảnh/văn bản → dự đoán và tính điểm tin cậy → chọn ngưỡng trên dev → xuất bảng/đồ thị test. Pilot nhỏ chỉ kiểm tra pipeline; chưa đủ cho kết luận nghiên cứu.

Các kiểm soát cần có trước thí nghiệm chính:

- Loại ảnh trùng và gần trùng giữa dev/test; giữ các biến thể của cùng ảnh trong một split.
- Khớp tương đối nhóm nguồn/đích về số lớp, số ảnh, độ chi tiết nhãn và loại nội dung. Chênh lệch còn lại phải được báo cáo.
- Giữ lớp đúng trong tập ứng viên của bài toán chính. Phát hiện lớp chưa biết (open-set) là một nhiệm vụ khác, cần protocol riêng.
- Dùng so sánh ghép cặp trên cùng ảnh; ước lượng khoảng tin cậy phù hợp với cấu trúc lớp/nguồn ảnh. Không xem nhiều prompt của cùng ảnh là các mẫu độc lập.
- Không coi điểm softmax hoặc sigmoid thô là xác suất đúng đã được hiệu chuẩn.

## 5. Paper nền từ ma trận

### P1. You Are What You Prompt: Prompt Quality, Domain Shift, and Uncertainty in Agrifood Vision-Language Models

- Nguồn: [trang bài và abstract](https://arxiv.org/abs/2608.18116).
- DOI bản preprint: [10.48550/arXiv.2608.18116](https://doi.org/10.48550/arXiv.2608.18116).
- **Vai trò:** nền phương pháp cho RQ1–RQ2. Bài đánh giá CLIP/SigLIP trong miền thực phẩm/nông nghiệp và giới thiệu PID, sử dụng bất đồng giữa prompt để phát hiện dự đoán sai khi chuyển miền.
- **Cần đọc tiếp:** công thức PID, baseline confidence, protocol và metric phát hiện lỗi.
- **Giới hạn:** chưa xác nhận thiết kế selective prediction từ toàn văn. Ý tưởng dùng prompt disagreement đã có tiền lệ, không phải đóng góp mới của nhóm.

### P2. CROPE: Evaluating In-Context Adaptation of Vision and Language Models to Culture-Specific Concepts

- Nguồn: [trang bài và abstract](https://arxiv.org/abs/2410.15453).
- DOI bản preprint: [10.48550/arXiv.2410.15453](https://doi.org/10.48550/arXiv.2410.15453).
- **Vai trò:** nền thiết kế đối chứng văn hoá cho RQ1. Benchmark phân biệt kiến thức trong tham số với thông tin bổ sung lúc suy luận, và so sánh khái niệm văn hoá với khái niệm phổ biến.
- **Cần đọc tiếp:** cách chọn khái niệm, tạo câu hỏi và kiểm soát thông tin ngữ cảnh.
- **Giới hạn:** nhiệm vụ gốc là VQA/thích nghi theo ngữ cảnh; cần thiết kế lại nếu dùng cho phân loại có từ chối.

### P3. Evaluating Cultural Knowledge Editing in Vision-Language Models — CulturalBind

- Nguồn: [trang bài và abstract](https://arxiv.org/abs/2610.39602).
- DOI bản preprint: [10.48550/arXiv.2610.39602](https://doi.org/10.48550/arXiv.2610.39602).
- **Vai trò:** cơ sở phân tích lỗi. Đánh giá trước chỉnh sửa cho thấy mô hình có thể biết khái niệm qua văn bản nhưng không nhận diện được trong ảnh.
- **Cần đọc tiếp:** cách đo kiến thức văn bản/thị giác và danh sách khái niệm, quốc gia.
- **Giới hạn:** chưa xác nhận dữ liệu Việt Nam. Không cần triển khai knowledge editing trong bản tối thiểu; nhận diện sai không chứng minh ảnh thiếu bằng chứng.

### P4. Seeing Culture: A Benchmark for Visual Reasoning and Grounding

- Nguồn: [bản EMNLP 2025 trên ACL Anthology](https://aclanthology.org/2025.emnlp-main.1131/).
- DOI bản hội nghị: [10.18653/v1/2025.emnlp-main.1131](https://doi.org/10.18653/v1/2025.emnlp-main.1131).
- **Vai trò:** tham khảo dữ liệu và bằng chứng thị giác. Benchmark gồm ảnh văn hoá Đông Nam Á, yêu cầu chọn đáp án rồi phân đoạn hiện vật làm bằng chứng.
- **Cần đọc tiếp:** dữ liệu Việt Nam, quyền sử dụng, nhãn và khả năng chuyển sang classification.
- **Giới hạn:** task gốc là reasoning/grounding; chưa cung cấp căn cứ để mặc định mỗi ảnh có nhãn đủ/thiếu bằng chứng.

**Thứ tự đọc:** P1 → P2 → P3 → P4. Các DOI preprint ở trên được ghi riêng với DOI bản hội nghị; không thay thế việc kiểm tra phiên bản xuất bản cuối cùng.

## 6. Khoảng trống ứng viên và giới hạn kết luận

Khoảng trống cần kiểm tra là **khả năng chuyển của tín hiệu tin cậy và ngưỡng từ chối sang miền khái niệm văn hoá Việt, dưới các điều kiện ngôn ngữ prompt được kiểm soát**.

Trong mô tả của 64 dòng ma trận, chưa thấy bài đặt selective prediction/risk–coverage làm nhiệm vụ chính. Đây chỉ là nhận xét về phạm vi ma trận hiện tại. Cần đọc toàn văn các bài gần nhất và bổ sung literature về selective classification, calibration dưới domain shift và abstention của VLM trước khi tuyên bố tính mới.

Đóng góp có thể hướng tới là một protocol tái lập, tập đánh giá có nguồn gốc rõ ràng và phân tích khi nào các selector thất bại. Chỉ đổi dữ liệu sang Việt Nam, đổi ngôn ngữ prompt hoặc dùng disagreement chưa tự tạo thành đóng góp phương pháp mới.

Với CLIP/SigLIP2, từ chối là hành vi của selector được thêm vào hệ thống. Kết quả không chứng minh mô hình có khả năng nội tại “biết rằng mình không biết”.

## 7. Mở rộng: ảnh thiếu bằng chứng

**RQ mở rộng:** Khi dấu hiệu nhận diện bị che khuất hoặc loại bỏ, hệ thống có tăng tỷ lệ từ chối một cách phù hợp không?

Chỉ triển khai khi có cặp ảnh được kiểm soát và đánh giá của người về khả năng nhận diện từ ảnh. Cần tách thiếu bằng chứng thị giác khỏi thiếu kiến thức của người đánh giá hoặc mô hình. Crop/occlusion là đề xuất thí nghiệm của nhóm, không phải kết quả đã xác nhận của các paper trên.

## 8. Bottleneck và phân công gợi ý

| Phần việc | Bottleneck cần giải quyết | Đầu ra |
|---|---|---|
| Thành viên 1: dữ liệu | Quyền dùng ảnh, nhãn văn hoá, độ chi tiết lớp và ảnh trùng | Manifest có nguồn, nhãn, split và đối chứng nguồn/đích. |
| Thành viên 2: mô hình | Tài nguyên, checkpoint và thang điểm khác nhau | Pipeline suy luận có lưu cấu hình và điểm từng lớp/template. |
| Thành viên 3: selector | Tái lập PID, tránh chọn ngưỡng trên test | Baseline confidence/margin/disagreement và đánh giá risk–coverage. |
| Thành viên 4: literature và phân tích | Chưa xác nhận gap, kiểm soát chất lượng prompt | Ghi chú toàn văn, rà cặp Anh–Việt và phân tích lỗi. |

Các thành viên cần kiểm tra chéo nhãn và prompt. Những quyết định còn mở gồm bộ dữ liệu, checkpoint, số lớp/ảnh, pool prompt, công thức disagreement và mức lỗi mục tiêu; phải chốt trước khi chạy test chính.
