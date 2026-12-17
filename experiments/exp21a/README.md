# Exp21A · Xếp hạng ứng viên bằng embedding tiếng Việt

17/12/2026. Chạy ngoại tuyến, không huấn luyện. Đây là khảo sát lại 31 câu đã xem với nhãn AI exp18B cần xác nhận. Chưa có tập kiểm thử độc lập.

## Kết quả trên tập hợp ứng viên exp20

Giữ nguyên union_C (top 10 B cộng điều khớp concept trực tiếp), 518 cặp ứng viên, trung bình 16,71 điều mỗi câu. Dùng câu hỏi gốc, không kèm tiêu đề hoặc đáp án. Đối chứng exp20 dùng cụm viết lại, do đó khác cả biểu diễn truy vấn lẫn cách tính điểm. Điểm trung bình theo câu trên mọi REQUIRED, kể cả 11 cặp ngoài BLHS và 2 tạm giữ tính là trượt.

| Phương án | R@3 | R@5 | R@10 | MRR@10 | Câu tăng / giảm R@5 so với exp20 |
|---|---:|---:|---:|---:|---:|
| exp20 union_C_C |53,2%|64,0%|64,0%|59,8%|0 / 0|
| Tiêu đề |53,8%|61,3%|70,4%|59,8%|2 / 5|
| Toàn điều |60,2%|68,8%|72,0%|65,3%|2 / 0|
| Khoản gần nhất |67,7%|70,4%|72,0%|70,9%|3 / 1|
| Tên concept |31,7%|42,5%|68,8%|46,0%|2 / 11|
| Toàn điều và concept |52,2%|62,9%|72,0%|61,8%|2 / 3|

Khoản gần nhất đưa 33/34 cặp REQUIRED có trong tập ứng viên vào top 5, đủ toàn bộ mục tiêu ở 18/31 câu. Khoảng bootstrap ghép cặp 95% cho chênh lệch R@5 với exp20 từ −1,6 đến +17,7 điểm phần trăm (10.000 lần lấy lại mẫu theo câu, seed 21). Mẫu nhỏ, chưa kết luận phương án thắng trên dữ liệu mới.

| Mã câu | Mục tiêu | Hạng exp20 | Toàn điều | Khoản gần nhất |
|---|---|---:|---:|---:|
|6131|BLHS:123|12|1|1|
|5945|BLHS:123|16|5|5|
|207|BLHS:125|13|6|3|
|9689|BLHS:146|1|4|8|

Ở 9689, khoản được chọn cho 146 là 146.1 (0,4406), thấp hơn ngưỡng hạng 5 (0,4615). Cả năm điều đứng đầu đã có trong B10. Bỏ ứng viên mở rộng vẫn không cứu được mục tiêu. Chưa đủ dữ liệu để giải thích nguyên nhân ngữ nghĩa.

## Tách tác dụng mở rộng ứng viên

Giữ điểm embedding, giới hạn lại top 10 B trước khi xếp. Với khoản gần nhất, R@5 từ 62,37% trên B10 lên 70,43% trên union_C. Chỉ ba câu đầu trong bảng đổi điểm. Với toàn điều, tương ứng 63,98% và 68,82%. Hai tập khác kích thước, chưa tách riêng tác động tăng số lượng ứng viên. Cần so thêm với B cùng kích thước trên mẫu mới.

## Phương pháp

- Mô hình AITeamVN/Vietnamese_Embedding_v2 theo revision của exp03. Vector token đầu chuẩn hóa L2, cosine. Tách mỗi văn bản thành cửa sổ 384 token liên tiếp, lấy trung bình vector rồi chuẩn hóa. Không cắt bỏ đuôi.
- Nguồn exp12/layer1.json, loại mục retired. Tiêu đề dùng văn bản nút điều, có thể chứa cả nội dung nếu không chia khoản. Toàn điều ghép nút điều và các khoản, điểm. Mỗi khoản kèm tiêu đề điều và các điểm con. Chọn cosine lớn nhất, dùng nút điều khi không có khoản. Chưa đánh giá độ đúng của chính khoản được chọn.
- Chỉ 41/151 điều có tên concept, tương ứng 332/518 cặp ứng viên. Phép thử chỉ tên concept đưa điều thiếu tên xuống cuối. Kết quả chịu ảnh hưởng độ phủ. Phép trộn lấy trung bình hai cosine, giữ điểm toàn điều nếu thiếu concept. Đồng điểm giữ thứ tự union_C.
- Thử bổ sung Reciprocal Rank Fusion trên hai top 10, hằng số 60, trọng số bằng nhau. R@5 tốt nhất của nhóm này là 67,2% với bản trộn. Không dùng nhãn để tính điểm. Chưa chỉnh tham số hay dùng LLM xếp hạng.

## Tái lập

Từ thư mục này chạy python3 embed.py, python3 score.py, python3 check.py rồi python3 ablation.py. Cần cache mô hình exp03, thư viện theo metadata.json và questions.json cục bộ từ exp18. Vectors chỉ lưu cục bộ. Có thể chạy DEVICE=cpu python3 embed.py. Nếu chỉ kiểm tra các bảng đã lưu, dùng python3 check.py.

- targets.csv ghi hạng của 50 cặp, ô trống khi không có trong tập. B là hạng toàn kho exp20. base là hạng union_C_C.
- report.json gồm năm phạm vi nhãn. ranks.json ghi thứ hạng (base chỉ giữ top 10). similarities.json ghi điểm và khoản đạt cực đại. ablation.json đối chiếu với B10.
- Đề xuất khóa hai đối chứng toàn điều và khoản gần nhất trước khi đánh giá độc lập. Nếu thử LLM, dùng cùng tập ứng viên và không cung cấp đáp án.
