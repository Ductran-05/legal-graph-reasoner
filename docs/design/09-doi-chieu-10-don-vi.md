# Từ câu hỏi đến đồ thị luật — thử trên 10 đơn vị

Bản nháp 16/12/2026. Đối chiếu [mẫu 15 câu](08-mau-15-cau.md) với [BLHS, 135/VBHN-VPQH ngày 05/09/2025](../../experiments/exp01/src/blhs.txt). Số dòng tính theo LF, văn bản chuẩn hóa NFC. Giữ ký hiệu chú thích nguồn. Phần dẫn được chép kèm để đọc điểm trong ngữ cảnh. Mỗi mẫu chỉ kiểm tra một phần nội dung. Không dùng các đoạn trích để quyết định vụ việc hay chọn phiên bản luật theo ngày xảy ra sự việc. Mọi diễn giải pháp lý đều cần xác nhận.

**Đề xuất cho v1.** Lưu nguồn cho từng mệnh đề. Dùng quan hệ trực tiếp khi chỉ cần biết một khái niệm được nhắc ở đâu. Khi cần hỏi ai làm gì với vật nào, vào lúc nào, tạo một mẫu hành vi có biến cho người và vật. Dùng lại biến khi câu sau nói về cùng đối tượng. Chưa cần tạo node cho mọi danh từ.

## Đối chiếu theo từng đơn vị

Mỗi dòng dưới đây ghi mã mẫu, vị trí, dòng trong bảng câu hỏi và phép thử. Ký hiệu p, q chỉ người, x chỉ vật. Các ký hiệu này là biến cục bộ của mẫu luật. Không đồng nhất người trong hai quy định chỉ vì cùng dùng chữ p.

### M01 · Điều 173 khoản 1, phần mở đầu

Dòng câu hỏi 7, 31, 110. Trộm(p,x), tài sản của người khác(x), trị giá(x). Giữ cận dưới 2 triệu và cận trên mở 50 triệu của nhánh đầu. Nhánh dưới 2 triệu phải dẫn tới các điểm con. Không gán tổng cả chuỗi cho từng lần. Dòng 110 cần phân biệt người giữ và chủ sở hữu.

