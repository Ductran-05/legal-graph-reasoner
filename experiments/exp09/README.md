# exp09 · Thử chuyển sang các loại điều luật khác

BLHS 135/VBHN-VPQH, nguồn exp01/src/blhs.txt chuẩn hóa NFC. Mẫu ngoài hai điều 172, 174 của exp08. Đây là phép thử có chủ đích, chưa chứng minh mô hình chưa gặp văn bản trong huấn luyện hoặc từ điển. Các tiêu chí do Codex dựng, cần xác nhận. Không dùng kết quả này để kết luận pháp lý.

| Nhóm | Phạm vi | Nội dung kiểm tra |
|---|---|---|
| Định nghĩa | Điều 30, dòng 159–160 | Liên kết khái niệm tới nơi định nghĩa |
| Liệt kê | Điều 33 khoản 1, 2, dòng 182–189 | Sáu tư cách thành viên của hai nhóm hình phạt |
| Nguyên tắc | Điều 6 khoản 1, dòng 49–50 và Điều 33 khoản 3, dòng 190 | Nhận diện chủ thể và nhóm hình phạt. Chưa kiểm tra logic áp dụng |
| Dẫn chiếu và ngoại lệ | Điều 19, dòng 104–107 | Liên kết đến điều, khoản, chương và điều kiện của ngoại lệ. Không chấm toán tử ngoại lệ lớp 3 |
| Tội và hình phạt | Điều 180, dòng 1336–1338 | Vai, hành vi, trạng thái, trị giá và hình phạt |

6.1 nối hai dòng bằng khoảng trắng. 30.body là mã kỹ thuật cho đoạn không đánh số. Không coi đó là khoản 1. Nguồn, tiêu chí và mã exp08 được băm trước lần gọi đầu tiên. Không chạy lại sample.py nếu muốn giữ nguyên tệp lock.json.

gold.json chọn 39 tiêu chí cụ thể, không liệt kê mọi cạnh đúng. Mỗi tiêu chí gồm nguồn, quan hệ, chủ thể và đối tượng. Chấm theo tên concept NFC không phân biệt hoa thường, giữ nguyên biến, số và cận. Không cho điểm tiêu đề hay THUOC. Các cách diễn đạt tương đương khác bộ tiêu chí có thể bị tính trượt. Không suy ra precision hay so trực tiếp phần trăm với exp08.

## Kết quả ngày 17/12/2026

| Nhóm | Khớp | Nhận xét |
|---|---:|---|
| Định nghĩa | 0/1 | 30.body sinh HAS_STATE trên 30.1/x, biến có phạm vi không tồn tại. Không sinh DEFINED_IN. |
| Liệt kê | 0/6 | 33.1 trả trường rỗng. 33.2 sinh HAS_SANCTION nhưng thiếu MEMBER_OF. |
| Nguyên tắc | 0/5 | Quy chủ thể về biến người, mất tên nhóm cụ thể. |
| Dẫn chiếu và ngoại lệ | 1/7 | Chỉ khớp điều kiện tại 19.3. Không sinh DAN_CHIEU. |
| Tội và hình phạt | 18/20 | 180.1 dùng HAS_CHARACTERISTIC trên sự kiện cho lỗi vô ý thay vì HAS_STATE trên người. Tên hình phạt cảnh cáo thừa tiền tố phạt. |

Tổng 19/39. Riêng Điều 180 chiếm 20 tiêu chí nên cần xem từng nhóm. 17 tiêu chí có rào cản ngay ở code. Bộ dựng không sinh DEFINED_IN hoặc MEMBER_OF, không sinh MENTIONS cho các nhóm chủ thể và hình phạt đang xét, chỉ dò danh sách số sau cụm các điều nên bỏ qua cả năm dẫn chiếu. Không thể giải quyết chỉ bằng thay model.

Rủi ro truy vấn ở Điều 19: các cạnh CAUSES trái chiều tại 19.1 và 19.2, 19.3 cùng dùng biến 19.1/e. Có thể tách bằng nguồn nhưng không được ghép thành kết luận chung. Cần tách mệnh đề theo nguồn, giữ ngoại lệ cho lớp logic.

11 phản hồi Luna, tổng total_tokens API báo 29.114, chưa suy ra chi phí. Một phản hồi 19.2 dùng khóa dòng 2 thay vì 0, được lưu trong failed/ và gọi lại cùng prompt. Chấm sau khi có 10 phản hồi hợp lệ về định dạng. Không ghi vào registry.

## Tái lập

Chạy python3 evaluate.py trong thư mục exp09 để kiểm tra hash và chấm ngoại tuyến. Dùng python3 collect.py khi thiếu phản hồi, có thể phát sinh phí. Phản hồi nằm trong raw/, trường trung gian trong frames.json, đồ thị trong graph.json và đối chiếu từng tiêu chí trong report.json. Chỉ dùng đồ thị để phân tích lỗi.
