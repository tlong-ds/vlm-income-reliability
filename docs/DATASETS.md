# Nguồn dữ liệu và mục đích sử dụng

Tổng hợp nguồn đã kiểm tra trong phiên thảo luận ngày 07/11/2026. Đây là danh mục ứng viên; chưa tải và kiểm tra toàn bộ ảnh. Quy mô là số do nguồn công bố, không phải số mẫu nhóm đã nghiệm thu.

| Dataset | Nguồn | Mục đích | Trạng thái / ưu tiên |
|---|---|---|---|
| Food-101 | [Chính thức](https://data.vision.ee.ethz.ch/cvl/datasets_extra/food-101/) · [Hugging Face](https://huggingface.co/datasets/ethz/food101) | Miền nguồn cho baseline; chọn ngưỡng trên source-dev, kiểm tra trên source-test. | 101.000 ảnh / 101 lớp. Train có nhiễu nhãn; cần rà phần calibration. Ưu tiên trước. |
| 30VNFoods | [Kaggle](https://www.kaggle.com/datasets/quandang/vietnamese-foods) · [Repo tác giả](https://github.com/ds4v/30VNFoods) | Miền đích món Việt; đo selective risk/coverage khi chuyển ngưỡng. | 25.136 ảnh / 30 lớp, khoảng 4,5 GB. Metadata Kaggle ghi CC BY-NC-SA 4.0; tác giả cảnh báo nhiễu cao ở lớp Bánh đúc. Ưu tiên trước. |
| GeoDE | [Repo](https://github.com/princetonvisualai/geode_dataset) · [Trang dự án](https://geodiverse-data-collection.cs.princeton.edu/) | Đối chứng chuyển vùng địa lý trong khi giữ cùng lớp đồ vật. | 61.940 ảnh / 40 lớp / 6 vùng. Không phải benchmark Việt Nam. Trang tải gặp 502 ở lần kiểm tra; chưa xác minh tải thành công. |
| CROPE | [Hugging Face](https://huggingface.co/datasets/Malvinan/CROPE) | Kiểm tra khái niệm văn hoá, hard negatives và vai trò định nghĩa. | 1.060 dòng VQA yes/no; card ghi CC BY 4.0. Chuyển sang classification phải công bố protocol mới. |
| SEA-VQA | [Hugging Face](https://huggingface.co/datasets/wit543/sea-vqa) · [Dự án](https://wit543.github.io/sea-vqa) | Mở rộng sang VQA về di sản/thực hành văn hoá, có phần Việt Nam. | 515 ảnh / 1.999 câu hỏi; split Việt Nam có 313 câu hỏi, không phải 313 ảnh. Card ghi CC BY-SA 4.0; cần kiểm tra URL ảnh và trường copyright. |
| Seeing Culture | [Hugging Face](https://huggingface.co/datasets/Multimedia-SMU/seeingculture-benchmark) · [Repo](https://github.com/buraksatar/SeeingCulture) | Nhận diện và định vị bằng chứng; ứng viên mở rộng crop/occlusion. | Public dev có 149 dòng; ảnh và bộ đánh giá đầy đủ cần xin tác giả. Annotation CC BY-NC-SA 4.0; ảnh thuộc nguồn gốc. Không dùng làm phụ thuộc của mốc đầu. |
| VinaFood21 | [Nhóm tác giả](https://uit-together.github.io/) | Dự phòng; có thể kiểm tra chuyển nguồn ảnh giữa các lớp món Việt tương ứng. | Công bố 13.950 ảnh / 21 món. Link GitHub do tác giả dẫn trả 404 ở lần kiểm tra. Chưa có đường tải được nghiệm thu. |
| CIFAR-10 gallery | [Chính thức](https://www.cs.toronto.edu/~kriz/cifar.html) | Kiểm tra tầng suy luận và định dạng đầu ra. | Script `prepare-demo` tải 20 ảnh; không dùng làm bằng chứng về văn hoá hay tái lập paper. |

## Thiết kế ghép dữ liệu đề xuất

1. Food-101 source-dev: rà nhãn, chọn ngưỡng và đóng băng protocol.
2. Food-101 source-test: đánh giá miền nguồn độc lập.
3. 30VNFoods target-test: giữ ngưỡng nguồn, báo cả risk và coverage thực tế.
4. Tuỳ tài nguyên, tách target-dev độc lập để đo lợi ích của hiệu chỉnh ngưỡng tại miền Việt.
5. GeoDE làm đối chứng bổ sung; giữ kết quả riêng theo dataset/vùng, không gộp accuracy với món ăn.

Food-101 có lớp phở và nhiều món gắn với các nền văn hoá. Không gọi Food-101 là “phi văn hoá”, cũng không mặc định dữ liệu nguồn nằm trong phân phối pretraining của VLM. Cặp Food-101 → 30VNFoods thay đổi nguồn ảnh lẫn tập lớp; kết quả chưa cô lập tác động nhân quả của văn hoá.

Giữ số lớp ứng viên, độ chi tiết nhãn và số ảnh tương đối tương xứng. Kiểm tra trùng/near-duplicate xuyên nguồn trước khi chia split. Giữ lớp đúng trong tập ứng viên của thí nghiệm closed-set. Chốt mọi loại bỏ theo chất lượng nhãn trước test, không loại lớp chỉ vì model đạt điểm thấp.

## Trước khi nhập dữ liệu

Ghi version, nguồn ảnh, điều kiện sử dụng, tên lớp/alias, cách rà nhãn và quy tắc split vào manifest/source metadata theo [DATA_FORMAT.md](DATA_FORMAT.md). License code GitHub không tự động là license của ảnh.

Dataset cho thí nghiệm tái lập vẫn cần lấy từ toàn văn/code của paper được chọn; danh sách trên chưa thay thế bước đó. Không tải toàn bộ các bộ mở rộng trước khi chốt nhu cầu.
