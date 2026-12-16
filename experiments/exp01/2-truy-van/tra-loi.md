# Trả lời exp01 (agent truy vấn)

Ngày: 2026-12-15. Mọi kết luận do agent tự suy ra từ đồ thị, **chưa có luật sư xác nhận – cần xác nhận**. Trích dẫn lấy nguyên văn từ trường `nguyen_van` của node (`tra.py xem`).

## Q01 — trả lời được

**Câu hỏi:** Con mình bị Tòa án tuyên xử hình phạt tù 3 tháng 10 ngày, tương đương với 3 tháng 10 ngày tạm giam và được thả tự do tại tòa. Vậy trong thời gian bao lâu thì con mình được xóa án tích?

**Kết luận:** Nếu tội của con không thuộc Chương XIII, XXVI BLHS: đương nhiên được xóa án tích sau 02 năm kể từ khi chấp hành xong hình phạt chính (ở đây là ngày được thả tại tòa), với điều kiện đã chấp hành xong hình phạt bổ sung, các quyết định khác của bản án và không phạm tội mới. Nếu thuộc Chương XIII, XXVI: 03 năm và do Tòa án quyết định. Cần xác nhận.

**Căn cứ:**

- *BLHS, Điều 73, khoản 1* (`BLHS.73.k1`): «Thời hạn để xóa án tích quy định tại Điều 70 và Điều 71 của Bộ luật này căn cứ vào hình phạt chính đã tuyên.»
- *BLHS, Điều 70, khoản 1* (`BLHS.70.k1`): «Đương nhiên được xóa án tích được áp dụng đối với người bị kết án không phải về các tội quy định tại Chương XIII và Chương XXVI của Bộ luật này khi họ đã chấp hành xong hình phạt chính …»
- *BLHS, Điều 70, khoản 2* (`BLHS.70.k2`): «Người bị kết án đương nhiên được xóa án tích, nếu từ khi chấp hành xong hình phạt chính hoặc hết thời gian thử thách án treo, người đó đã chấp hành xong hình phạt bổ sung, các quyết định khác của bản án và không thực hiện hành vi phạm tội mới trong thời hạn sau đây:»
- *BLHS, Điều 70, khoản 2, điểm b* (`BLHS.70.k2.b`): «02 năm trong trong trường hợp bị phạt tù đến 05 năm;»
- *BLHS, Điều 71, khoản 1* (`BLHS.71.k1`): «Xóa án tích theo quyết định của Tòa án được áp dụng đối với người bị kết án về một trong các tội quy định tại Chương XIII và Chương XXVI của Bộ luật này. …»
- *BLHS, Điều 71, khoản 2, điểm b* (`BLHS.71.k2.b`): «03 năm trong trường hợp bị phạt tù đến 05 năm;»
- *BLHS, Điều 69, khoản 2* (`BLHS.69.k2`): «Người bị kết án do lỗi vô ý về tội phạm ít nghiêm trọng, tội phạm nghiêm trọng và người được miễn hình phạt không bị coi là có án tích.»
- *BLHS, Điều 70, khoản 4* (`BLHS.70.k4`): «Cơ quan quản lý cơ sở dữ liệu lý lịch tư pháp có trách nhiệm cập nhật thông tin về tình hình án tích của người bị kết án và khi có yêu cầu thì cấp phiếu lý lịch tư pháp xác nhận không có án tích, nếu có đủ điều kiện quy định tại khoản 2 hoặc khoản 3 Điều này.»

**Phân tích (các khẳng định):**

- [su_kien] Con bị tuyên phạt tù 3 tháng 10 ngày, bằng đúng thời gian đã bị tạm giam, và được thả tự do tại tòa. Câu hỏi không nêu tội danh, lỗi, hình phạt bổ sung.
- [nhan_dinh] Mốc 'chấp hành xong hình phạt chính' được coi là ngày tuyên án (thả tại tòa), vì thời gian tạm giam đã bằng mức tù. Quy định về trừ thời gian tạm giam vào thời hạn tù không có trong đồ thị, nên đây là nhận định, cần xác nhận.
- [phap_ly] Thời hạn xóa án tích tính theo hình phạt chính đã tuyên (tù 3 tháng 10 ngày), không theo thời gian thực tế bị giam. — căn cứ: BLHS.73.k1
- [phap_ly] Nếu tội không thuộc Chương XIII, XXVI thì áp dụng đương nhiên xóa án tích (Điều 70). chay.py: BLHS.70.k1 CHƯA RÕ vì không biết tội nào. — căn cứ: BLHS.70.k1
- [phap_ly] Thời hạn là 02 năm vì bị phạt tù đến 05 năm (chay.py: BLHS.70.k2.b ĐÚNG, 3,33 tháng ≤ 60 tháng). Trong 02 năm đó phải đã chấp hành xong hình phạt bổ sung, các quyết định khác của bản án và không phạm tội mới. — căn cứ: BLHS.70.k2, BLHS.70.k2.b
- [phap_ly] Nếu tội thuộc Chương XIII hoặc XXVI thì do Tòa án quyết định xóa án tích, thời hạn 03 năm (chay.py: BLHS.71.k2.b ĐÚNG). — căn cứ: BLHS.71.k1, BLHS.71.k2.b
- [phap_ly] Nếu con bị kết án do lỗi vô ý về tội ít nghiêm trọng hoặc nghiêm trọng (hoặc được miễn hình phạt) thì không bị coi là có án tích (chay.py: BLHS.69.k2 CHƯA RÕ vì thiếu lỗi và loại tội). — căn cứ: BLHS.69.k2
- [phap_ly] Khi đủ điều kiện, cơ quan quản lý cơ sở dữ liệu lý lịch tư pháp cập nhật và cấp phiếu lý lịch tư pháp xác nhận không có án tích khi có yêu cầu. — căn cứ: BLHS.70.k4
- [nhan_dinh] Kết luận: trong trường hợp thường gặp (tội cố ý, không thuộc Chương XIII/XXVI, không có hình phạt bổ sung còn dở dang), con đương nhiên được xóa án tích khi tròn 02 năm kể từ ngày được thả tại tòa mà không phạm tội mới (chay.py thăm dò: 0 tháng → chưa đủ; 25 tháng → đã đủ, kèm 'cần xác nhận' về hình phạt bổ sung). Cần xác nhận. — căn cứ: BLHS.70.k2.b

**Chuỗi lập luận (tóm tắt từ `chuoi/Q01.txt`):** chay.py chạy trên một bản ghi SK:da_bi_ket_an (tù 3,33 tháng, không ghi tội). BLHS.70.k2.b ĐÚNG (tù ≤ 60 tháng) nên thời hạn 02 năm; BLHS.71.k2.b cũng ĐÚNG (03 năm) nhưng chỉ áp dụng nếu 71.k1 đúng; 70.k1/71.k1 CHƯA RÕ do thiếu tội. Hàm chua_xoa_an_tich (qua BLHS.70.k3): 0 tháng → 'chưa đủ thời hạn … 2 năm (BLHS.70.k2.b)'; 25 tháng → 'đã đủ thời hạn … (giả định đã chấp hành xong hình phạt bổ sung … cần xác nhận)'. Lưu ý: hàm mặc định dùng Điều 70 khi bản ghi không có tội, không báo CHƯA RÕ (xem nhận xét hệ thống).

**Chưa rõ / cần hỏi lại:**

- Tội danh cụ thể (để biết có thuộc Chương XIII, XXVI hay không)
- Lỗi cố ý hay vô ý; loại tội (Điều 69 khoản 2)
- Có hình phạt bổ sung, án phí, bồi thường hoặc quyết định khác của bản án chưa thi hành xong không
- Ngày tuyên án/thả tại tòa

**Ngoài đồ thị:** quy định trừ thời gian tạm giữ, tạm giam vào thời hạn chấp hành hình phạt tù; Quy định trừ thời gian tạm giam vào thời hạn tù (không có node, không được dẫn chiếu).

## Q02 — một phần

**Câu hỏi:** 1 người chưa có tiền án tiền sự, thấy hàng xóm vừa mua về mấy cây vàng nên lên kế hoạch để ăn trộm, nhưng trộm xong ms biết được đây là vàng giả và giá trị chưa tới 1 triệu đồng. Sau bị bắt, thì có phải đi tù ko ạ? hay bị phạt hành chính thôi ạ

**Kết luận:** Theo đồ thị: trộm tài sản trị giá dưới 1 triệu, chưa có tiền án, tiền sự, không thuộc các điểm a–đ khoản 1 Điều 173 thì chưa đủ dấu hiệu tội trộm cắp tài sản theo khoản 1 (chay.py: 173.k1 SAI), nên nhiều khả năng không bị truy cứu trách nhiệm hình sự, không đi tù về tội này. Việc 'định trộm vàng thật' có làm thay đổi kết luận không, và mức phạt hành chính, là ngoài đồ thị. Cần xác nhận.

**Căn cứ:**

- *BLHS, Điều 173, khoản 1* (`BLHS.173.k1`): «Người nào trộm cắp tài sản của người khác trị giá từ 2.000.000 đồng đến dưới 50.000.000 đồng hoặc dưới 2.000.000 đồng nhưng thuộc một trong các trường hợp sau đây …»
- *BLHS, Điều 173, khoản 1, điểm a* (`BLHS.173.k1.a`): «Đã bị xử phạt vi phạm hành chính về hành vi chiếm đoạt tài sản mà còn vi phạm;»
- *BLHS, Điều 173, khoản 1, điểm b* (`BLHS.173.k1.b`): «Đã bị kết án về tội này …»
- *BLHS, Điều 173, khoản 1, điểm c* (`BLHS.173.k1.c`): «Gây ảnh hưởng xấu đến an ninh, trật tự, an toàn xã hội;»
- *BLHS, Điều 15, đoạn 1* (`BLHS.15.p1`): «Phạm tội chưa đạt là cố ý thực hiện tội phạm nhưng không thực hiện được đến cùng vì những nguyên nhân ngoài ý muốn của người phạm tội.»

