# 18B · Vai trò của dẫn chiếu trong 31 đáp án exp17

Ngày 17/12/2026. Phân tích sau thử nghiệm, không còn là kiểm thử mù. Đây là đánh giá cách đáp án dùng dẫn chiếu. Nội dung pháp lý cần xác nhận.

[Mở bảng rà cục bộ](index.html) hoặc [xem CSV](audit.csv). Dấu * trong HTML đánh dấu 26 cặp bị bỏ ở 18A. Trong đó 19 thuộc văn bản khác theo ngữ cảnh, gồm cả một dẫn chiếu tương đối ở câu 8671. Sáu cặp thuộc phần ngoại lệ ở 10902, 7650 và 121 chỉ được nhắc. Một cặp ở 11895 liên quan văn bản sửa đổi, tạm giữ. Tổng cộng 7 cặp hold, gồm cả những ca nghi sai tiêu đề hoặc phiên bản. Không tự thay số điều.

Codex tóm tắt theo câu trong notes.txt. DeepSeek nhận tóm tắt, mã câu và địa chỉ đã khử trùng, không nhận bảng xếp hạng hay toàn bộ hỏi đáp. Chỉ xét dẫn chiếu có số điều do 18A phát hiện, kể cả ngoài kho và một địa chỉ thiếu trong chỉ mục. Không suy thêm căn cứ còn thiếu. Codex rà theo ngữ cảnh, chưa có chuyên gia độc lập. Hai lượt cùng dựa trên phần tóm tắt nên độ trùng 64/90 không phải độ chính xác. 26 bất đồng về vai trò khác với 26 cặp bị loại ở 18A.

- REQUIRED (50) cần cho phần trả lời trực tiếp, gồm cả hai phía khi câu hỏi yêu cầu phân biệt.
- SUPPORTING (16) giải thích bổ sung.
- ALTERNATIVE (6) nhánh tùy tình tiết.
- MENTIONED (18) ví dụ, danh sách hoặc ngoại lệ chỉ được nhắc.

## Recall@5 trung bình theo câu

| Tập đích | n | B | Viết lại | Viết lại + lớp 2 |
|---|---:|---:|---:|---:|
| all · mọi REQUIRED, tính cả ngoài kho và tạm giữ là trượt |31|40,3%|59,1%|64,0%|
| blhs · chỉ REQUIRED khớp BLHS |28|55,4%|78,6%|83,9%|
| corpus · chỉ REQUIRED khớp kho |28|51,8%|74,4%|79,8%|
| complete · mọi REQUIRED của câu đều khớp BLHS |20|47,5%|72,5%|80,0%|
| with_support · BLHS khớp gồm cả hỗ trợ |29|56,9%|77,6%|80,5%|

Các phép lọc bỏ câu không còn mục tiêu. Điểm all là kịch bản bảo thủ. Các nhánh thay thế chưa được chấm, đặc biệt câu 1440 chỉ còn mục tiêu án treo. Ở cả năm cách tính chỉ 7614 và 5154 tăng khi thêm lớp 2, các câu còn lại ngang điểm. Chưa đủ để kết luận trên dữ liệu mới.

## Tái lập

Từ thư mục này chạy python3 review.py rồi python3 view.py sau khi sinh dữ liệu 18A. roles.json lưu vị trí trong đáp án NFC. scores.json lưu mục tiêu, mã bị loại, chênh lệch và điểm bảy cấu hình exp17. Mã vai trò rà nằm trong review.py theo thứ tự địa chỉ sắp chữ ở infer.py.

Chỉ chạy infer.py khi cần gọi API có phí nếu thiếu cache. attempt.json lưu lượt hết giới hạn không có nội dung, model.json lưu lượt trả đủ câu, repair.json là lượt yêu cầu lại hai câu sai số nhãn theo khóa địa chỉ. Tổng 9.420 token theo phản hồi API. Mã gán theo vị trí ở lượt chính vẫn có thể sai thứ tự. Nên dùng khóa địa chỉ cho toàn bộ lần sau và rà độc lập trước khi mở rộng.
