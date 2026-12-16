# exp10 · Chọn trường trích xuất theo chức năng

Ngày 17/12/2026. Thử nghiệm trên dữ liệu dự án. Nhãn và diễn giải ngữ nghĩa cần xác nhận. Chưa sửa ontology hay registry. N3 vẫn mở vì đây là danh sách ứng viên.

## Phạm vi

survey.py đọc lại 10 DOCX qua textutil, chuẩn hóa NFC và kết hợp chỉ mục của [khảo sát trước](../../docs/design/11-khao-sat-10-van-ban.md). roles.csv lưu nhãn cho 12.322 mốc điều, khoản, điểm. Có 6.639 mốc nhiều nhãn, 3.491 mốc không có dấu hiệu nhận biết và 2.192 mốc một nhãn. Nhãn cũ có thể bao gồm nội dung con. Quy tắc bổ sung dùng dòng đầu và phần dẫn cha. Đây là gợi ý chọn trường, chưa đo độ đúng phân loại. Không dùng nhãn trống để loại nguồn.

schema.json liệt kê 16 vai trò và trường yêu cầu. Một dòng nhận hợp các trường theo vai trò. Nguyên tắc, dẫn chiếu, điều kiện và các vai trò khác có thể cùng xuất hiện. Ví dụ chỉ để minh họa. Chưa triển khai sinh cạnh cho mọi trường.

| Vai trò | Xử lý trong bản thử |
|---|---|
| Định nghĩa | Tách thuật ngữ và lưu nội dung tại nguồn, nối DEFINED_IN |
| Liệt kê | Tách tên danh mục từ phần dẫn, nối MEMBER_OF và giữ điều kiện trên lần xuất hiện |
| Nguyên tắc | MENTIONS cho nhóm chủ thể và loại hình phạt do Luna nhận diện |
| Ngoại lệ, dẫn chiếu | Tách đích bằng mẫu ngôn ngữ, giữ context cho nguồn ngoại lệ, không thực thi logic |
| Hành vi và chế tài | Tái sử dụng trường hành vi, chủ thể, khoảng tiền và hình phạt exp09. Kết hợp trường trạng thái lỗi mới |
| Quyền, điều kiện | Thử HAS_RIGHT với chủ thể ở phần dẫn và REQUIRES cho điểm điều kiện |
| Phân loại, nghĩa vụ, thẩm quyền, thủ tục, thời hạn, phạm vi, ví dụ | Có trường dự kiến nhưng chưa đánh giá đầy đủ và chưa có bộ dựng riêng |

## Cách chạy

- python3 survey.py tạo lại chỉ mục và mẫu trên máy có textutil.
- python3 collect.py gọi GPT-6 Luna qua cấu hình .env cho lô chưa lưu. Có phí, cần requests. Chỉ 26 đơn vị kèm phần dẫn được đưa vào lô, không gửi toàn bộ kho luật.
- python3 build.py && python3 evaluate.py chạy ngoại tuyến từ raw/ và các trường exp09 có sẵn. build.py không đọc đáp án. graph.json chỉ chứa các cạnh thử nghiệm, không thay thế đồ thị lớp 1. Xem issues để biết trường bị bỏ vì không nằm trong schema của dòng hoặc không khớp nguyên văn.
- sample.json chứa văn bản, số dòng và ID nguồn. D1 đến D10 tương ứng một mẫu đã khảo sát mỗi tệp. Các mã còn lại thuộc BLHS. Cặp doc và unit xác định nguồn thực. Tên đích dẫn chiếu cần được phân giải theo văn bản trước khi nhập kho.

## Kết quả đối chiếu

| Nhóm | exp09 | exp10 bỏ trường Luna mới | exp10 đủ trường |
|---|---:|---:|---:|
| Định nghĩa | 0/1 | 1/1 | 1/1 |
| Liệt kê | 0/6 | 6/6 | 6/6 |
| Nguyên tắc | 0/5 | 0/5 | 5/5 |
| Dẫn chiếu và ngoại lệ | 1/7 | 5/7 | 7/7 |
| Tội và hình phạt | 18/20 | 20/20 | 20/20 |
| Tổng | 19/39 | 32/39 | 39/39 |

Chạy python3 build.py --without-new-llm && python3 evaluate.py --without-new-llm để tái tạo nhóm đối chứng. Vẫn dùng trường đã có từ exp09. Cả hai lần đều đọc tệp raw để kiểm tra định dạng. Kết quả mới thêm 5 cạnh MENTIONS và 2 REQUIRES trong bộ tiêu chí. Gợi ý ưu tiên gọi model cho chủ thể, nhóm và ngoại lệ khi code đã xử lý được mẫu cố định.

58 cạnh và 33 ID khái niệm trong bản đầy đủ. Cùng C0001 thuộc hai danh mục ở Điều 33 BLHS, điều kiện chỉ gắn với 33.2.c. Mục cùng tên ở NĐ 282 dùng C0015. Mỗi mẫu D1–D10 có loại quan hệ dự kiến ở cả hai lượt. Đây là kiểm tra hiện diện, không đánh giá tất cả đích hay cạnh thừa.

Đây là mẫu đã biết, có chỉnh quy tắc sau khi xem dữ liệu, bao gồm lọc cụm gán sai nhóm hình phạt. Điểm không đo độ chính xác toàn kho. Chưa dựng đủ các mệnh đề Điều 19 và chưa đánh giá suy luận ngoại lệ. Cần thử mù trên mẫu khác và kiểm tra cả cạnh thừa trước khi nhập kho.

10 lượt API báo tổng 36.782 token theo total_tokens. Hai lô trả rỗng do giới hạn đầu ra, lưu trong failed/. Sau khi chia nhỏ, 19.1 vẫn trả văn xuôi trong raw/6.json. Cạnh dẫn chiếu tại đây do code trích từ nguyên văn. Không coi nội dung tự giới thiệu của model là xác thực nhà cung cấp. Sáu mục issues trong graph.json gồm lỗi định dạng, thiếu trường và dữ liệu bị lọc.