**Phân tích (các khẳng định):**

- [su_kien] Người hỏi chưa có tiền án, tiền sự; lên kế hoạch trộm vàng của hàng xóm; tài sản lấy được là vàng giả, trị giá chưa tới 1 triệu đồng.
- [phap_ly] Khoản 1 Điều 173 đòi trị giá từ 2.000.000 đồng, hoặc dưới 2.000.000 đồng nhưng thuộc một trong các điểm a–đ. chay.py: nhánh trị giá 2–50 triệu SAI, nhánh 'dưới 2.000.000' ĐÚNG nhưng các điểm a–đ đều SAI → BLHS.173.k1 SAI. — căn cứ: BLHS.173.k1
- [phap_ly] Chưa có tiền sự, tiền án nên điểm a và b khoản 1 Điều 173 SAI (phiếu ghi danh sách rỗng). — căn cứ: BLHS.173.k1.a, BLHS.173.k1.b
- [nhan_dinh] Điểm c ('gây ảnh hưởng xấu đến an ninh, trật tự, an toàn xã hội') là định tính; tôi nhận định là SAI vì câu hỏi chỉ mô tả một vụ trộm lén trong nhà hàng xóm, không có hậu quả gì về trật tự xã hội. Điểm d, đ (phương tiện kiếm sống chính, di vật cổ vật) nhận định SAI vì là vàng giả. Cần xác nhận. — căn cứ: BLHS.173.k1.c
- [nhan_dinh] Các khung 2–4 của Điều 173 chay.py ra CHƯA RÕ chỉ vì phiếu để trống các tình tiết câu hỏi không nhắc tới (có tổ chức, thủ đoạn xảo quyệt, hành hung để tẩu thoát, lợi dụng thiên tai…); không có dấu hiệu nào trong câu hỏi.
- [nhan_dinh] Kết luận theo đồ thị: hành vi chưa đủ dấu hiệu của khoản 1 Điều 173, nên theo đồ thị không có căn cứ để phạt tù về tội trộm cắp tài sản. Cần xác nhận. — căn cứ: BLHS.173.k1
- [nhan_dinh] Người hỏi cố ý trộm 'mấy cây vàng' (thật) nhưng thực tế lấy được vàng giả. Đồ thị không có quy định nào về trường hợp nhầm đối tượng hay cách xác định trị giá theo ý định. Điều 15 chỉ định nghĩa phạm tội chưa đạt; có áp dụng cho trường hợp này (tính theo trị giá vàng thật định lấy) hay không thì đồ thị không trả lời được, và trị giá 'mấy cây vàng' cũng không có. Cần xác nhận. — căn cứ: BLHS.15.p1

**Chuỗi lập luận (tóm tắt từ `chuoi/Q02.txt`):** chay.py --toi BLHS.173 (phiếu Q02): cấu thành cơ bản ĐÚNG; khoản 1 SAI (999.999 đồng < 2 triệu, a SAI 0 bản ghi VPHC, b SAI 0 bản ghi kết án, c SAI theo nhận định của tôi ghi trong danh_gia, d và đ SAI theo phiếu); khoản 2–4 CHƯA RÕ vì các tình tiết không được nêu. Kết luận của bộ chạy: 'Phạm tội: CHƯA RÕ; không có khung nào ĐÚNG'. Tôi đọc kết quả này là: với sự kiện câu hỏi nêu, không có khung nào đúng.

**Chưa rõ / cần hỏi lại:**

- Trị giá chính xác tài sản bị lấy (kết luận định giá)
- Trị giá vàng thật dự định lấy, nếu cơ quan tiến hành tố tụng xét theo ý định
- Có gây ảnh hưởng xấu đến an ninh, trật tự không
- Tuổi, ngày thực hiện

**Ngoài đồ thị:** quy định xử phạt vi phạm hành chính về hành vi trộm cắp (mức phạt hành chính); hướng dẫn về sai lầm đối tượng / xác định trị giá tài sản khi định trộm tài sản có giá trị lớn hơn; Nghị định xử phạt vi phạm hành chính (không được dẫn chiếu trong đồ thị). Quy định/hướng dẫn về sai lầm đối tượng.

## Q03 — một phần

**Câu hỏi:** Em có ý định trộm tài sản của nhà hàng xóm trong xóm. E có vào nhà để tìm tài sản nhưng chưa lấy được tài sản nào thì nghe thấy tiếng động và lo sợ bị phát hiện nên bỏ đi. Tuy nhiên, con gái nhà đó tình cờ thấy em ở gần nhà và thấy nhà bị lục lội nên đòi báo công an em thì em có bị kết tội hay không ạ?

**Kết luận:** Phụ thuộc vào việc dừng lại vì 'sợ bị phát hiện' được coi là nguyên nhân ngoài ý muốn (phạm tội chưa đạt, Điều 15: vẫn chịu trách nhiệm hình sự về tội chưa đạt) hay tự ý nửa chừng chấm dứt (Điều 16: được miễn trách nhiệm hình sự về tội định phạm). Kể cả khi là chưa đạt, đồ thị không xác định được khung vì không biết trị giá tài sản định trộm. Việc con gái chủ nhà báo hay không không quyết định việc khởi tố tội trộm cắp. Cần xác nhận.

**Căn cứ:**

- *BLHS, Điều 15, đoạn 1* (`BLHS.15.p1`): «Phạm tội chưa đạt là cố ý thực hiện tội phạm nhưng không thực hiện được đến cùng vì những nguyên nhân ngoài ý muốn của người phạm tội.»
- *BLHS, Điều 15, đoạn 2* (`BLHS.15.p2`): «Người phạm tội chưa đạt phải chịu trách nhiệm hình sự về tội phạm chưa đạt.»
- *BLHS, Điều 16, đoạn 1* (`BLHS.16.p1`): «Tự ý nửa chừng chấm dứt việc phạm tội là tự mình không thực hiện tội phạm đến cùng, tuy không có gì ngăn cản.»
- *BLHS, Điều 16, đoạn 2* (`BLHS.16.p2`): «Người tự ý nửa chừng chấm dứt việc phạm tội được miễn trách nhiệm hình sự về tội định phạm; nếu hành vi thực tế đã thực hiện có đủ yếu tố cấu thành của một tội khác, thì người đó phải chịu trách nhiệm hình sự về tội này.»
- *BLHS, Điều 173, khoản 1* (`BLHS.173.k1`): «… trị giá từ 2.000.000 đồng đến dưới 50.000.000 đồng hoặc dưới 2.000.000 đồng nhưng thuộc một trong các trường hợp sau đây …»
- *BLHS, Điều 57, khoản 3* (`BLHS.57.k3`): «… nếu là tù có thời hạn thì mức hình phạt không quá ba phần tư mức phạt tù mà điều luật quy định.»
- *BLTTHS, Điều 155, khoản 1* (`BLTTHS.155.k1`): «Chỉ được khởi tố vụ án hình sự về tội phạm quy định tại khoản 1 các điều 134, 135, 136, 138, 139, 141, 143, 155 và 156 của Bộ luật Hình sự khi có yêu cầu của bị hại …»

**Phân tích (các khẳng định):**

- [su_kien] Người hỏi định trộm tài sản nhà hàng xóm, đã vào nhà tìm nhưng chưa lấy được gì, nghe tiếng động sợ bị phát hiện nên bỏ đi; con gái chủ nhà thấy nhà bị lục lọi và đòi báo công an.
- [phap_ly] Nếu không thực hiện được đến cùng vì nguyên nhân ngoài ý muốn thì là phạm tội chưa đạt và vẫn phải chịu trách nhiệm hình sự về tội chưa đạt (chay.py biến thể A: BLHS.15.p1 ĐÚNG). — căn cứ: BLHS.15.p1, BLHS.15.p2
- [phap_ly] Nếu tự mình dừng dù không có gì ngăn cản thì là tự ý nửa chừng chấm dứt, được miễn trách nhiệm hình sự về tội định phạm (trộm cắp); nhưng nếu hành vi đã làm (vào nhà, lục lọi) đủ yếu tố một tội khác thì chịu trách nhiệm về tội đó (chay.py biến thể B: BLHS.16.p1 ĐÚNG). — căn cứ: BLHS.16.p1, BLHS.16.p2
- [nhan_dinh] Tiếng động khiến sợ bị phát hiện có thể xem là yếu tố bên ngoài thúc đẩy việc dừng lại, nên tôi nghiêng về hướng chưa đạt, nhưng câu hỏi không đủ rõ (không có ai ngăn cản thực sự). Đây là nhận định, cần xác nhận.
- [phap_ly] Khi là chưa đạt, khung vẫn xác định theo Điều 173. Chưa lấy được tài sản nên không có trị giá; khoản 1 Điều 173 phụ thuộc trị giá (hoặc các điểm a–đ) nên chay.py ra CHƯA RÕ cho mọi khung. — căn cứ: BLHS.173.k1
- [phap_ly] Nếu là chưa đạt và áp dụng khoản 1 Điều 173 (tù tối đa 03 năm), mức tù không quá ba phần tư: chay.py --chua-dat BLHS.173.k1 tính được tối đa 27 tháng. — căn cứ: BLHS.57.k3
- [phap_ly] Tội trộm cắp tài sản không nằm trong danh sách tội chỉ khởi tố theo yêu cầu của bị hại (chay.py: BLTTHS.155.k1 SAI), nên việc gia đình kia báo hay không báo không phải điều kiện để khởi tố. — căn cứ: BLTTHS.155.k1

