# Exp13 · Thử liên kết concept và đo lại truy xuất

Ngày 17/12/2026. Mẫu nội bộ. Tất cả nghĩa, quan hệ và cách diễn giải đều cần xác nhận. Không cập nhật registry chính thức.

## 1. Chọn ID

Khóa 48 ca tự thiết kế trước khi gọi Luna. Có 12 tên chuẩn, 12 biến thể, 8 trường hợp cùng tên khác phạm vi, 8 trường hợp thiếu ngữ cảnh hoặc nhiều nghĩa và 8 nghĩa ngoài danh sách. Danh sách thử gồm 42 mục truy xuất từ exp12 và hai ID phạt tiền từ exp04. Chính sách riêng cho BLHS và xử phạt hành chính đã có sẵn trong mã đối chứng. NEW chỉ nói về danh sách này. Một số mục exp12 gom nhiều cụm có liên quan nên không dùng chúng làm định nghĩa pháp lý.

| Cách chọn | Khớp / 48 | Gán sai ID |
|---|---:|---:|
| Khớp tên và quy tắc phạm vi | 31 | 0 |
| Luôn chọn embedding gần nhất | 28 | 20 |
| Tên và phạm vi, nếu thiếu dùng cosine ≥ 0,85 | 40 | 4 |
| Luna với top 5, lượt đầu | 36 | 0 |
| Luna sau gọi lại một lô | 47 | 0 |
| Tên và phạm vi trước, Luna cho ca còn lại | 47 | 0 |

Gán sai ID chỉ đếm khi đề xuất ID cụ thể sai. Lỗi NEW, AMBIGUOUS và phản hồi thiếu vẫn trừ điểm khớp. Ngưỡng 0,85 là đối chứng thăm dò sau khi xem điểm tương đồng. Top 5 chứa đủ ID đích của 32 ca có ID. Chạy embedding cục bộ theo exp03. Luna nhận danh sách ứng viên, không nhận đáp án. Lô 36–47 ban đầu trả lời bằng văn xuôi. Gọi lại có thêm chỉ thị định dạng. Ca 42 (đã được xóa án tích) nhãn NEW nhưng Luna đề nghị AMBIGUOUS. Các ca cùng tên lặp lại nên không coi tỷ lệ 47/48 là ước lượng tổng quát.

Xem [scores.json](scores.json), [predictions.json](predictions.json) và [decisions.json](decisions.json). Khi mô phỏng, khớp ID là đúng nếu chọn đúng mã tham chiếu. Trong hàng đợi thực tế của thử nghiệm, cả 32 đề xuất đều là REVIEW_EXISTING. Chưa có mục nào được cấp quyền LINK chính thức.

## 2. Kiểm tra gộp sai

Phép thử bổ sung dùng lại 42 cặp của exp03. Chỉ gửi hai tên, không có nguồn hoặc nhãn. So với 35 cặp KEEP_SEPARATE, Luna giữ riêng 31, yêu cầu rà 1 và gộp 3 (8,6%). Các cặp 3, 27 và 39 cần kiểm tra lại. 7 cặp REVIEW của exp03 không có đáp án đủ để chấm nên tách riêng. Không suy ra tỷ lệ gộp nhầm toàn kho từ bộ chuyên chọn cặp khó này. Xem [hard.json](hard.json) và [bảng gốc](../exp03/review42.csv).

## 3. Tạo lại liên kết và gợi ý truy xuất

Chạy trên 238 đơn vị chưa gắn nhãn bãi bỏ của 17 điều BLHS theo exp12. Giữ từ khóa gốc của 42 mục và 38 quan hệ thủ công. Code tìm khớp cụm từ trên toàn bộ phạm vi này, không dùng danh sách nguồn hay gợi ý thủ công để sinh liên kết. Luna đề xuất thêm cụm từ tại từng nguồn và cách nói phổ thông. Đối chiếu cụm nguồn, loại trùng và xung đột ID. Đây là phép thử riêng với việc chọn ID trên 48 ca. Chưa tạo ontology, danh sách concept hay quan hệ giữa concept từ đầu.

182 liên kết khớp chuỗi và 4 đề xuất mới từ Luna cho 186 cặp ID–nguồn. Tất cả 152 liên kết mẫu có mặt vì cùng dùng những cụm neo exp12. 34 liên kết dư có cả ca khớp chuỗi con trong phủ định. Có 82 gợi ý đầu vào, 75 gợi ý còn lại sau lọc. Một số gợi ý vô nghĩa hoặc quá rộng. [review.csv](review.csv) liệt kê 113 mục chờ duyệt. Đây là bảng sinh tự động, lưu quyết định duyệt ở tệp riêng. Dòng 1294 của BLHS chứa ba điểm ở Điều 175 khoản 2. [review-sources.json](review-sources.json) tách c, d, đ để rà soát. Giữ nguyên đầu vào cũ khi so sánh điểm.

## 4. Recall@5 trên cùng 56 câu exp12

| Cấu hình | 24 câu sở hữu | 22 câu phần chung | 10 câu tự tạo |
|---|---:|---:|---:|
| B, lớp 1 | 49,3% | 77,7% | 36,7% |
| D, chỉ khớp chuỗi và giữ quan hệ cũ | 59,7% | 82,2% | 50,0% |
| D, liên kết và gợi ý tự động | 61,8% | 82,2% | 65,0% |
| D, liên kết tự động và gợi ý thủ công | 66,0% | 82,2% | 90,0% |
| D, dựng tay exp12 | 66,0% | 82,2% | 95,0% |

Tính trung bình theo câu, giữ nguyên xếp hạng A–D, đối chiếu lại tất cả top 10 bản thủ công. So với bản tay trong nhóm sở hữu, bản tự động mất Điều 168 ở 7111 và Điều 174 ở 6503, thêm Điều 175 ở 11896 nhưng kích hoạt bởi gợi ý quá rộng (tổ chức). So với chỉ khớp chuỗi, thêm 4 liên kết Luna khi giữ cùng gợi ý tự động không cải thiện Recall@5 nhóm chính. Cần thử trên câu mới, có nhãn độc lập. Không dùng kết quả để kết luận pháp lý.

## Tái lập

Từ thư mục exp13, chạy python3 assess.py, python3 graph.py, python3 compare.py và python3 review.py theo thứ tự để chấm lại ngoại tuyến. Cần requests, openpyxl, các tệp exp03, exp04, exp12 và bảng câu hỏi gốc. Hash kiểm tra đầu vào, mã tạo ứng viên, prompt chính và đáp án trong lock.json. Phần kiểm tra bổ sung, trình đọc phản hồi và phép chấm không nằm trong khóa. Bộ đọc chấp nhận một khối JSON trong Markdown rồi bỏ giải thích bên ngoài.

Không chạy lại khâu tạo mẫu khi chấm. prepare.py tạo dữ liệu, neighbors.py dùng mô hình cục bộ, protocol.py tạo khóa. collect.py và extra.py gọi API có phí nếu thiếu tệp phản hồi. Lượt gọi lại dùng extra.retry cho probe3. Tổng 17 phản hồi báo 46.770 total_tokens, cache_creation_input_tokens được báo riêng. Không suy ra số tiền từ các bộ đếm của proxy.