[BLHS dòng 1243](../../experiments/exp01/src/blhs.txt#L1243)

> 1.[94] Người nào trộm cắp tài sản của người khác trị giá từ 2.000.000 đồng đến dưới 50.000.000 đồng hoặc dưới 2.000.000 đồng nhưng thuộc một trong các trường hợp sau đây, thì bị phạt cải tạo không giam giữ đến 03 năm hoặc phạt tù từ 06 tháng đến 03 năm:

### M02 · Điều 178 khoản 1, phần mở đầu

Dòng câu hỏi 7. Tách hủy hoại và cố ý làm hư hỏng. Gắn trị giá với vật chịu tác động. Trong câu hỏi, két là vật bị phá, tiền và vàng là vật bị lấy. Không dùng số tiền trong két làm trị giá két. Tách ngưỡng tài sản khỏi mức phạt tiền.

[BLHS dòng 1314](../../experiments/exp01/src/blhs.txt#L1314)

> 1.[109] Người nào hủy hoại hoặc cố ý làm hư hỏng tài sản của người khác trị giá từ 2.000.000 đồng đến dưới 50.000.000 đồng hoặc dưới 2.000.000 đồng nhưng thuộc một trong các trường hợp sau đây, thì bị phạt tiền từ 10.000.000 đồng đến 50.000.000 đồng, phạt cải tạo không giam giữ đến 03 năm hoặc phạt tù từ 06 tháng đến 03 năm:

### M03 · Điều 175 khoản 1 điểm a

Dòng câu hỏi 6, 50. Nhận(p,x) rồi hành vi sau vẫn trỏ tới x. Tách các phương thức nhận, mốc đến hạn, khả năng trả và ý chí không trả. Dữ kiện được giao thu tiền chỉ là dấu hiệu truy xuất. Không tự điền hình thức hợp đồng hoặc ý chí.

[BLHS dòng 1288](../../experiments/exp01/src/blhs.txt#L1288)

> 1. Người nào thực hiện một trong các hành vi sau đây chiếm đoạt tài sản của người khác trị giá từ 4.000.000 đồng đến dưới 50.000.000 đồng hoặc dưới 4.000.000 đồng nhưng đã bị xử phạt vi phạm hành chính về hành vi chiếm đoạt tài sản hoặc đã bị kết án về tội này hoặc về một trong các tội quy định tại các điều 168, 169, 170, 171, 172, 173, 174 và 290 của Bộ luật này, chưa được xóa án tích mà còn vi phạm hoặc tài sản là phương tiện kiếm sống chính của người bị hại và gia đình họ, thì bị phạt cải tạo không giam giữ đến 03 năm hoặc phạt tù từ 06 tháng đến 03 năm:

[BLHS dòng 1289](../../experiments/exp01/src/blhs.txt#L1289)

> a) Vay, mượn, thuê tài sản của người khác hoặc nhận được tài sản của người khác bằng hình thức hợp đồng rồi dùng thủ đoạn gian dối hoặc bỏ trốn để chiếm đoạt tài sản đó hoặc đến thời hạn trả lại tài sản mặc dù có điều kiện, khả năng nhưng cố tình không trả;

### M04 · Điều 175 khoản 1 điểm b

Dòng câu hỏi 6, 50. Nhận(p,x), sử dụng(p,x), mục đích, mất khả năng trả và quan hệ nguyên nhân. Truy vấn ngược phải trả điểm b cho quan hệ nguyên nhân này. Không chuyển điều kiện có khả năng trả của điểm a sang b.

[BLHS dòng 1288](../../experiments/exp01/src/blhs.txt#L1288)

> 1. Người nào thực hiện một trong các hành vi sau đây chiếm đoạt tài sản của người khác trị giá từ 4.000.000 đồng đến dưới 50.000.000 đồng hoặc dưới 4.000.000 đồng nhưng đã bị xử phạt vi phạm hành chính về hành vi chiếm đoạt tài sản hoặc đã bị kết án về tội này hoặc về một trong các tội quy định tại các điều 168, 169, 170, 171, 172, 173, 174 và 290 của Bộ luật này, chưa được xóa án tích mà còn vi phạm hoặc tài sản là phương tiện kiếm sống chính của người bị hại và gia đình họ, thì bị phạt cải tạo không giam giữ đến 03 năm hoặc phạt tù từ 06 tháng đến 03 năm:

[BLHS dòng 1290](../../experiments/exp01/src/blhs.txt#L1290)

> b) Vay, mượn, thuê tài sản của người khác hoặc nhận được tài sản của người khác bằng hình thức hợp đồng và đã sử dụng tài sản đó vào mục đích bất hợp pháp dẫn đến không có khả năng trả lại tài sản.

### M05 · Điều 323 khoản 1

Dòng câu hỏi 47, 143, 223. Phân biệt p đang được hỏi và q trong sự việc tạo nguồn gốc tài sản x. Gắn nhận thức của p với nguồn gốc x và mốc cần xét. Giữ phủ định về hứa hẹn trước. Dòng 143 không chuyển tuổi người bán sang người mua. Dòng 223 không lấy hiểu biết về sau gán cho lúc mua.

[BLHS dòng 3748](../../experiments/exp01/src/blhs.txt#L3748)

> 1. Người nào không hứa hẹn trước mà chứa chấp, tiêu thụ tài sản biết rõ là do người khác phạm tội mà có, thì bị phạt tiền từ 10.000.000 đồng đến 100.000.000 đồng, phạt cải tạo không giam giữ đến 03 năm hoặc phạt tù từ 06 tháng đến 03 năm.

### M06 · Điều 51 khoản 1 điểm n

Dòng câu hỏi 161, đối chứng. Mang thai(p) với p ở vai người phạm tội. Tìm theo concept mang thai có thể trả điểm này. Khi hỏi riêng ai là người mang thai ở dòng 161, vai trong câu hỏi không khớp mẫu này.

[BLHS dòng 282](../../experiments/exp01/src/blhs.txt#L282)

> 1. Các tình tiết sau đây là tình tiết giảm nhẹ trách nhiệm hình sự:

[BLHS dòng 295](../../experiments/exp01/src/blhs.txt#L295)

> n) Người phạm tội là phụ nữ có thai;

### M07 · Điều 52 khoản 1 điểm i

Dòng câu hỏi 161. Mang thai(q) với q ở vai người bị tác động. Giữ riêng các lựa chọn về độ tuổi. Dòng 161 khớp vai q. Kết quả này chỉ dùng xếp hạng, chưa kết luận về tăng nặng.

[BLHS dòng 308](../../experiments/exp01/src/blhs.txt#L308)

> 1. Chỉ các tình tiết sau đây mới là tình tiết tăng nặng trách nhiệm hình sự:

[BLHS dòng 317](../../experiments/exp01/src/blhs.txt#L317)

> i) Phạm tội đối với người dưới 16 tuổi, phụ nữ có thai hoặc[19] người đủ 70 tuổi trở lên;

### M08 · Điều 52 khoản 1 điểm b

Dòng câu hỏi 14. Tính chất chuyên nghiệp là khái niệm người dùng hỏi. Phải truy xuất được điểm b mà không thêm giá trị đúng vào phiếu. Điểm này không tự cung cấp tiêu chí đầy đủ để tính khái niệm.

[BLHS dòng 308](../../experiments/exp01/src/blhs.txt#L308)

> 1. Chỉ các tình tiết sau đây mới là tình tiết tăng nặng trách nhiệm hình sự:

[BLHS dòng 310](../../experiments/exp01/src/blhs.txt#L310)

> b) Phạm tội có tính chất chuyên nghiệp;

### M09 · Điều 52 khoản 1 điểm g

Dòng câu hỏi 14, 31. Giữ số đếm, đơn vị đếm và toán tử ≥ 2 riêng với tính chất ở mẫu 08. Không đồng nhất số lượt vào cửa hàng với số lần phạm tội. Không tự suy ra tính chuyên nghiệp.

[BLHS dòng 308](../../experiments/exp01/src/blhs.txt#L308)

> 1. Chỉ các tình tiết sau đây mới là tình tiết tăng nặng trách nhiệm hình sự:

[BLHS dòng 315](../../experiments/exp01/src/blhs.txt#L315)

> g) Phạm tội 02 lần trở lên;

### M10 · Điều 70 khoản 2 điểm b

Dòng câu hỏi 98. Phân biệt thời lượng hình phạt, mốc bắt đầu, khoảng theo dõi, nghĩa vụ khác và sự kiện mới. Không dùng một cờ hoàn thành chung. Riêng đoạn này chưa xác định cách phân loại án phí hay thủ tục nộp. Giữ nguyên từ lặp trong nguồn.

[BLHS dòng 438](../../experiments/exp01/src/blhs.txt#L438)

> 2. Người bị kết án đương nhiên được xóa án tích, nếu từ khi chấp hành xong hình phạt chính hoặc hết thời gian thử thách án treo, người đó đã chấp hành xong hình phạt bổ sung, các quyết định khác của bản án và không thực hiện hành vi phạm tội mới trong thời hạn sau đây:

[BLHS dòng 440](../../experiments/exp01/src/blhs.txt#L440)

> b) 02 năm trong trong trường hợp bị phạt tù đến 05 năm;

## Thử ghép hai thuộc tính

Dữ liệu gán tay theo dạng nguồn:khóa:giá_trị. B0 gắn hai thuộc tính vào cùng concept và ghép theo nguồn. B1 thêm mã nhóm. D tạo node cho từng nhóm. Hai cách sau có cùng thông tin nhóm, mỗi nhóm trong phép thử được xác định bằng nguồn và khóa. Dòng 7, 223, 98 và [Z](07-cq-ontology-v1.md) là phía câu hỏi. Các cặp M là phía luật, số đầu là mã mẫu.

| Ca | Cặp mong đợi | Số cặp thừa B0 / B1 / D |
|---|---|---|
| Dòng 7 | `7:phá:két 7:lấy:vàng 7:lấy:tiền` | 3 / 0 / 0 |
| M03–04 | `03:a:có_khả_năng_trả 04:b:mất_khả_năng_trả` | 0 / 0 / 0 |
| Dòng 223 | `223:mua:chưa_biết 223:sau:biết` | 2 / 0 / 0 |
| M06–07 | `06:51:chủ_thể 07:52:bị_hại` | 0 / 0 / 0 |
| M08–09 | `08:b:chuyên_nghiệp 09:g:số_lần` | 0 / 0 / 0 |
| Dòng 98 | `98:phạt_tù:2_năm 98:đã_qua:5_năm` | 2 / 0 / 0 |
| Z, CQ03 | `Z:Bình:10 Z:Chi:20` | 2 / 0 / 0 |

Dòng 7 có ba cặp thừa khi ghép qua concept chung gồm phá vàng, phá tiền và lấy két. Nếu B lưu trực tiếp cạnh từ hành vi tới vật thì riêng ca này cũng giải được. Ca Z có hai lần mua cùng loại, cần giữ cặp người bán và giá.

**Giới hạn.** Đây là kiểm tra mất thông tin khi ghép thuộc tính. Không chạy LLM hay rule. Khi đã cho sẵn nhóm đúng, B1 và D cho kết quả như nhau theo cách xây dựng. Chưa đo khả năng tự nhận diện nhóm, chi phí hay độ chính xác truy xuất. Các mẫu phía luật trong bảng đều phân biệt được bằng nguồn. Chưa đủ bằng chứng để buộc dùng D cho mọi đơn vị luật.

## Kiểm tra tiếp trước khi chốt N1–N2

Ở M04 thử nhận(p,x) rồi sử dụng(p,x). Đổi vật ở sự kiện sau thành y. Khi x và y khác nhau, lớp 3 phải phát hiện sai liên kết biến. Nếu chưa biết hai vật có cùng định danh, trả chưa rõ. Lớp 2 vẫn giữ đơn vị ứng viên. So chi phí truy vết với mã nhóm và node sự kiện trên một khoản mới.