**Chuỗi lập luận (tóm tắt từ `chuoi/Q03.txt`):** Phiếu chính để TC:khong_thuc_hien_duoc_den_cung_ngoai_y_muon và TC:tu_y_cham_dut là null → 15.p1, 16.p1 CHƯA RÕ. Biến thể A (ngoài ý muốn): 15.p1 ĐÚNG, 16.p1 SAI; biến thể B (tự ý): 15.p1 SAI, 16.p1 ĐÚNG. 15.p2/16.p2/57.k3 chỉ ĐÚNG khi tôi ghi tay KN:pham_toi_chua_dat / KN:tu_y_nua_chung_cham_dut (bộ chạy không tự suy ra KN từ đoạn định nghĩa). --toi BLHS.173 trên biến thể A: mọi khung CHƯA RÕ (thiếu gia_tri_tai_san). --chua-dat BLHS.173.k1: tối đa 27 tháng (3/4 của 36).

**Chưa rõ / cần hỏi lại:**

- Vì sao dừng lại: có thật bị ai phát hiện/ngăn cản không, hay chỉ tự lo sợ
- Định lấy tài sản gì, trị giá bao nhiêu
- Tiền án, tiền sự (điểm a, b khoản 1 Điều 173)
- Tuổi người hỏi

**Ngoài đồ thị:** tội danh có thể áp dụng cho hành vi tự ý vào nhà người khác, lục lọi (Điều 16 nói 'tội khác' nhưng đồ thị không có điều đó); Điều luật về hành vi vào chỗ ở của người khác (không được dẫn chiếu).

## Q04 — trả lời được

**Câu hỏi:** Tôi bị tội đánh bạc với số tiền 15 triệu, đã bị kết án 15 tháng cải tạo không giam giữ và đã được kết án, hết thời gian chấp hành án được 1 năm, vậy với luật hiện tại tôi có bị án tích không, và nếu có thì có phải đi làm thủ tục xóa án tích không ạ?

**Kết luận:** Có án tích từ khi bị kết án (tội đánh bạc là tội cố ý). Với hình phạt cải tạo không giam giữ, thời hạn đương nhiên xóa án tích là 01 năm từ khi chấp hành xong; đã qua 1 năm nên đã đương nhiên được xóa án tích, không cần làm thủ tục xin Tòa xóa, nếu đã chấp hành xong hình phạt bổ sung, các quyết định khác của bản án và không phạm tội mới. Khi cần chứng minh thì xin phiếu lý lịch tư pháp. Cần xác nhận.

**Căn cứ:**

- *BLHS, Điều 321, khoản 1* (`BLHS.321.k1`): «Người nào đánh bạc trái phép dưới bất kỳ hình thức nào được thua bằng tiền hay hiện vật trị giá từ 5.000.000 đồng đến dưới 50.000.000 đồng …»
- *BLHS, Điều 9, khoản 1, điểm a* (`BLHS.9.k1.a`): «Tội phạm ít nghiêm trọng là tội phạm có tính chất và mức độ nguy hiểm cho xã hội không lớn mà mức cao nhất của khung hình phạt do Bộ luật này quy định đối với tội ấy là phạt tiền, phạt cải tạo không giam giữ hoặc phạt tù đến 03 năm;»
- *BLHS, Điều 69, khoản 2* (`BLHS.69.k2`): «Người bị kết án do lỗi vô ý về tội phạm ít nghiêm trọng, tội phạm nghiêm trọng và người được miễn hình phạt không bị coi là có án tích.»
- *BLHS, Điều 70, khoản 1* (`BLHS.70.k1`): «Đương nhiên được xóa án tích được áp dụng đối với người bị kết án không phải về các tội quy định tại Chương XIII và Chương XXVI của Bộ luật này …»
- *BLHS, Điều 70, khoản 2* (`BLHS.70.k2`): «Người bị kết án đương nhiên được xóa án tích, nếu từ khi chấp hành xong hình phạt chính hoặc hết thời gian thử thách án treo, người đó đã chấp hành xong hình phạt bổ sung, các quyết định khác của bản án và không thực hiện hành vi phạm tội mới trong thời hạn sau đây:»
- *BLHS, Điều 70, khoản 2, điểm a* (`BLHS.70.k2.a`): «01 năm trong trường hợp bị phạt cảnh cáo, phạt tiền, cải tạo không giam giữ, phạt tù nhưng được hưởng án treo;»
- *BLHS, Điều 70, khoản 4* (`BLHS.70.k4`): «Cơ quan quản lý cơ sở dữ liệu lý lịch tư pháp có trách nhiệm cập nhật thông tin về tình hình án tích của người bị kết án và khi có yêu cầu thì cấp phiếu lý lịch tư pháp xác nhận không có án tích, nếu có đủ điều kiện quy định tại khoản 2 hoặc khoản 3 Điều này.»

**Phân tích (các khẳng định):**

- [su_kien] Người hỏi bị kết án về tội đánh bạc với số tiền 15 triệu, phạt 15 tháng cải tạo không giam giữ, đã chấp hành xong được 1 năm.
- [phap_ly] Đánh bạc 15 triệu thuộc khoản 1 Điều 321 (chay.py phiếu phụ: BLHS.321.k1 ĐÚNG), tức tội ít nghiêm trọng (mức cao nhất 03 năm). — căn cứ: BLHS.321.k1, BLHS.9.k1.a
- [phap_ly] Chỉ người bị kết án do lỗi vô ý về tội ít nghiêm trọng, nghiêm trọng hoặc được miễn hình phạt mới không bị coi là có án tích; đánh bạc là lỗi cố ý nên có án tích (chay.py: BLHS.69.k2 SAI). Lỗi cố ý của tội đánh bạc là suy ra, cần xác nhận. — căn cứ: BLHS.69.k2
- [phap_ly] Tội đánh bạc không thuộc Chương XIII, XXVI nên thuộc diện đương nhiên được xóa án tích (chay.py: BLHS.70.k1 ĐÚNG, chương 21). — căn cứ: BLHS.70.k1
- [phap_ly] Thời hạn là 01 năm từ khi chấp hành xong hình phạt chính, với điều kiện đã chấp hành xong hình phạt bổ sung, các quyết định khác của bản án và không phạm tội mới (chay.py: BLHS.70.k2.a ĐÚNG). — căn cứ: BLHS.70.k2, BLHS.70.k2.a
- [phap_ly] chay.py tính: 12 tháng từ khi chấp hành xong ≥ thời hạn 1 năm → 'đã đủ thời hạn' (TT:chua_xoa_an_tich SAI), kèm ghi chú 'giả định đã chấp hành xong hình phạt bổ sung và quyết định khác của bản án — cần xác nhận'. — căn cứ: BLHS.70.k2.a
- [phap_ly] Không cần thủ tục xin Tòa án xóa án tích: đó là cơ chế 'đương nhiên'. Cơ quan quản lý cơ sở dữ liệu lý lịch tư pháp cập nhật và cấp phiếu xác nhận không có án tích khi có yêu cầu. — căn cứ: BLHS.70.k4
- [nhan_dinh] Nếu 'được 1 năm' là chưa tròn 12 tháng, thì chưa đủ thời hạn; cần kiểm ngày chấp hành xong chính xác.

**Chuỗi lập luận (tóm tắt từ `chuoi/Q04.txt`):** chay.py trên bản ghi {toi BLHS.321, khoan BLHS.321.k1, loi co_y, cải tạo không giam giữ 15 tháng, 12 tháng từ khi chấp hành xong}: 69.k2 SAI (lỗi cố ý); 70.k1 ĐÚNG (chương 21 không thuộc [13, 26]); 70.k2.a ĐÚNG; hàm chua_xoa_an_tich SAI = đã đủ thời hạn 1 năm. Phiếu phụ: --toi BLHS.321 với 15 triệu → khung BLHS.321.k1, tội ít nghiêm trọng.

**Chưa rõ / cần hỏi lại:**

- Ngày chấp hành xong hình phạt chính chính xác (đã tròn 12 tháng chưa)
- Bản án có phạt tiền bổ sung, án phí, quyết định khác không, đã nộp xong chưa
- Có phạm tội mới trong thời gian đó không

**Ngoài đồ thị:** thủ tục xin cấp phiếu lý lịch tư pháp (Luật Lý lịch tư pháp); Luật Lý lịch tư pháp (thủ tục cấp phiếu) – không có trong đồ thị.

## Q05 — một phần

**Câu hỏi:** E xin hỏi đánh cờ bạc onlai tài sửu bị công an bắt tra dòng tiền vào 148tr 4-5 tháng lúc nạp 2-3-5-10tr thì bị công an bắt nằm ở khoản bn ah và có bị đi tù ko ah

**Kết luận:** Nếu hành vi đủ yếu tố tội đánh bạc thì vì đánh bạc qua mạng (online), khung áp dụng là khoản 2 Điều 321 (điểm c; nếu cộng dồn 148 triệu thì thêm điểm b), phạt tù từ 03 năm đến 07 năm; khung này chỉ có hình phạt tù. Muốn không phải chấp hành tù (án treo) thì mức tù phải không quá 03 năm, chỉ có được khi Tòa xử dưới mức thấp nhất (Điều 54). Cách tính tiền đánh bạc (từng lần hay cộng dồn) là ngoài đồ thị. Cần xác nhận.

**Căn cứ:**

