# Exp19 · Vì sao chỉ hai câu tăng Recall@5?

17/12/2026 · Phân tích hậu nghiệm trên 31 câu exp17 với 50 cặp REQUIRED của exp18B. Nhãn AI cần xác nhận. Không gọi API, không thay đổi đồ thị gốc. [Xem từng câu](index.html).

## Kết quả

Dùng riêng các cụm viết lại như exp17. B có BM25, cấu trúc và dẫn chiếu lớp 1. C thêm khái niệm trực tiếp. D thêm lan truyền một bước theo cạnh có hướng đến nút chưa kích hoạt. Đơn vị chấm là điều. Mỗi câu có trọng số bằng nhau. Căn cứ ngoài BLHS và địa chỉ tạm giữ tính là trượt.

| Phương án | R@1 | R@3 | R@5 | R@10 | MRR@10 |
|---|---:|---:|---:|---:|---:|
| B |26,34|52,69|59,14|63,98|57,72|
| C |29,57|53,23|63,98|63,98|59,78|
| D |29,57|53,23|63,98|63,98|59,78|

Đơn vị %. So B với D, danh sách top 5 đổi ở 26 câu, trong đó 22 câu đổi thành phần. Hai câu tăng, 29 giữ nguyên Recall@5. Cả hai mục tiêu mới đều có sẵn trong top 10 của B. Tỷ lệ tìm đủ mọi mục tiêu tăng từ 14/31 lên 16/31.

## Phân rã 50 mục tiêu

| Trạng thái | Số cặp | Trong top 5 B | Trong top 5 D |
|---|---:|---:|---:|
| other_doc · văn bản khác |11|0|0|
| hold · địa chỉ tạm giữ |2|0|0|
| outside_layer2 · BLHS ngoài 43 điều có nút |8|6|6|
| inactive · có nút nhưng không nhận điểm lớp 2 |6|5|5|
| direct · nhận điểm trực tiếp |23|18|20|

Một cặp direct còn nhận điểm cạnh. Không có mục tiêu nào chỉ nhận điểm cạnh. Trong 29 mục tiêu có nút, B đã tìm được 23. Sáu ca còn lại giải thích giới hạn tăng điểm quan sát được.

- 7614 và 5154 cùng khớp “giết người” → X216ae7dc → BLHS:123. Điểm thêm 0,65/√17 ≈ 0,158. Hạng 9 → 4 và 6 → 2. Bỏ nút cùng cạnh liên quan làm mất cả hai mức tăng, Recall@5 về 59,14%.
- 6131 và 207 khớp cùng nút nhưng từ hạng 19 → 16 và 30 → 14. Câu 5945 khớp “trẻ em”, hạng 158 → 56. Cả ba còn ngoài top 10. Cách chia điểm theo số điều và chỉ giữ đường mạnh nhất mỗi kênh hạn chế điểm của khái niệm chung. Chưa cô lập được nguyên nhân duy nhất cho từng ca.
- 7519 có mục tiêu BLHS:9 hạng 280, không có cụm kích hoạt hoặc cạnh dẫn tới. Hai ca trượt khác ngoài phạm vi lớp 2 là 5945 với BLHS:15 và 1440 với BLHS:65.

## Đối chứng

331 nút và 36 cạnh. 30/31 câu khớp ít nhất một nút, 12 câu lan truyền. Cạnh làm đổi thứ tự top 5 ở 4 câu. Chỉ 12685 có mục tiêu nhận điểm cạnh, BLHS:142 từ hạng 2 lên 1, đổi chỗ với một mục tiêu khác. Chưa đủ bằng chứng về hiệu quả cạnh trên mẫu mới.

Bốn câu 12290, 12287, 7519, 5967 có cụm “cố ý gây thương tích” nhưng BLHS:134 không nhận điểm lớp 2. Bộ lọc exp16 bỏ “gây thương tích” do vượt ngưỡng 5%. Khôi phục riêng thuật ngữ của X2909f040 kích hoạt thêm nút này ở 10 câu. Khôi phục toàn bộ generic_term cho các nút còn tồn tại cũng được thử. Cả hai phép thử đều giữ nguyên Recall@5 từng câu. B đã tìm được BLHS:134 ở cả bốn ca.

Nhân cả hai kênh lớp 2 với 0,5 hoặc 2 cho R@5 lần lượt 60,75% và 56,45%. Tăng đồng loạt có thể đẩy ứng viên đúng xuống. Đây là phép thử độ nhạy trên mẫu đã xem.

## Tái lập

Chạy trong thư mục này với Python và openpyxl, bảng nguồn như exp18 và tệp exp18B đã sinh.

    python3 diagnose.py && python3 probe.py && python3 view.py

diagnose.py kiểm tra hai khóa exp17, lấy điểm từng kênh khi hàm rank trả về, kiểm tra top 10 B/D với exp17 và chênh lệch từng câu với exp18B. targets.csv lưu hạng đầy đủ, ô trống khi không có điểm hoặc không thuộc tập ứng viên. paths.json chứa đường mạnh nhất từng kênh của mục tiêu BLHS và top 10 B/C/D, mã nút tra trong exp17/layer2.json. summary.json chứa chỉ số, probes.json lưu đối chứng theo câu. HTML dùng tiêu đề câu hỏi cục bộ. Các phép thử chỉ đo hành vi truy xuất, chưa đánh giá đúng sai pháp lý hay độ chính xác của từng liên kết.

Bước tiếp theo đề xuất giữ cố định truy vấn và thử xếp lại top 10 của B bằng khái niệm trực tiếp. Đo riêng truy hồi ứng viên cho ca ngoài top 10. Khóa phương án trước khi thử trên câu mới đã loại trùng và có nhãn rà độc lập.
