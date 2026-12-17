# Exp21B · Xếp hạng bằng DeepSeek và kiểm tra dữ kiện

17/12/2026. Thử nghiệm hậu nghiệm 31 câu exp17, cùng tập union_C và nhãn tạm exp18B. [Bảng rà cục bộ](index.html) và [đối chiếu 50 cặp](targets.csv). Các đề xuất của AI cần xác nhận.

## Kết quả

| Phương án | Recall@3 | Recall@5 | Recall@10 | MRR@10 |
|---|---:|---:|---:|---:|
| exp20 cộng điểm |53,23%|63,98%|63,98%|59,78%|
| exp21A khoản gần nhất |67,74%|70,43%|72,04%|70,9%|
| exp21B embedding chọn khoản rồi LLM xếp lại |70,43%|70,43%|72,04%|81,11%|
| Một lần gọi, lỗi định dạng dùng exp21A |69,35%|70,43%|72,04%|81,11%|

Mỗi câu có trọng số như nhau. Mọi REQUIRED được tính, kể cả ngoài BLHS hoặc địa chỉ tạm giữ là trượt. 18/31 câu đủ mục tiêu trong top 5 ở cả exp21A theo khoản và exp21B. Với câu 9689, BLHS:146 từ hạng 8 lên 1. Câu 5945, BLHS:123 từ 5 xuống 7. Hai thay đổi bù nhau ở Recall@5. Hai cặp đồ thị tìm thêm còn lại là 6131 (BLHS:123 giữ hạng 1) và 207 (BLHS:125 từ 3 lên 2). Khoảng bootstrap ghép cặp 95% cho chênh lệch Recall@5 là −4,84 đến +4,84 điểm phần trăm (10.000 lần, seed 21). MRR chỉ đo vị trí mục tiêu đúng đầu tiên. Chưa xác nhận trên mẫu mới.

## Đầu vào và kiểm tra

Dùng deepseek-v4-1-flash qua API đã cấu hình. Gửi câu hỏi đã thay một số tên riêng bằng ký hiệu, không gửi đáp án, mã câu, nhãn hoặc điểm. Ứng viên xáo trộn cố định theo câu. Mỗi điều có nút điều cùng tối đa một khoản do exp21A chọn và các điểm con. LLM có thể thiếu dữ kiện từ khoản khác. Đây là phép đo thêm LLM sau embedding. Câu hỏi và nguồn được gửi tới dịch vụ bên ngoài. Không coi thay tên là đã loại hết khả năng nhận diện.

22/31 câu hợp lệ ngay lần đầu, 4 câu ở lần hai, 5 câu sau khi chuyển sang mã ứng viên riêng ở lần bốn. Chọn lần hợp lệ đầu tiên theo cấu trúc (10 điều riêng biệt trong tập và 5 đối tượng chi tiết), không chọn theo điểm. Tổng 50 phản hồi. API báo total_tokens 24.921 gồm 100 prompt và 24.821 completion, đồng thời báo riêng cache_creation_input_tokens 291.387. Không suy ra chi phí tiền từ các trường này. Phương án dự phòng là mô phỏng trên phản hồi đầu tiên, 31 lượt, total_tokens 15.341 và cache_creation_input_tokens 204.114.

Trên 155 đề xuất top 5, 142 địa chỉ trùng khóa thuộc đúng điều và đoạn đã gửi (35 cấp điều, 51 cấp khoản, 56 cấp điểm). 95 đoạn tình tiết khớp liên tiếp trong câu hỏi NFC đã thay tên. 92 dòng qua cả hai kiểm tra. 139 dòng có đề xuất làm rõ. Các kiểm tra chỉ xác nhận vị trí, chưa xác nhận ý nghĩa, mức cần thiết của câu hỏi bổ sung hay tính áp dụng. Không đưa thẳng vào Rule Engine. Màu vàng ở giao diện đánh dấu thiếu ít nhất một kiểm tra. Dữ kiện sai vị trí được loại khỏi trường tương ứng, vẫn giữ hạng để chấm.

## Tái lập và tệp

- Cần dữ liệu exp18, exp20, exp21a. Với cache hiện có chạy python3 score.py, python3 check.py và python3 view.py. Không gọi API khi chấm lại.
- Chỉ khi thiếu cache và chấp nhận chi phí, chạy python3 infer.py all rồi python3 repair.py. Phản hồi có thể khác giữa các lần chạy. Mã sửa định dạng cho năm câu nằm trong repair.py.
- raw/, proposals.json và index.html giữ cục bộ. proposals.json lưu vị trí [đầu, cuối) theo ký tự Unicode trong question(i) và câu hỏi bổ sung chưa xác nhận. audit.csv chỉ lưu cờ và vị trí. ranks.json là top 10. report.json gồm năm phạm vi nhãn. fallback.json lưu phép thử một lượt.
- Đề xuất giữ embedding theo khoản làm đối chứng chính. Thử mã ứng viên ngay từ đầu và dùng đoạn đánh số cho tình tiết. Trước khi đánh giá lớp 3, cần rà riêng độ đúng ở cấp khoản, điểm và ý nghĩa của dữ kiện trên mẫu mới.