- *BLHS, Điều 321, khoản 1* (`BLHS.321.k1`): «Người nào đánh bạc trái phép dưới bất kỳ hình thức nào được thua bằng tiền hay hiện vật trị giá từ 5.000.000 đồng đến dưới 50.000.000 đồng hoặc dưới 5.000.000 đồng nhưng đã bị xử phạt vi phạm hành chính về hành vi này …»
- *BLHS, Điều 321, khoản 2* (`BLHS.321.k2`): «Phạm tội thuộc một trong các trường hợp sau đây, thì bị phạt tù từ 03 năm đến 07 năm:»
- *BLHS, Điều 321, khoản 2, điểm c* (`BLHS.321.k2.c`): «Sử dụng mạng internet, mạng máy tính, mạng viễn thông, phương tiện điện tử để phạm tội;»
- *BLHS, Điều 321, khoản 2, điểm b* (`BLHS.321.k2.b`): «Tiền hoặc hiện vật dùng đánh bạc trị giá 50.000.000 đồng trở lên;»
- *BLHS, Điều 9, khoản 1, điểm b* (`BLHS.9.k1.b`): «Tội phạm nghiêm trọng là tội phạm có tính chất và mức độ nguy hiểm cho xã hội lớn mà mức cao nhất của khung hình phạt do Bộ luật này quy định đối với tội ấy là từ trên 03 năm tù đến 07 năm tù;»
- *BLHS, Điều 54, khoản 1* (`BLHS.54.k1`): «Tòa án có thể quyết định một hình phạt dưới mức thấp nhất của khung hình phạt được áp dụng nhưng phải trong khung hình phạt liền kề nhẹ hơn của điều luật khi người phạm tội có ít nhất hai tình tiết giảm nhẹ quy định tại khoản 1 Điều 51 của Bộ luật này.»
- *BLHS, Điều 65, khoản 1* (`BLHS.65.k1`): «Khi xử phạt tù không quá 03 năm, căn cứ vào nhân thân của người phạm tội và các tình tiết giảm nhẹ, nếu xét thấy không cần phải bắt chấp hành hình phạt tù, thì Tòa án cho hưởng án treo …»
- *NQ 04/2025/NQ-HĐTP, Điều 4, khoản 2* (`NQ04.4.k2`): «… là trường hợp người phạm tội thực hiện hành vi phạm tội từ 05 lần trở lên … và người phạm tội lấy khoản lợi bất chính thu được từ việc phạm tội làm nguồn thu nhập.»

**Phân tích (các khẳng định):**

- [su_kien] Người hỏi đánh bạc online (tài xỉu); công an tra được dòng tiền nạp 148 triệu trong 4–5 tháng, mỗi lần nạp 2, 3, 5 hoặc 10 triệu.
- [phap_ly] Đánh bạc thành tội ở khoản 1 khi tiền/hiện vật đánh bạc từ 5.000.000 đồng, hoặc dưới mức đó nhưng đã bị xử phạt hành chính/kết án về hành vi này. — căn cứ: BLHS.321.k1
- [phap_ly] Sử dụng mạng internet, phương tiện điện tử để phạm tội là tình tiết của khoản 2, phạt tù từ 03 năm đến 07 năm (chay.py: BLHS.321.k2.c ĐÚNG ở cả 3 phiếu → khung áp dụng BLHS.321.k2). — căn cứ: BLHS.321.k2, BLHS.321.k2.c
- [phap_ly] Nếu tiền đánh bạc được tính cộng dồn 148 triệu thì còn thuộc điểm b khoản 2 (≥ 50 triệu) (chay.py biến thể B: BLHS.321.k2.b ĐÚNG). Nếu tính từng lần (tối đa 10 triệu) thì khoản 1 đúng về số tiền (biến thể A), và khoản 2 vẫn đúng qua điểm c. — căn cứ: BLHS.321.k2.b
- [nhan_dinh] Đồ thị không có quy định cách tính tiền đánh bạc (từng lần hay cộng dồn). Ngoài ra, chay.py cho khoản 2 ĐÚNG ngay cả khi chưa biết số tiền (phiếu chính), vì biểu thức khoản 2 không đòi phải đạt ngưỡng của khoản 1. Tôi nhận định: khoản 2 điểm c chỉ áp dụng khi hành vi đã đủ yếu tố tội đánh bạc; với các lần nạp 5–10 triệu thì nhiều khả năng đã đủ. Cần xác nhận.
- [phap_ly] Khung 03–07 năm có mức cao nhất 07 năm nên là tội nghiêm trọng (chay.py: KN:toi_nghiem_trong). — căn cứ: BLHS.9.k1.b
- [phap_ly] Có đi tù không: khoản 2 chỉ quy định phạt tù. Án treo chỉ xét khi xử phạt tù không quá 03 năm, nên chỉ khi Tòa quyết định dưới mức thấp nhất của khung (cần ít nhất hai tình tiết giảm nhẹ khoản 1 Điều 51) xuống khung liền kề nhẹ hơn. chay.py: 54.k1 và 65.k1 CHƯA RÕ vì chưa biết tình tiết giảm nhẹ, nhân thân. — căn cứ: BLHS.54.k1, BLHS.65.k1
- [phap_ly] Nếu thực hiện từ 05 lần trở lên và lấy tiền thắng bạc làm nguồn thu nhập thì có thể bị coi là 'có tính chất chuyên nghiệp' (điểm a khoản 2); câu hỏi không đủ để đánh giá. — căn cứ: NQ04.4.k2

**Chuỗi lập luận (tóm tắt từ `chuoi/Q05.txt`):** chay.py --toi BLHS.321 trên 3 phiếu: (Q05) không có số tiền: khoản 1 CHƯA RÕ, khoản 2 ĐÚNG qua điểm c; (Q05-A) 10 triệu/lần: khoản 1 ĐÚNG, khoản 2 ĐÚNG; (Q05-B) 148 triệu cộng dồn: khoản 1 SAI (vượt 50 triệu), khoản 2 ĐÚNG qua b và c. Cả ba: khung áp dụng BLHS.321.k2, tội nghiêm trọng; 54.k1, 65.k1 CHƯA RÕ.

**Chưa rõ / cần hỏi lại:**

- Số tiền dùng đánh bạc mỗi lần chơi (không phải mỗi lần nạp) và cách tính
- Số lần đánh bạc, có lấy tiền thắng làm nguồn thu nhập không
- Tiền án, tiền sự về đánh bạc
- Tình tiết giảm nhẹ (thành khẩn, lần đầu, nộp lại tiền…), nhân thân

**Ngoài đồ thị:** hướng dẫn cách xác định tiền dùng đánh bạc (theo từng lần hay cộng dồn); Hướng dẫn xác định tiền dùng đánh bạc (không có trong NQ04 trong đồ thị).

## Q06 — trả lời được

**Câu hỏi:** Quan điểm của các a về vụ án như này. A sử dụng cạn rựa loại dùng để làm rừng đánh vào vùng đầu và vùng mặt của ông B và ông C. Qua kết luận giám định thương tích, ông B  6%, ông C 31%. Vậy khởi tố khoản nào điều 134 ạ.

**Kết luận:** Nếu cạn rựa được coi là hung khí nguy hiểm: khởi tố theo điểm c khoản 3 Điều 134 (ông C bị 31% + dùng hung khí nguy hiểm), phạt tù từ 05 năm đến 10 năm. Nếu không coi là hung khí nguy hiểm: điểm a khoản 2 Điều 134 (2–6 năm). Cần xác nhận.

**Căn cứ:**

- *BLHS, Điều 134, khoản 1, điểm a* (`BLHS.134.k1.a`): «Dùng vũ khí, vật liệu nổ, hung khí nguy hiểm hoặc thủ đoạn có khả năng gây nguy hại cho nhiều người;»
- *BLHS, Điều 134, khoản 3* (`BLHS.134.k3`): «Phạm tội thuộc một trong các trường hợp sau đây, thì bị phạt tù từ 05 năm đến 10 năm:»
- *BLHS, Điều 134, khoản 3, điểm c* (`BLHS.134.k3.c`): «Gây thương tích hoặc gây tổn hại cho sức khỏe của người khác mà tỷ lệ tổn thương cơ thể từ 31% đến 60% nhưng thuộc một trong các trường hợp quy định tại các điểm từ điểm a đến điểm k khoản 1 Điều này;»
- *BLHS, Điều 9, khoản 1, điểm c* (`BLHS.9.k1.c`): «Tội phạm rất nghiêm trọng là tội phạm có tính chất và mức độ nguy hiểm cho xã hội rất lớn mà mức cao nhất của khung hình phạt do Bộ luật này quy định đối với tội ấy là từ trên 07 năm tù đến 15 năm tù;»
- *BLHS, Điều 134, khoản 1* (`BLHS.134.k1`): «… tỷ lệ tổn thương cơ thể từ 11% đến 30% hoặc dưới 11% nhưng thuộc một trong các trường hợp sau đây …»
- *BLHS, Điều 134, khoản 2* (`BLHS.134.k2`): «Phạm tội thuộc một trong các trường hợp sau đây, thì bị phạt tù từ 02 năm đến 06 năm:»
- *BLHS, Điều 134, khoản 2, điểm a* (`BLHS.134.k2.a`): «Gây thương tích hoặc gây tổn hại cho sức khỏe của người khác mà tỷ lệ tổn thương cơ thể từ 31% đến 60%;»
- *BLHS, Điều 134, khoản 4, điểm b* (`BLHS.134.k4.b`): «Gây thương tích làm biến dạng vùng mặt của người khác mà tỷ lệ tổn thương cơ thể 61% trở lên;»

**Phân tích (các khẳng định):**

