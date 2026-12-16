# Ontology v1 — 15 câu hỏi thực tế

Bản nháp 2026-12-16. Nguồn là Agent-Graph-Rag/data/raw/questions.xlsx, cột E và F. Mã là qa_number ở cột A. Chọn có chủ đích qua tiêu đề rồi đọc toàn bộ câu hỏi. Ưu tiên tài sản, tình tiết và án tích. Giữ một số ca ngoài phạm vi để thử khả năng phân biệt vai trò. Mẫu dùng để thiết kế, không đo tần suất trên 231 câu. Đáp án mong đợi dưới đây phản ánh lời người hỏi, chưa xác minh sự việc hay kết luận pháp lý.

## Mỗi câu kiểm tra điều gì?

| Dòng / mã | Câu hỏi kiểm thử | Kết quả cần giữ được |
|---|---|---|
| 6 / 12856 | Ai giữ lại tiền gì? | Nhân viên giữ 10 triệu từ tiền bán điện thoại của cửa hàng hộ kinh doanh. Điện thoại không phải thứ được kể là bị giữ lại. |
| 7 / 12853 | Hành vi nào tác động lên vật nào? | Phá két, lấy vàng và tiền. Hơn 500 triệu là tiền được lấy, chưa biết thiệt hại của két. |
| 14 / 12363 | Người hỏi khẳng định hay hỏi về tính chuyên nghiệp? | Chỉ nêu nhiều lần trong một tháng. Tính chuyên nghiệp là điều cần đánh giá, số lần chính xác chưa rõ. |
| 26 / 12279 | 20 triệu là giá gì? | Tiền bán xe, dùng chữa bệnh cho con. Chưa có giá định giá xe. Hoàn cảnh do ai gây ra là vấn đề cần xét. |
| 31 / 12167 | Mỗi lần và cả chuỗi có giá trị bao nhiêu? | Mỗi lần dưới 2 triệu, tổng hơn 5 triệu. Chưa rõ số lần chính xác. Không tự tạo từng lần hoặc suy ra quy tắc cộng. |
| 47 / 12088 | Người thu mua đã mua phải đồ bị trộm chưa? | Đây là giả định. Người hỏi nói không rõ nguồn gốc hàng. Không ghi nhận một giao dịch đồ bị trộm đã xảy ra. |
| 50 / 12077 | Ai giao trách nhiệm quản lý tiền cho ai? | Công ty giao người giao hàng thu, quản lý và nộp tiền. Khoảng 10 triệu là số ước lượng. |
| 98 / 9906 | Đã hoàn thành việc nào, còn thiếu việc nào? | Theo lời kể, đã chấp hành xong hình phạt nhưng chưa nộp án phí. Nộp bây giờ là giả định. Tách câu hỏi về trạng thái, thời hạn và thủ tục. |
| 110 / 7881 | Ai sở hữu, ai giữ xe ngay trước khi lấy lại? | Người hỏi nói xe thuộc mình, A giữ xe theo giao dịch cầm cố. Việc tháo phụ tùng mới được thông báo. |
| 116 / 7108 | Địa điểm có nhất quán không? | Văn bản nhắc cả cửa hàng và ngân hàng. Giữ hai đoạn làm căn cứ, đánh dấu cần làm rõ địa điểm. |
| 143 / 6513 | Tuổi và số tiền thuộc ai, việc nào? | Người bán điện thoại 13 tuổi. Người hỏi là người mua. 10 triệu là giá bán. Người báo công an là chủ điện thoại theo lời kể. |
| 150 / 6213 | Ai làm gì sau khi bị bắt? | Người hỏi hoàn trả tiền sau khi bị bắt. Người bị hại rút đơn. Chưa có thứ tự chính xác giữa hoàn trả và rút đơn. |
| 161 / 6391 | Trạng thái mang thai và tỷ lệ thương tích thuộc ai? | Cả hai thuộc người bị thương. Tách ngày tai nạn khỏi ngày khởi tố. |
| 186 / 5415 | Đâu là nơi xảy ra sự việc và đâu là nơi cần xét hệ quả? | Sự việc ở Mỹ, người hỏi có quốc tịch Việt Nam và đã về Việt Nam. Tình trạng án tích là câu hỏi mở. |
| 223 / 464 | Người mua biết nguồn gốc xe lúc nào? | Theo lời kể, khi mua chưa biết, về sau mới biết. Không gán hiểu biết về sau cho thời điểm mua. |

## Sáu CQ tổng quát rút ra từ mẫu

| ID | Truy vấn cần hỗ trợ | Dòng kiểm tra | Nơi xử lý chính |
|---|---|---|---|
| CQ09 | Ai giữ vai trò gì với vật nào trong từng việc? | 6, 7, 50, 110, 143, 161 | Lớp 2 định nghĩa vai trò. Phiếu gắn người và vật cụ thể. |
| CQ10 | Con số đo cái gì, chính xác hay ước lượng, từng lần hay tổng? | 7, 26, 31, 50, 143 | Phiếu lưu đối tượng, phạm vi và toán tử. Lớp 3 so sánh. |
| CQ11 | Trạng thái nào đúng tại thời điểm đang xét? | 98, 110, 150, 223 | Phiếu lưu mốc và thứ tự đã biết. Lớp 3 chọn mốc cần kiểm tra. |
| CQ12 | Đâu là điều được kể, giả định, dự định hoặc điều đang hỏi? | 14, 47, 98, 110, 186 | Phiếu phân biệt dữ kiện với mục tiêu truy vấn. |
| CQ13 | Những mô tả nào mâu thuẫn và căn cứ nằm ở đâu? | 116 | Phiếu giữ đoạn nguồn, chưa chọn một địa điểm. |
| CQ14 | Một câu hỏi có cần tìm nhiều nhóm quy định không? | 7, 98, 150, 186, 223 | Tách ý định, truy xuất từng nhóm và gắn kết quả về đúng yêu cầu. |

## Thử trước khi chốt schema

Dùng dòng 7, 31, 143, 223. Với mỗi dòng, biểu diễn cùng dữ kiện bằng B có nguồn và mã nhóm, rồi D có node sự kiện. Che câu gốc, yêu cầu người đọc trả lời các CQ tương ứng. Ghi mọi giá trị bị đổi vai, gán nhầm thời điểm hoặc bị suy diễn. Nếu cả hai đạt, so số thao tác và khả năng truy vết.

Các câu này kiểm tra phía tình huống. Để kiểm tra đồ thị luật, cần dựng riêng các đơn vị nguồn đã đối chiếu rồi chạy [CQ01–04](07-cq-ontology-v1.md). Chưa thể suy ra D tốt hơn B chỉ từ 15 câu. Vòng sau chọn 5–10 câu chưa dùng, ưu tiên phủ định, ngoại lệ và nhiều chủ thể. Mỗi khi có lỗi mới, ghi CQ và phản ví dụ trước khi thêm kiểu hoặc cạnh.
