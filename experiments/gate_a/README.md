# Gate A — pilot 18–20/11/2026 (exploratory)

Bản sao nguyên trạng từ Google Drive `vlm-data/` (24/11/2026): code, notebook Colab, metadata
tập con đã tải, nhãn GeoDE và kết quả. **Không sửa** để khớp pipeline mới; đây là bằng chứng gợi ý.
Không chép ảnh và embedding (`results/pilot/emb/*.npz`, khoảng 97 MB, vẫn ở Drive).

Bản Drive của Gate A hiện nằm ở `MyDrive/vlm-gate-a/`. Khi tái lập pilot trên Colab, dùng
một bản sao notebook lịch sử và đặt `ROOT` thành `/content/drive/MyDrive/vlm-gate-a`.

| Thư mục | Nội dung |
|---|---|
| `code/vlm_probe/` | Code pilot (khác package `src/vlm_probe/` hiện tại); `drive_pilot.py` chứa ánh xạ topic → lớp và quy tắc thu nhập |
| `notebooks/` | `colab_download_to_drive.ipynb`, `colab_pilot.ipynb`, `colab_vi_source_accuracy.ipynb` (secret Kaggle đọc từ Colab, không có token trong file) |
| `data/dollarstreet/` | `pilot_subset.json` (nguồn, revision, quy tắc) và `meta/pilot_<topic>_NN.csv` (ảnh đã tải) |
| `data/geode/`, `data/labels/` | Tập con GeoDE và nhãn lớp en/vi |
| `results/pilot/<model>_<thời gian>/` | `report.md`, `summary.json`, `results.csv`, ... của từng lần chạy |

## Quy tắc pilot đã dùng (đọc từ code)

- **Ảnh:** bản re-host Hugging Face `iamshnoo/dollarstreet` @ `57026cadbdd851d02dd74361ca5ca176f9a57760`,
  byte gốc. Đã đối chiếu: id, thu nhập và hộ khớp `images_v2.csv` chính thức.
- **Mức thu nhập:** ngưỡng Gapminder cố định 60 / 240 / 960 USD/tháng (2 / 8 / 32 USD/ngày).
  Trên toàn bộ metadata cho đúng **38 hộ L1** như proposal ghi, và 99 / 118 / 148 hộ L2–L4.
- **Lớp:** 22 topic ánh xạ một-một sang lớp GeoDE (`DS_TOPIC_TO_CLASS`; ba topic đèn gộp thành
  `light_fixture`). Run cuối loại ba ánh xạ đáng ngờ: `trash_waste` → `dustbin`,
  `worship_places` → `religious_building`, `backyard` (`DS_EXCLUDE` trong `colab_pilot.ipynb`).
- **Lấy mẫu:** tối đa 60 ảnh mỗi (lớp, mức), seed 0; 2.754 ảnh Dollar Street.
- **Nguồn ngưỡng:** các run đã lưu dùng GeoDE châu Âu làm nguồn (CI bootstrap theo ảnh). Cấu hình
  `SOURCE = 'DS:L4'` (chốt 20/11) có trong notebook, nhưng **không có thư mục kết quả nào trong
  `results/pilot/` dùng nguồn này**; con số 22,8 điểm phần trăm của proposal chưa truy được về
  một file kết quả.

## Protocol hiện tại lấy gì từ Gate A

Quy tắc thu nhập Gapminder, nguồn ảnh HF (pin revision) và class map 19 topic / 17 lớp (22 topic
trừ ba ánh xạ đáng ngờ) được chép vào `protocol/dollarstreet/` làm bản nháp; xem
[protocol/CHANGELOG.md](../../protocol/CHANGELOG.md). Khác pilot: không giới hạn 60 ảnh/ô, chia
và bootstrap theo hộ, nguồn ngưỡng là L4 của chính Dollar Street.

`scripts/make_function_labels.py` (nhãn chức năng, E3) vẫn chưa tìm thấy source; chỉ còn `.pyc`.