- [su_kien] A dùng cạn rựa (loại dùng làm rừng) đánh vào vùng đầu, vùng mặt ông B và ông C; giám định: B 6%, C 31%.
- [nhan_dinh] Cạn rựa (dao lớn, lưỡi sắc, chém vào đầu, mặt) được tôi nhận định là hung khí nguy hiểm. Đồ thị không có định nghĩa 'hung khí nguy hiểm'. Cần xác nhận. — căn cứ: BLHS.134.k1.a
- [phap_ly] Ông C bị tổn thương 31% (trong khoảng 31–60%) và có tình tiết dùng hung khí nguy hiểm (điểm a khoản 1) → điểm c khoản 3, phạt tù từ 05 năm đến 10 năm (chay.py: BLHS.134.k3.c ĐÚNG, khung áp dụng BLHS.134.k3). — căn cứ: BLHS.134.k3, BLHS.134.k3.c
- [phap_ly] Khung 05–10 năm có mức cao nhất 10 năm nên là tội rất nghiêm trọng. — căn cứ: BLHS.9.k1.c
- [phap_ly] Ông B bị 6% (dưới 11%) nhưng có dùng hung khí nguy hiểm nên hành vi với B cũng đủ khoản 1 (chay.py: BLHS.134.k1 ĐÚNG). Bộ chạy không tách riêng từng người bị hại; khung cao nhất đúng là khoản 3. — căn cứ: BLHS.134.k1
- [phap_ly] Nếu không coi cạn rựa là hung khí nguy hiểm: ông C 31% thuộc điểm a khoản 2, phạt tù từ 02 năm đến 06 năm (chay.py biến thể: khung BLHS.134.k2, nhánh k3 CHƯA RÕ). — căn cứ: BLHS.134.k2, BLHS.134.k2.a
- [phap_ly] Đánh vào vùng mặt không làm thay đổi khung ở đây, vì tình tiết biến dạng vùng mặt chỉ có ở khoản 4 khi tổn thương từ 61%. — căn cứ: BLHS.134.k4.b

**Chuỗi lập luận (tóm tắt từ `chuoi/Q06.txt`):** chay.py --toi BLHS.134, ty_le_ton_thuong [6, 31], TC:dung_hung_khi_nguy_hiem = true: khoản 1 ĐÚNG (6% < 11% + điểm a); khoản 2 ĐÚNG (điểm a: 1 phần tử trong 31–60); khoản 3 ĐÚNG (điểm c: 31–60% + điểm a khoản 1); khoản 4, 5 SAI. Khung áp dụng BLHS.134.k3, tội rất nghiêm trọng, sổ đã dùng: hung khí nguy hiểm (nên điểm này không bị dùng lại làm tăng nặng). Bỏ hung khí: khung BLHS.134.k2, nhánh k3 CHƯA RÕ.

**Chưa rõ / cần hỏi lại:**

- Cạn rựa có được cơ quan tiến hành tố tụng coi là hung khí nguy hiểm không
- Đánh hai người trong cùng một lần hay hai lần riêng (điểm c khoản 2: phạm tội 02 lần trở lên)
- Có tính chất côn đồ, nạn nhân có già yếu không (các điểm khác của khoản 1)
- Tuổi của A, tiền án

**Ngoài đồ thị:** 

## Q07 — một phần

**Câu hỏi:** Tôi bị tội cưỡng đoạt tài sản mà do uy hiếp tinh thần nạn nhân với số tiền 10tr nhưng khi khởi tố tôi đã khắc phục số tiền 10tr và thành khẩn khai báo sự thật ăn năn hối lỗi và bên kia cũng nói là sẽ xin giảm nhẹ v cho tôi hỏi với mức đó tôi có dc bị treo không

**Kết luận:** Tội cưỡng đoạt tài sản 10 triệu thuộc khoản 1 Điều 170 (tù 01–05 năm). Có các tình tiết giảm nhẹ: tự nguyện khắc phục hậu quả, thành khẩn khai báo ăn năn (khoản 1 Điều 51), bị hại xin giảm nhẹ (có thể coi theo khoản 2 Điều 51). Có thể được hưởng án treo nếu Tòa xử tù không quá 03 năm và xét nhân thân tốt, không cần bắt chấp hành; đồ thị không quyết định được vì phụ thuộc nhân thân và đánh giá của Tòa. Cần xác nhận.

**Căn cứ:**

- *BLHS, Điều 170, khoản 1* (`BLHS.170.k1`): «Người nào đe dọa sẽ dùng vũ lực hoặc có thủ đoạn khác uy hiếp tinh thần người khác nhằm chiếm đoạt tài sản, thì bị phạt tù từ 01 năm đến 05 năm.»
- *BLHS, Điều 9, khoản 1, điểm b* (`BLHS.9.k1.b`): «Tội phạm nghiêm trọng là tội phạm có tính chất và mức độ nguy hiểm cho xã hội lớn mà mức cao nhất của khung hình phạt do Bộ luật này quy định đối với tội ấy là từ trên 03 năm tù đến 07 năm tù;»
- *BLHS, Điều 51, khoản 1, điểm b* (`BLHS.51.k1.b`): «Người phạm tội tự nguyện sửa chữa, bồi thường thiệt hại hoặc khắc phục hậu quả;»
- *BLHS, Điều 51, khoản 1, điểm s* (`BLHS.51.k1.s`): «Người phạm tội thành khẩn khai báo, ăn năn hối cải;»
- *NQ 04/2025/NQ-HĐTP, Điều 3, khoản 7* (`NQ04.3.k7`): «Người bị hại hoặc người đại diện của bị hại xin giảm nhẹ hình phạt cho người phạm tội trong trường hợp chỉ gây tổn hại về sức khoẻ của người bị hại hoặc gây thiệt hại về tài sản.»
- *BLHS, Điều 51, khoản 2* (`BLHS.51.k2`): «Khi quyết định hình phạt, Tòa án có thể coi đầu thú hoặc tình tiết khác là tình tiết giảm nhẹ, nhưng phải ghi rõ lý do giảm nhẹ trong bản án.»
- *BLHS, Điều 65, khoản 1* (`BLHS.65.k1`): «Khi xử phạt tù không quá 03 năm, căn cứ vào nhân thân của người phạm tội và các tình tiết giảm nhẹ, nếu xét thấy không cần phải bắt chấp hành hình phạt tù, thì Tòa án cho hưởng án treo và ấn định thời gian thử thách từ 01 năm đến 05 năm …»
- *BLHS, Điều 54, khoản 1* (`BLHS.54.k1`): «Tòa án có thể quyết định một hình phạt dưới mức thấp nhất của khung hình phạt được áp dụng nhưng phải trong khung hình phạt liền kề nhẹ hơn của điều luật khi người phạm tội có ít nhất hai tình tiết giảm nhẹ quy định tại khoản 1 Điều 51 của Bộ luật này.»
- *BLHS, Điều 54, khoản 3* (`BLHS.54.k3`): «… nhưng điều luật chỉ có một khung hình phạt hoặc khung hình phạt đó là khung hình phạt nhẹ nhất, thì Tòa án có thể quyết định hình phạt dưới mức thấp nhất của khung hình phạt hoặc chuyển sang một hình phạt khác thuộc loại nhẹ hơn. …»

**Phân tích (các khẳng định):**

- [su_kien] Người hỏi cưỡng đoạt 10 triệu bằng cách uy hiếp tinh thần nạn nhân; khi bị khởi tố đã khắc phục đủ 10 triệu, thành khẩn khai báo, ăn năn; bị hại nói sẽ xin giảm nhẹ.
- [phap_ly] Khung áp dụng là khoản 1 Điều 170, phạt tù từ 01 năm đến 05 năm (chay.py: BLHS.170.k1 ĐÚNG; khoản 2–4 CHƯA RÕ chỉ vì phiếu không ghi các tình tiết câu hỏi không nhắc tới). — căn cứ: BLHS.170.k1
- [phap_ly] Mức cao nhất 05 năm nên là tội nghiêm trọng. — căn cứ: BLHS.9.k1.b
- [phap_ly] Tình tiết giảm nhẹ khoản 1 Điều 51 đúng: điểm b (khắc phục hậu quả) và điểm s (thành khẩn khai báo, ăn năn hối cải) (chay.py: cả hai ĐÚNG). — căn cứ: BLHS.51.k1.b, BLHS.51.k1.s
- [phap_ly] Bị hại xin giảm nhẹ khi chỉ gây thiệt hại về tài sản có thể được Tòa coi là tình tiết giảm nhẹ theo khoản 2 Điều 51 (chay.py: NQ04.3.k7 ĐÚNG, giả định bị hại thực sự làm đơn). — căn cứ: NQ04.3.k7, BLHS.51.k2
- [phap_ly] Án treo: chỉ khi xử phạt tù không quá 03 năm, căn cứ nhân thân và tình tiết giảm nhẹ, xét thấy không cần bắt chấp hành hình phạt tù. chay.py: BLHS.65.k1 CHƯA RÕ – thiếu mức tù sẽ tuyên và đánh giá nhân thân (định tính). Khung 01–05 năm cho phép mức tù ≤ 03 năm. — căn cứ: BLHS.65.k1
- [phap_ly] Có ít nhất hai tình tiết giảm nhẹ khoản 1 Điều 51 và khoản 1 là khung nhẹ nhất của Điều 170, nên Tòa có thể xử dưới 01 năm hoặc chuyển sang hình phạt nhẹ hơn (chay.py: hàm khung_duy_nhat_hoac_nhe_nhat ĐÚNG; 54.k1, 54.k3 vẫn CHƯA RÕ vì chưa biết tình tiết tăng nặng để so sánh theo NQ04 Điều 5 khoản 1). — căn cứ: BLHS.54.k1, BLHS.54.k3
- [nhan_dinh] Nhận định: với các tình tiết nêu, khả năng được hưởng án treo là có, nếu người hỏi chưa có tiền án, tiền sự và nhân thân tốt; nhưng đây là quyền xem xét của Tòa ('nếu xét thấy'). Cần xác nhận.

