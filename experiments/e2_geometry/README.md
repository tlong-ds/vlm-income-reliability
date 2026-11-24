# E2 — geometry (phân tích phụ)

Image separability, text-anchor geometry và image–text alignment trên nguồn; so giá trị bổ sung
với baseline (accuracy, class frequency, confidence nguồn). Gate A chưa thấy lợi ích rõ: báo
negative result có giới hạn, không dùng E2 làm novelty mặc định (proposal v3 §6).

Trạng thái: chưa bắt đầu. Dùng lại embedding của run E1 (`load_run(...).image_emb`,
`text_emb`); không cần chạy lại model.
