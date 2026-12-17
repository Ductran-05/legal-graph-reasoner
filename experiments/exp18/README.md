# Exp18A · Đối chiếu dẫn chiếu trong đáp án

Ngày 17/12/2026. Thí nghiệm ngoại tuyến. Mở [báo cáo cục bộ](index.html) để tìm theo mã câu, lọc nhóm và chọn từng đoạn tô màu. Bộ nhãn tạm chỉ đo sự trùng khớp địa chỉ. Vai trò từng điều, phiên bản có hiệu lực và kết luận pháp lý đều cần xác nhận.

## Độ phủ

Trong 231 đáp án, 227 có dẫn chiếu được nhận diện, 203 có ít nhất một địa chỉ khớp kho, 50 khớp từ hai văn bản và 88 có dấu hiệu dẫn ra ngoài kho. Các tập này giao nhau. Có 184 câu khớp BLHS, 24 BLTTHS, 22 BLDS, 15 NQ04-2025, 5 XLVPHC, 2 NQ03-2020 và 1 ND282-2025. Ba văn bản còn lại chưa có lượt khớp theo quy tắc này.

Trong 1.701 lượt sau khi tách danh sách, 789 khớp, 716 cần rà văn bản hoặc ngữ cảnh, 187 được nhận diện ngoài kho, 5 thiếu điều trong chỉ mục và 4 cần kiểm tra khoản hoặc điểm. Một đoạn có thể sinh nhiều lượt. Trong 154 câu chưa có bảng xếp hạng thực ở exp12–17, 107 có địa chỉ BLHS khớp. Cần kiểm tra trùng nội dung trước khi dùng làm tập kiểm thử mới.

## Chấm lại exp17

Giữ nguyên top của 31 câu. Recall@5 trung bình theo câu.

| Cấu hình | Cũ | Bỏ 19 ca nghi nhầm | BLHS khớp |
|---|---:|---:|---:|
| B |38,6%|45,9%|47,5%|
| rewrite_only_B |48,7%|56,5%|61,1%|
| rewrite_only_auto_D |53,0%|61,1%|64,8%|

Nhãn cũ có 89 cặp câu–điều. Kịch bản rà tay bỏ 19 cặp trên 12 câu. Bộ lọc tự động còn 63 cặp. Bảy cặp bị loại thêm gồm 11895 (2), 10902 (142, 144), 7650 và 121 (153, 377 mỗi câu). Cần rà riêng vì có thể mất điều đúng. Việc thu hẹp tập đích làm thay đổi điểm ngay cả khi thứ hạng giữ nguyên.

Với rewrite_only_auto_D, Precision@5 từ 25,8% xuống 23,9%. Tìm đủ nhãn BLHS khớp trong top 5 ở 15/31 câu. Khi tính cả các văn bản khớp trong kho, Recall@5 còn 62,4%, tìm đủ ở 13/31 câu. Ba câu có thêm NQ04-2025 nằm ngoài khả năng trả về của bộ tìm BLHS. Chưa tính dẫn chiếu ngoài kho. Chênh lệch 3,8 điểm phần trăm với rewrite_only_B trên nhãn BLHS khớp chỉ mang tính mô tả.

## Tái lập trên macOS

Cần Python 3.10+, openpyxl, textutil, bảng questions.xlsx tại đường dẫn trong prepare.py, 10 DOCX, chỉ mục thiết kế và kết quả exp12–17. Chạy tại thư mục này.

    python3 prepare.py && python3 resolve_documents.py && python3 evaluate.py && python3 render.py && python3 checks.py

- sources.json lưu SHA-256 và mốc dòng tính từ 1 theo cách đọc exp04. questions.json giữ các cột dưới dạng chuỗi NFC. citations.json lưu vị trí [start,end) theo ký tự Unicode trong đáp án, trích đoạn và phương pháp gán.
- Tách mẫu có chữ Điều. Dùng tên văn bản, tên chung cuối chuỗi, tiền tố hoặc tiêu đề điều duy nhất. Chỉ suy từ ngữ cảnh hoặc dẫn tương đối thì giữ ở review. Mã văn bản dựa trên tên hoặc loại, số và năm, có thể nhầm cơ quan ban hành hoặc phiên bản. Chưa bao quát khoản đứng độc lập, danh sách phức tạp, lỗi chính tả hay mọi cách viết tắt. Cờ bãi bỏ chỉ dựa trên mẫu chữ ngắn.
- review.csv chứa các lượt chưa khớp và câu không phát hiện dẫn chiếu. Lọc changed trong HTML để xem câu exp17 đổi nhãn. Bốn tệp chứa nội dung hỏi đáp được giữ cục bộ qua .gitignore.
- gold.json lưu nhãn tạm theo văn bản và điều, khử trùng trong từng câu. Mọi vai trò là UNASSESSED. report.json lưu số liệu, thay đổi exp17 và bảng điểm các cấu hình theo nhóm. Loại 10 câu tổng hợp. Tổng cộng 77 mã câu thực khác nhau, có lặp giữa thí nghiệm.
- old dùng nhãn cũ, old_same giới hạn ở câu có BLHS khớp, blhs dùng nhãn BLHS khớp, all_docs tính mọi văn bản khớp trong kho. Bỏ câu có tập đích rỗng khỏi từng phép tính. R5/R10 là recall, P5 chia cho 5, MRR10 dùng nghịch đảo hạng đúng đầu tiên, all5/all10 là tỷ lệ câu tìm đủ tập đích. Các chỉ số lấy trung bình theo câu.

Bước 18B đề xuất rà 7 cặp bị loại thêm, kiểm tra 19 cặp nghi nhầm, rồi phân vai trò bắt buộc, hỗ trợ, thay thế hoặc chỉ nhắc tới trước khi so sánh bộ tìm. Chưa dùng LLM.