**Chuỗi lập luận (tóm tắt từ `chuoi/Q07.txt`):** chay.py --toi BLHS.170: cấu thành cơ bản ĐÚNG (đe dọa/uy hiếp tinh thần + chiếm đoạt suy ra qua la_dang_cua); khung BLHS.170.k1; tội nghiêm trọng. Phần chung: 51.k1.b, 51.k1.s ĐÚNG; 51.k2 ĐÚNG qua NQ04.3.k7; 54.k1: 'ít nhất 2 node đúng' ĐÚNG nhưng hàm hieu_giam_nhe_tang_nang CHƯA RÕ (tăng nặng: chưa rõ 15) → 54.k1 CHƯA RÕ; 54.k3: hàm khung_duy_nhat_hoac_nhe_nhat ĐÚNG; 65.k1 CHƯA RÕ (thiếu hinh_phat_tu_thang, nhân thân định tính). Lỗi cố ý của Điều 170 là suy ra (bộ chạy ghi 'cần xác nhận').

**Chưa rõ / cần hỏi lại:**

- Tiền án, tiền sự, nhân thân
- Bị hại đã chính thức làm đơn xin giảm nhẹ chưa
- Có tình tiết tăng nặng nào không
- Tuổi, ngày phạm tội

**Ngoài đồ thị:** hướng dẫn chi tiết điều kiện hưởng án treo; Hướng dẫn điều kiện án treo (không có trong đồ thị).

## Q08 — một phần

**Câu hỏi:** Mình có người thân dính vào tội trộm cắp, cháu nó 22 tuổi và lỡ bị người ta lừa nên mắc nợ tiền và đi ân trộm 29 triệu từ người thân. Người thân ko biết là cháu nên báo công an, khi người thân biết là cháu thì cũng tá hỏa và muốn rút đơn nhưng công an vẫn tiếp tục đưa lên viện kiểm sát. Cho hỏi trong trường hợp này muốn cháu không có án tích hoặc giảm thiểu tối đa hình phạt cho cháu thì phải làm gì ạ, cháu mới ra trường chưa phạm tội lần nào, đã đền bù lại tiền ăn trộm, dại dột nên mới ra cơ sự này. Người nhà em đang rối lắm ạ, em phải làm gì để giúp cháu đây?

**Kết luận:** Trộm 29 triệu thuộc khoản 1 Điều 173 (cải tạo không giam giữ đến 03 năm hoặc tù 06 tháng–03 năm), tội ít nghiêm trọng. Người thân rút đơn không làm dừng vụ án vì trộm cắp không phải tội chỉ khởi tố theo yêu cầu bị hại. Cháu đã có hai tình tiết giảm nhẹ khoản 1 Điều 51 (khắc phục hậu quả; phạm tội lần đầu và ít nghiêm trọng); gia đình bị hại có thể làm đơn xin giảm nhẹ, cháu nên thành khẩn khai báo. Có thể xin hình phạt dưới mức thấp nhất, hình phạt nhẹ hơn hoặc án treo. Nếu bị kết án thì có án tích (lỗi cố ý), sẽ được xóa sau thời hạn theo Điều 70. Các con đường không bị kết án (miễn trách nhiệm hình sự, miễn hình phạt) là ngoài đồ thị. Cần xác nhận.

**Căn cứ:**

- *BLHS, Điều 173, khoản 1* (`BLHS.173.k1`): «Người nào trộm cắp tài sản của người khác trị giá từ 2.000.000 đồng đến dưới 50.000.000 đồng hoặc dưới 2.000.000 đồng nhưng thuộc một trong các trường hợp sau đây, thì bị phạt cải tạo không giam giữ đến 03 năm hoặc phạt tù từ 06 tháng đến 03 năm:»
- *BLHS, Điều 12, khoản 1* (`BLHS.12.k1`): «Người từ đủ 16 tuổi trở lên phải chịu trách nhiệm hình sự về mọi tội phạm, trừ những tội phạm mà Bộ luật này có quy định khác.»
- *BLHS, Điều 9, khoản 1, điểm a* (`BLHS.9.k1.a`): «Tội phạm ít nghiêm trọng là tội phạm có tính chất và mức độ nguy hiểm cho xã hội không lớn mà mức cao nhất của khung hình phạt do Bộ luật này quy định đối với tội ấy là phạt tiền, phạt cải tạo không giam giữ hoặc phạt tù đến 03 năm;»
- *BLTTHS, Điều 155, khoản 1* (`BLTTHS.155.k1`): «Chỉ được khởi tố vụ án hình sự về tội phạm quy định tại khoản 1 các điều 134, 135, 136, 138, 139, 141, 143, 155 và 156 của Bộ luật Hình sự khi có yêu cầu của bị hại …»
- *BLTTHS, Điều 155, khoản 2* (`BLTTHS.155.k2`): «Trường hợp người đã yêu cầu khởi tố rút yêu cầu thì vụ án phải được đình chỉ …»
- *BLHS, Điều 51, khoản 1, điểm b* (`BLHS.51.k1.b`): «Người phạm tội tự nguyện sửa chữa, bồi thường thiệt hại hoặc khắc phục hậu quả;»
- *BLHS, Điều 51, khoản 1, điểm i* (`BLHS.51.k1.i`): «Phạm tội lần đầu và thuộc trường hợp ít nghiêm trọng;»
- *NQ 04/2025/NQ-HĐTP, Điều 2, khoản 9, điểm a* (`NQ04.2.k9.a`): «Phạm tội lần đầu là trường hợp từ trước đến nay chưa phạm tội lần nào …»
- *NQ 04/2025/NQ-HĐTP, Điều 2, khoản 9, điểm b* (`NQ04.2.k9.b`): «Phạm tội thuộc trường hợp ít nghiêm trọng là trường hợp người phạm tội thực hiện hành vi phạm tội có tính chất, mức độ nguy hiểm cho xã hội không lớn mà mức cao nhất của khung hình phạt đối với tội phạm là phạt tiền, phạt cải tạo không giam giữ hoặc phạt tù đến 03 năm …»
- *NQ 04/2025/NQ-HĐTP, Điều 3, khoản 7* (`NQ04.3.k7`): «Người bị hại hoặc người đại diện của bị hại xin giảm nhẹ hình phạt cho người phạm tội trong trường hợp chỉ gây tổn hại về sức khoẻ của người bị hại hoặc gây thiệt hại về tài sản.»
- *BLHS, Điều 51, khoản 1, điểm s* (`BLHS.51.k1.s`): «Người phạm tội thành khẩn khai báo, ăn năn hối cải;»
- *BLHS, Điều 54, khoản 3* (`BLHS.54.k3`): «… thì Tòa án có thể quyết định hình phạt dưới mức thấp nhất của khung hình phạt hoặc chuyển sang một hình phạt khác thuộc loại nhẹ hơn. …»
- *BLHS, Điều 65, khoản 1* (`BLHS.65.k1`): «Khi xử phạt tù không quá 03 năm, căn cứ vào nhân thân của người phạm tội và các tình tiết giảm nhẹ, nếu xét thấy không cần phải bắt chấp hành hình phạt tù, thì Tòa án cho hưởng án treo …»
- *BLHS, Điều 69, khoản 2* (`BLHS.69.k2`): «Người bị kết án do lỗi vô ý về tội phạm ít nghiêm trọng, tội phạm nghiêm trọng và người được miễn hình phạt không bị coi là có án tích.»
- *BLHS, Điều 70, khoản 2, điểm a* (`BLHS.70.k2.a`): «01 năm trong trường hợp bị phạt cảnh cáo, phạt tiền, cải tạo không giam giữ, phạt tù nhưng được hưởng án treo;»
- *BLHS, Điều 70, khoản 2, điểm b* (`BLHS.70.k2.b`): «02 năm trong trong trường hợp bị phạt tù đến 05 năm;»
- *BLHS, Điều 51, khoản 1, điểm g* (`BLHS.51.k1.g`): «Phạm tội vì hoàn cảnh đặc biệt khó khăn mà không phải do mình tự gây ra;»

**Phân tích (các khẳng định):**

