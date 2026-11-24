# Ma trận prior work (Giai đoạn 1)

Mục tiêu theo proposal v3 §9: 8–12 công trình, đối chiếu theo RQ, setting, selector, controls
và kết luận, để quyết định GO/NO-GO cho RQ1 (AUROC_f L1 − L4 sau class/label/household controls).

Danh sách ban đầu lấy từ tài liệu tham khảo của proposal. Ô trống là **chưa đọc toàn văn**;
chỉ điền sau khi đọc bài, ghi trang/mục làm bằng chứng. Không điền từ abstract hoặc tóm tắt tự động.

| # | Công trình | RQ / claim chính | Setting (dữ liệu, model) | Selector / score | Controls (class, label, household) | Kết luận | Trùng RQ1? | Người đọc | Trạng thái |
|---|---|---|---|---|---|---|---|---|---|
| 4 | Goyal et al. (2022), Fairness Indicators for Systematic Assessments of Visual Feature Extractors (FAccT) | | | | | | | | chưa đọc |
| 5 | Nwatu et al. (2023), Bridging the Digital Divide (EMNLP) | | | | | | | | chưa đọc |
| 6 | Gustafson et al. (2023), Exploring Why Object Recognition Performance Degrades Across Income Levels and Geographies (NeurIPS D&B) | | | | | | | | chưa đọc |
| 7 | Pouget et al. (2024), No Filter: Cultural and Socioeconomic Diversity in Contrastive VLMs (NeurIPS) | | | | | | | | chưa đọc |
| 8 | Tschannen et al. (2025), SigLIP 2 (arXiv:2502.14786) | | | | | | | | chưa đọc |
| 9 | Jones et al. (2021), Selective Classification Can Magnify Disparities Across Groups (ICLR) | | | | | | | | chưa đọc |
| 10 | Traub et al. (2024), Overcoming Common Flaws in the Evaluation of Selective Classification Systems (NeurIPS) | | | | | | | | chưa đọc |
| 11 | Dong et al. (2025/2026), To Trust Or Not To Trust Your VLM's Prediction (arXiv:2505.23745) | | | | | | | | chưa đọc |
| 12 | Sharma & Dutta (2026), Does Marginal Coverage Guarantee Class-Conditional Safety for Zero-Shot VLMs Under Shift? (arXiv:2608.19376) | | | | | | | | chưa đọc |
| 13 | Nwatu et al. (2026), Culture Affordance Atlas (AAAI) | | | | | | | | chưa đọc |
| 14 | Heng & Soh (2026), Know When to Abstain (ICLR) | | | | | | | | chưa đọc |

Bộ dữ liệu (không tính vào ma trận claim): [1] GeoDE, [2] Dollar Street, [3] Babel-ImageNet.

## Quy tắc quyết định (proposal §9)

- **NO-GO / đổi trọng tâm** nếu một bài đã giải quyết cùng claim: cùng income setting, cùng
  phép đo error-ranking và cùng các kiểm soát.
- **NO-GO** nếu thiết kế không phân biệt được ranking degradation với label/class artifacts.
- Ghi bài mới tìm được vào bảng, kể cả khi bài đó làm hẹp claim.
