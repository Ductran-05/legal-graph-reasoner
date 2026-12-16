# exp07 · Trích đồ thị hai điều bằng Luna ngày 17/12/2026

Nguồn BLHS 135/VBHN-VPQH, Điều 172 và 174. Đầu vào gồm 44 ID và nguyên văn lấy từ units của exp05, ontology v1 và phần mở rộng v1.1, 27 ứng viên của exp04 (24 ID C và 3 tên xuất hiện trong văn bản). Không gửi cạnh mẫu hoặc 24 đề xuất của exp05. Prompt hướng dẫn cách biểu diễn các vai, hình phạt và nhánh điều kiện. Đây là thử nghiệm có hướng dẫn trên hai điều đã dùng để thiết kế prompt.

Lượt đầu trả lời bằng văn xuôi trong first.json. Lượt sau đưa yêu cầu lên đầu và nhắc lại ở cuối. Lượt hai (run.py, second.json) có 60 triple, tất cả thiếu trường nguồn nên không tự gán lại. Lượt ba (grouped.py) dùng các bảng schema v1 và v1.1, nhóm cạnh dưới khóa ID nguồn. Cả hai script gọi API có phí. Chạy python3 score.py để chấm ngoại tuyến, cần requests. Không ghi vào registry.

So sánh đa tập (nguồn, chủ thể, quan hệ, đối tượng) với 187 cạnh dựng tay. Đổi biến hình phạt theo thứ tự trong khoản, thay node số bằng cận, thời gian bằng tháng, ghép concept mới theo kiểu và tên NFC không phân biệt hoa thường. Không chấm riêng role, context, polarity hay logic kết hợp các nhánh. Kết quả đo mức khớp với exp05, chưa được luật sư xác nhận.

## Kết quả lượt ba

Xem response.json (phản hồi), extracted.json (cạnh đã gắn nguồn), report.json (đối chiếu). 124,2 giây. Có 44/44 nguồn, 110 cạnh. Khớp 48/187 theo quy ước ban đầu. Sau khi xem đầu ra, bổ sung đổi ID cục bộ, ghép tịch thu theo nghĩa và rút khoảng tháng đóng về hai số. Không gộp hai hình phạt cấm bị tách. Khớp 81/187 (43,3%), gồm 42 THUOC và 39/145 cạnh còn lại. Đây là chấm bổ sung sau khi đã xem kết quả. Danh sách aligned_missing và aligned_extra cho biết sai khác sau khi căn chỉnh.

52 ID mới lẫn biến cục bộ và khái niệm. Có 15 nhóm trùng kiểu và tên, không thể gộp tự động vì có cả biến riêng của từng điều. N172.2-cond-c và N174.2-cond-d cùng là Tái phạm nguy hiểm. Không ID mới nào dùng chung qua hai điều. Chỉ C0011 xuất hiện ở cả hai. Sáu điểm bãi bỏ chỉ có cạnh cấu trúc. Thiếu cả 16 dẫn chiếu theo mẫu. Không nhập registry. Đề xuất sinh cấu trúc và dẫn chiếu bằng mã, trích theo khoản kèm điểm, kiểm tra và hợp nhất concept riêng.