- [su_kien] Cháu 22 tuổi, chưa phạm tội lần nào, trộm 29 triệu của người thân vì mắc nợ do bị lừa; đã đền bù; người thân đã báo công an, nay muốn rút đơn nhưng công an vẫn chuyển hồ sơ sang viện kiểm sát.
- [phap_ly] Trị giá 29 triệu thuộc khoản 1 Điều 173 (chay.py: BLHS.173.k1 ĐÚNG; 22 tuổi chịu trách nhiệm hình sự: BLHS.12.k1 ĐÚNG). — căn cứ: BLHS.173.k1, BLHS.12.k1
- [phap_ly] Mức cao nhất 03 năm nên là tội ít nghiêm trọng. — căn cứ: BLHS.9.k1.a
- [phap_ly] Rút đơn không làm đình chỉ vụ án: Điều 173 không nằm trong danh sách tội chỉ khởi tố theo yêu cầu bị hại (chay.py: BLTTHS.155.k1 SAI). Khoản 2 Điều 155 (rút yêu cầu thì đình chỉ) tôi nhận định chỉ áp dụng cho các tội ở khoản 1. Cần xác nhận. — căn cứ: BLTTHS.155.k1, BLTTHS.155.k2
- [phap_ly] Tình tiết giảm nhẹ đã có: điểm b (tự nguyện bồi thường, khắc phục hậu quả) và điểm i (phạm tội lần đầu và thuộc trường hợp ít nghiêm trọng) khoản 1 Điều 51 (chay.py: cả hai ĐÚNG; điểm i qua NQ04.2.k9.a và NQ04.2.k9.b). — căn cứ: BLHS.51.k1.b, BLHS.51.k1.i, NQ04.2.k9.a, NQ04.2.k9.b
- [phap_ly] Việc gia đình có thể làm: người bị hại (người thân) làm đơn xin giảm nhẹ hình phạt – Tòa có thể coi là tình tiết giảm nhẹ; cháu thành khẩn khai báo, ăn năn hối cải là một tình tiết giảm nhẹ nữa (hiện chưa biết, chay.py CHƯA RÕ). — căn cứ: NQ04.3.k7, BLHS.51.k1.s
- [phap_ly] Có ít nhất hai tình tiết giảm nhẹ khoản 1 Điều 51 và khoản 1 là khung nhẹ nhất của Điều 173, nên Tòa có thể xử dưới mức thấp nhất hoặc chuyển sang hình phạt nhẹ hơn (chay.py: 'ít nhất 2 node đúng' ĐÚNG, hàm khung_duy_nhat_hoac_nhe_nhat ĐÚNG; kết quả cuối 54.k3 CHƯA RÕ vì chưa biết tình tiết tăng nặng). — căn cứ: BLHS.54.k3
- [phap_ly] Nếu bị phạt tù không quá 03 năm, có thể được xem xét án treo (chay.py: BLHS.65.k1 CHƯA RÕ – thiếu mức tù và đánh giá nhân thân). — căn cứ: BLHS.65.k1
- [phap_ly] Về án tích: chỉ người bị kết án do lỗi vô ý về tội ít nghiêm trọng, nghiêm trọng hoặc người được miễn hình phạt mới không bị coi là có án tích. Trộm cắp là lỗi cố ý, nên nếu bị kết án (kể cả án treo) thì có án tích. — căn cứ: BLHS.69.k2
- [phap_ly] Nếu có án tích, đương nhiên được xóa sau 01 năm (cải tạo không giam giữ, án treo) hoặc 02 năm (tù đến 05 năm) kể từ khi chấp hành xong hình phạt chính hoặc hết thời gian thử thách án treo, và không phạm tội mới. — căn cứ: BLHS.70.k2.a, BLHS.70.k2.b
- [nhan_dinh] Đồ thị không có các quy định về miễn trách nhiệm hình sự hoặc miễn hình phạt (con đường duy nhất để không có án tích với tội cố ý); không thể nói cháu có được miễn hay không. Ngoài đồ thị.
- [nhan_dinh] 'Bị lừa nên mắc nợ' có thể được xem xét là 'hoàn cảnh đặc biệt khó khăn mà không phải do mình tự gây ra' hay không: không đánh giá được từ câu hỏi (vay nợ có phần do chính cháu). Cần xác nhận. — căn cứ: BLHS.51.k1.g

**Chuỗi lập luận (tóm tắt từ `chuoi/Q08.txt`):** chay.py --toi BLHS.173 (29 triệu, 0 bản ghi kết án, 22 tuổi, đã bồi thường): khung BLHS.173.k1, tội ít nghiêm trọng; 12.k1 ĐÚNG; 51.k1.b ĐÚNG; 51.k1.i ĐÚNG (NQ04.2.k9.a ĐÚNG vì 0 bản ghi kết án, so_lan_pham_toi = 1; NQ04.2.k9.b ĐÚNG vì hạng 1); 54.k1/54.k3 CHƯA RÕ (hàm hieu_giam_nhe_tang_nang: tăng nặng chưa rõ 12); 65.k1 CHƯA RÕ. --node BLTTHS.155.k1 --khoan BLHS.173.k1: SAI. BLTTHS.155.k2: CHƯA RÕ (bộ chạy không gắn khoản 2 với khoản 1 – xem nhận xét).

**Chưa rõ / cần hỏi lại:**

- Cháu có thành khẩn khai báo, ăn năn không
- Người thân đã làm đơn xin giảm nhẹ chưa
- Có từng bị xử phạt hành chính về hành vi chiếm đoạt không
- Hoàn cảnh bị lừa, mắc nợ cụ thể

**Ngoài đồ thị:** điều kiện miễn trách nhiệm hình sự, miễn hình phạt; quan hệ gia đình giữa cháu và người bị hại có làm thay đổi gì không; Quy định về miễn trách nhiệm hình sự, miễn hình phạt (không có node).

## Q09 — một phần

**Câu hỏi:** Anh chị cho em hỏi với ạ, em trai em năm nay 17t bị bắt với tội tổ chức mua bán, sử dụng, tàng trữ ma tuý với số lượng là 30g, kịch khung khi xử án thì bị bao nhiêu năm tù ạ

**Kết luận:** Không trả lời được con số cuối cùng. (1) Loại ma túy chưa rõ: nếu 30g thuộc nhóm Heroine/Methamphetamine… thì tội mua bán trái phép chất ma túy ở khoản 3 Điều 251 (15–20 năm, với người đã thành niên); nếu là chất khác thể rắn: khoản 2 (7–15 năm); nếu là lá/hoa cần sa: khoản 1 (3–7 năm). (2) Em 17 tuổi phải chịu trách nhiệm hình sự, nhưng quy định về mức hình phạt cho người dưới 18 tuổi (BLHS Chương XII) không có trong đồ thị (đã bị bãi bỏ từ 01/01/2026, chuyển sang Luật Tư pháp người chưa thành niên) – ngoài đồ thị. Cần xác nhận.

**Căn cứ:**

- *BLHS, Điều 12, khoản 1* (`BLHS.12.k1`): «Người từ đủ 16 tuổi trở lên phải chịu trách nhiệm hình sự về mọi tội phạm, trừ những tội phạm mà Bộ luật này có quy định khác.»
- *BLHS, Điều 251, khoản 1* (`BLHS.251.k1`): «Người nào mua bán trái phép chất ma túy, thì bị phạt tù từ 03 năm đến 07 năm.»
- *BLHS, Điều 251, khoản 3* (`BLHS.251.k3`): «Phạm tội thuộc một trong các trường hợp sau đây, thì bị phạt tù từ 15 năm đến 20 năm:»
- *BLHS, Điều 251, khoản 3, điểm b* (`BLHS.251.k3.b`): «Heroine, Cocaine, Methamphetamine, Amphetamine, Ketamine, Fentanyl, MDMA hoặc XLR-11 có khối lượng từ 30 gam đến dưới 100 gam;»
- *BLHS, Điều 9, khoản 1, điểm d* (`BLHS.9.k1.d`): «Tội phạm đặc biệt nghiêm trọng là tội phạm có tính chất và mức độ nguy hiểm cho xã hội đặc biệt lớn mà mức cao nhất của khung hình phạt do Bộ luật này quy định đối với tội ấy là từ trên 15 năm tù đến 20 năm tù …»
- *BLHS, Điều 251, khoản 2* (`BLHS.251.k2`): «Phạm tội thuộc một trong các trường hợp sau đây, thì bị phạt tù từ 07 năm đến 15 năm:»
- *BLHS, Điều 251, khoản 2, điểm n* (`BLHS.251.k2.n`): «Các chất ma túy khác ở thể rắn có khối lượng từ 20 gam đến dưới 100 gam;»
- *BLHS, Điều 251, khoản 2, điểm k* (`BLHS.251.k2.k`): «Lá cây côca; lá khát (lá cây Catha edulis); lá, rễ, thân, cành, hoa, quả của cây cần sa hoặc bộ phận của cây khác có chứa chất ma túy do Chính phủ quy định có khối lượng từ 10 kilôgam đến dưới 25 kilôgam;»
- *BLHS, Điều 249, khoản 1* (`BLHS.249.k1`): «Người nào tàng trữ trái phép chất ma túy mà không nhằm mục đích mua bán, vận chuyển, sản xuất trái phép chất ma túy …»
- *BLHS, Điều 255, khoản 1* (`BLHS.255.k1`): «Người nào tổ chức sử dụng trái phép chất ma túy dưới bất kỳ hình thức nào, thì bị phạt tù từ 03 năm đến 07 năm.»

**Phân tích (các khẳng định):**

- [su_kien] Em trai 17 tuổi bị bắt về 'tổ chức mua bán, sử dụng, tàng trữ ma túy' 30g; câu hỏi không nói loại ma túy.
- [phap_ly] Người 17 tuổi phải chịu trách nhiệm hình sự về mọi tội phạm (chay.py: BLHS.12.k1 ĐÚNG). — căn cứ: BLHS.12.k1
- [phap_ly] Mua bán trái phép chất ma túy, không kể khối lượng, đã thuộc khoản 1 Điều 251: tù 03–07 năm (chay.py: khung tối thiểu BLHS.251.k1 ĐÚNG). — căn cứ: BLHS.251.k1
- [phap_ly] Nếu 30g là Heroine, Methamphetamine… (biến thể A): điểm b khoản 3 Điều 251, tù 15–20 năm, tội đặc biệt nghiêm trọng; mức cao nhất của khung là 20 năm. — căn cứ: BLHS.251.k3, BLHS.251.k3.b, BLHS.9.k1.d
- [phap_ly] Nếu là chất ma túy khác ở thể rắn (biến thể B): điểm n khoản 2 Điều 251, tù 07–15 năm. — căn cứ: BLHS.251.k2, BLHS.251.k2.n
- [phap_ly] Nếu là lá, hoa… cây cần sa (biến thể C): 30g dưới ngưỡng 10 kg của điểm k khoản 2, nên ở khoản 1 (03–07 năm), trừ khi có tình tiết khác của khoản 2 (có tổ chức, 02 lần trở lên, bán cho 02 người trở lên…). — căn cứ: BLHS.251.k2.k, BLHS.251.k1
- [phap_ly] Tàng trữ ma túy chỉ là tội riêng (Điều 249) khi không nhằm mục đích mua bán; nếu tàng trữ để bán thì chỉ xét theo Điều 251 (chay.py: BLHS.249 CHƯA RÕ vì không biết mục đích). — căn cứ: BLHS.249.k1
- [phap_ly] Nếu thực sự có hành vi tổ chức cho người khác sử dụng ma túy thì là tội riêng ở Điều 255, khoản 1 tù 03–07 năm (chay.py: BLHS.255 CHƯA RÕ vì câu hỏi không rõ). — căn cứ: BLHS.255.k1
- [nhan_dinh] Mức hình phạt cụ thể cho người phạm tội 17 tuổi: các điều về người dưới 18 tuổi phạm tội (BLHS Điều 90, 91, 101–103) không có nguyên văn trong đồ thị (node khong_co_trong_bo_nguon; Chương XII bị bãi bỏ theo Luật Tư pháp người chưa thành niên 59/2024/QH15, hiệu lực 01/01/2026). Vì vậy không thể nói 'kịch khung' với em là bao nhiêu năm. Ngoài đồ thị.

**Chuỗi lập luận (tóm tắt từ `chuoi/Q09.txt`):** chay.py --toi BLHS.251: phiếu chính (không rõ loại) → khung BLHS.251.k1, nhánh k2–k5 CHƯA RÕ; A (nhóm heroine 30g) → BLHS.251.k3 (điểm b ĐÚNG: 30 ≥ 30 và < 100), đặc biệt nghiêm trọng; B (khác thể rắn 30g) → BLHS.251.k2 (điểm n); C (cần sa 30g) → BLHS.251.k1. --toi BLHS.249: CHƯA RÕ (TC:nham_ban_van_chuyen_san_xuat_ma_tuy chưa rõ). --toi BLHS.255: CHƯA RÕ. --node BLHS.91 / BLHS.101: 'ngoài đồ thị (không có nguyên văn trong phạm vi)'. Bộ chạy không cảnh báo gì khi tuổi = 17 (xem nhận xét hệ thống).

**Chưa rõ / cần hỏi lại:**

- Loại chất ma túy (và kết quả giám định khối lượng, hàm lượng)
- Hành vi cụ thể: bán cho ai, bao nhiêu lần, có tổ chức cho người khác sử dụng không
- Ngày phạm tội (trước hay sau 01/01/2026, trước hay sau 01/07/2025 khi Điều 251 được sửa)
- Tiền án, tiền sự

**Ngoài đồ thị:** Luật Tư pháp người chưa thành niên 59/2024/QH15 (thay Chương XII BLHS) – mức hình phạt tối đa cho người từ đủ 16 đến dưới 18 tuổi; BLHS Điều 90, 91, 101–103 (không có trong bộ nguồn); Luật Tư pháp người chưa thành niên 59/2024/QH15.

## Q10 — một phần

**Câu hỏi:** Bạn A qhtd với trẻ vị thành niên chưa đủ 18 tuổi ( tạm gọi là B cụ thể là 14 tuổi ). Gia đình biết được muốn đâm đơn kiện A nhưng được biết B tự nguyện, k bị ép buộc. Nếu tiếp tục kiện thì mức án mà A phải chịu là gì ?

**Kết luận:** Phụ thuộc tuổi của A, câu hỏi không nói. Nếu A đủ 18 tuổi trở lên: tội giao cấu với người từ đủ 13 đến dưới 16 tuổi (Điều 145), dù B tự nguyện; khoản 1 phạt tù 01–05 năm, nặng hơn (03–10 năm, 07–15 năm) nếu có tình tiết như phạm tội 02 lần trở lên, làm B có thai… Nếu A dưới 18 tuổi: Điều 145 không áp dụng (đồ thị không có quy định nào khác cho trường hợp này). Khởi tố không phụ thuộc đơn của gia đình. Cần xác nhận.

**Căn cứ:**

- *BLHS, Điều 145, khoản 1* (`BLHS.145.k1`): «Người nào đủ 18 tuổi trở lên mà giao cấu hoặc thực hiện hành vi quan hệ tình dục khác với người từ đủ 13 tuổi đến dưới 16 tuổi, nếu không thuộc trường hợp quy định tại Điều 142 và Điều 144 của Bộ luật này, thì bị phạt tù từ 01 năm đến 05 năm.»
- *BLHS, Điều 142, khoản 1, điểm a* (`BLHS.142.k1.a`): «… trái với ý muốn của họ;»
- *BLHS, Điều 142, khoản 1, điểm b* (`BLHS.142.k1.b`): «Giao cấu hoặc thực hiện hành vi quan hệ tình dục khác với người dưới 13 tuổi.»
- *BLHS, Điều 144, khoản 1* (`BLHS.144.k1`): «… phải miễn cưỡng giao cấu hoặc miễn cưỡng thực hiện hành vi quan hệ tình dục khác …»
- *BLHS, Điều 145, khoản 2* (`BLHS.145.k2`): «Phạm tội thuộc một trong các trường hợp sau đây, thì bị phạt tù từ 03 năm đến 10 năm:»
- *BLHS, Điều 145, khoản 4* (`BLHS.145.k4`): «Người phạm tội còn có thể bị cấm đảm nhiệm chức vụ, cấm hành nghề hoặc làm công việc nhất định từ 01 năm đến 05 năm.»
- *BLTTHS, Điều 155, khoản 1* (`BLTTHS.155.k1`): «Chỉ được khởi tố vụ án hình sự về tội phạm quy định tại khoản 1 các điều 134, 135, 136, 138, 139, 141, 143, 155 và 156 của Bộ luật Hình sự khi có yêu cầu của bị hại …»

**Phân tích (các khẳng định):**

- [su_kien] A quan hệ tình dục với B 14 tuổi; B tự nguyện, không bị ép buộc; gia đình B muốn kiện. Tuổi của A không được nêu.
- [nhan_dinh] 'Quan hệ tình dục' được hiểu là giao cấu (HV:giao_cau). Nhận định, cần xác nhận.
- [phap_ly] Nếu A đủ 18 tuổi trở lên: giao cấu với người từ đủ 13 đến dưới 16 tuổi, không thuộc Điều 142, 144, bị phạt tù 01–05 năm (chay.py biến thể A 20 tuổi: cấu thành ĐÚNG, khung BLHS.145.k1, tội nghiêm trọng). Sự tự nguyện của B không loại trừ tội này. — căn cứ: BLHS.145.k1
- [phap_ly] Không phải hiếp dâm người dưới 16 tuổi: B 14 tuổi (không dưới 13) và không trái ý muốn, không dùng vũ lực (chay.py: BLHS.142 SAI). — căn cứ: BLHS.142.k1.a, BLHS.142.k1.b
- [phap_ly] Không phải cưỡng dâm (Điều 144) vì B không bị ép miễn cưỡng (phiếu ghi HV:cuong_ep_mien_cuong_giao_cau = false theo 'không bị ép buộc'). — căn cứ: BLHS.144.k1
- [phap_ly] Khung nặng hơn nếu có tình tiết khoản 2 (phạm tội 02 lần trở lên, làm nạn nhân có thai…): tù 03–10 năm; chay.py để CHƯA RÕ vì câu hỏi không nêu. Có thể bị cấm hành nghề, công việc nhất định 01–05 năm. — căn cứ: BLHS.145.k2, BLHS.145.k4
- [phap_ly] Nếu A dưới 18 tuổi (biến thể 17 tuổi): cấu thành Điều 145 SAI vì đòi người phạm tội đủ 18 tuổi trở lên. — căn cứ: BLHS.145.k1
- [phap_ly] Tội ở Điều 145 không nằm trong danh sách chỉ khởi tố theo yêu cầu bị hại (chay.py: BLTTHS.155.k1 SAI), nên việc gia đình 'kiện' hay rút đơn không quyết định việc khởi tố. — căn cứ: BLTTHS.155.k1

**Chuỗi lập luận (tóm tắt từ `chuoi/Q10.txt`):** chay.py --toi BLHS.145: phiếu chính (không có tuổi A) → cấu thành CHƯA RÕ (tuoi ≥ 18 chưa rõ); biến thể A 20 tuổi → ĐÚNG, khung BLHS.145.k1, nhánh k2, k3 CHƯA RÕ, tội nghiêm trọng; biến thể A 17 tuổi → SAI. 142 SAI (k1.a: trái ý muốn SAI; k1.b: dưới 13 SAI vì 14 tuổi). 144 SAI sau khi ghi 'không bị ép' (lần chạy đầu khi chưa ghi thì 144 và 145 cùng CHƯA RÕ). BLTTHS.155.k1 với khoản BLHS.145.k1: SAI.

**Chưa rõ / cần hỏi lại:**

- Tuổi của A tại thời điểm quan hệ
- Số lần quan hệ, B có thai không, A có trách nhiệm chăm sóc, giáo dục B không
- B có ở trong tình trạng lệ thuộc A hoặc quẫn bách không (Điều 144)
- Ngày xảy ra

**Ngoài đồ thị:** quy định áp dụng khi người thực hiện dưới 18 tuổi (Luật Tư pháp người chưa thành niên) và các tội khác ngoài phạm vi; Luật Tư pháp người chưa thành niên (nếu A dưới 18 tuổi).
