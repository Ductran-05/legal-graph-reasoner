# Exp23A/B/C · Hợp đồng dữ liệu giữa sự kiện và quy tắc, và bộ máy suy luận

Ngày 17/12/2026. Bản thử v0.1, cần xác nhận. Phạm vi là cấu trúc, liên kết, chứng cứ và một nhánh điều kiện. Bộ thực thi quy tắc ở mục 23C. Các ca đều giả lập, không dùng làm kết luận pháp lý. Chưa chốt công cụ logic hoặc thay đổi ontology.

## 23A · Phiếu sự kiện

[fact.schema.json](fact.schema.json) dùng JSON Schema 2020-12. Đọc [ca thiếu thông tin](cases/unknown.json) và [ca phủ định](cases/negative.json) trước. Mỗi phiếu chứa câu hỏi, các thực thể cục bộ, lần xảy ra và danh sách mệnh đề có ID. Khóa định danh đầy đủ là case_id cộng ID cục bộ. Tên người và vật chỉ có phạm vi trong phiếu.

| Thành phần | Ý nghĩa |
|---|---|
| event | Ngữ cảnh của lần xảy ra. Ngày chưa biết là null. |
| atom | Bộ ba theo ontology v1.1 hoặc phép đo trên vật thuộc lần xảy ra. |
| stated | TRUE hoặc FALSE, cần đoạn chứng cứ. FALSE là phủ định tường minh. |
| missing | UNKNOWN, không có đoạn chứng cứ, phải có câu hỏi bổ sung. |
| assessment | UNKNOWN, có đoạn chứng cứ, lý do chưa chắc và câu hỏi bổ sung. |
| span | start tính từ 0, end loại trừ, đếm ký tự Unicode sau NFC trên câu hỏi. |
| HAS_VALUE | Giá trị tài sản theo từng sự kiện, số nguyên VND. null khác 0. Dấu approximate dành cho ước lượng. |

Mẫu dùng ba ID từ exp12/layer2.json là theft, take và deceit. Chúng là ID cục bộ của đồ thị thử nghiệm. Khi nối với đồ thị khác cần ánh xạ có duyệt. Không sử dụng ID do mô hình tự tạo. Đầu vào retrieval chỉ lựa chọn rule để kiểm tra. Không lấy nội dung luật làm dữ kiện của vụ việc. Một đề xuất không có bằng chứng phải chuyển sang hàng rà hoặc hỏi lại.

## 23B · Quy tắc

[rule.schema.json](rule.schema.json) định nghĩa cây điều kiện đệ quy. [rules.json](rules.json) có hai mẫu trích từ tài sản DOCX số 1, BLHS Điều 173 khoản 1 dòng 1243 và Điều 174 khoản 1 dòng 1265. Trường source lưu SHA-256 của tệp, địa chỉ, dòng LF đếm từ 1 sau textutil và trích đoạn NFC nguyên văn kể cả ký hiệu chú thích. Kiểm tra thêm vị trí với exp12/layer1.json và concept với mentions cùng khoản. Khoảng giá trị trùng nhau không hợp nhất quy tắc.

| Cú pháp | Cách hiểu dự kiến ở exp23C |
|---|---|
| ATOM | Tìm mệnh đề sau khi gán biến, đúng lần xảy ra. Thiếu dữ kiện cho UNKNOWN. |
| RANGE | So khớp đại lượng, đơn vị và hai cờ cận. Số gần đúng chưa đủ căn cứ cho UNKNOWN. |
| DISTINCT | Hai thực thể đã xác minh khác nhau. Không suy từ hai tên nếu chưa rõ đồng tham chiếu. |
| AND, OR, NOT | Logic ba giá trị. AND gặp FALSE trả FALSE. OR gặp TRUE trả TRUE. NOT giữ UNKNOWN. |
| EXACTLY_ONE | Đúng duy nhất một nhánh. Có hai TRUE thì FALSE. Một TRUE kèm UNKNOWN vẫn chưa rõ. |
| CALL | Tham chiếu theo ID, cùng chữ ký biến. Kiểm tra đích và vòng kể cả trong ngoại lệ. |
| unless | Dự kiến kết hợp điều kiện chính với phủ định của tuyển các ngoại lệ. Danh sách rỗng không loại trừ. |

Tất cả các mẫu chỉ nhận diện nhánh, effect.kind luôn là branch_match_only. Chưa biểu diễn nhánh giá trị thấp, khung khác, phần chung, chế tài hoặc hiệu lực theo ngày. Không suy ra được tội danh, hình phạt hay việc miễn trách nhiệm khi nhánh cho TRUE hay FALSE. Ngày hiệu lực null là chưa xác minh. Các kết quả tương lai chỉ được dùng để kiểm thử điều kiện. Quy định bắt buộc, tùy nghi và kiểm soát dùng lại tình tiết cần thiết kế tiếp.

## Giao điểm và kiểm thử

[bindings.json](bindings.json) nối biến quy tắc với ID vụ việc. Cả bốn ca dùng cùng cách đặt ID, mỗi liên kết được phân giải lại trong phiếu tương ứng. Bộ kiểm tra vai trò dành riêng cho hai mẫu, đòi hỏi đã biết người thực hiện, chủ tài sản khác người thực hiện và vật cùng sự kiện. Trường hợp chưa rõ vai trò phải giữ lại để hỏi, không tính là điều kiện sai.

| Ca | Mẫu | Kỳ vọng nhánh |
|---|---|---|
| [lower](cases/lower.json) | 173.1 | TRUE tại cận dưới |
| [upper](cases/upper.json) | 174.1 | FALSE tại cận trên |
| [negative](cases/negative.json) | 174.1 | FALSE do phủ định |
| [unknown](cases/unknown.json) | 173.1 | UNKNOWN do thiếu thông tin |
| lower | 174.1 | UNKNOWN khi đổi quy tắc, dù cùng khoảng giá trị |

[expected.json](expected.json) được soạn tay để kiểm thử exp23C. Lần này chỉ kiểm tra liên kết của năm ca, chưa tính kết quả. [checks.json](checks.json) lưu danh sách kiểm tra.

Bộ kiểm tra chỉ xử lý một tập con của ontology. Đối chiếu số tiền dạng chữ số và đồng hoặc VND, phủ định đơn giản có từ không, khoảng đóng dưới mở trên. Chưa hiểu phủ định phức tạp, số tiền viết chữ, nhiều người đồng sở hữu hoặc chứng cứ mâu thuẫn. Từ chối mệnh đề trùng trong cùng ngữ cảnh để chuyển rà. Có đoạn khớp nguyên văn chưa chứng minh quan hệ ngữ nghĩa. Chẳng hạn trích đoạn có tên người chưa chứng minh đúng vai trò. Kiểm tra đồ thị gọi không chứng minh lời gọi có căn cứ pháp lý.

## 23C · Bộ máy suy luận

Ngày 17/12/2026, Claude Code. [engine.py](engine.py) là chương trình Python thuần, không gọi LLM, không đọc lời văn luật hay câu hỏi. Đầu vào là phiếu sự kiện, quy tắc và phép gán biến đã qua validate.py. Đầu ra là TRUE, FALSE hoặc UNKNOWN cho một nhánh, cây truy vết và danh sách dữ kiện còn thiếu.

Quy ước đã cài, cần xác nhận khi mở rộng:

- Thế giới mở. Không có dữ kiện thì UNKNOWN, không coi là FALSE.
- Concept chỉ khớp đúng ID. Không suy theft ra take.
- Chỉ dùng dữ kiện của đúng lần xảy ra gán cho $e.
- DISTINCT coi hai ID khác nhau trong cùng phiếu là hai thực thể khác nhau. Việc đồng tham chiếu phải giải quyết lúc lập phiếu. Giả định này được ghi vào truy vết.
- Số tiền gần đúng, khác đơn vị hoặc null cho UNKNOWN.
- unless: kết quả bằng when AND NOT(OR(ngoại lệ)).
- EXACTLY_ONE: hai TRUE thì FALSE. Một TRUE kèm UNKNOWN thì UNKNOWN.
- Mâu thuẫn TRUE/FALSE, gọi vòng (kể cả qua ngoại lệ) và quy tắc không tồn tại thì dừng với lỗi, không chọn bừa.
- Danh sách còn thiếu chỉ gồm lá UNKNOWN quyết định kết quả. Nhánh đã FALSE thì không hỏi thêm.

### Kết quả

| Bộ kiểm | Kết quả |
|---|---|
| 5 ca kỳ vọng soạn tay ở 23B ([run.py](run.py)) | 5/5 khớp cả kết quả khoảng giá trị và kết quả nhánh |
| Kiểm thử bổ sung ([test.py](test.py)) | 143/143 |
| Kiểm tra cấu trúc 23A/B (check.py) | 50/50, không đổi |
| Cố tình cài 8 lỗi vào bộ máy | 8/8 bị test.py bắt |

test.py gồm: bảng chân trị đầy đủ của AND, OR, NOT, EXACTLY_ONE (2–3 toán hạng), đối chiếu với định nghĩa độc lập (thử mọi cách lấp UNKNOWN). Ngoài ra có các biên 1.999.999, 2.000.000, 49.999.999 và 50.000.000, số gần đúng, khác đơn vị, dữ kiện của lần xảy ra khác, 7 tổ hợp unless, CALL lồng, gọi vòng trực tiếp, gián tiếp và qua ngoại lệ, mâu thuẫn, đảo vai trò, tính tất định. Có kiểm tra rằng thay lời câu hỏi hay lời văn luật không làm đổi kết quả.

Truy vết của 5 ca ở [traces.txt](traces.txt), bản đầy đủ ở results.json. Ví dụ ca thiếu thông tin cho UNKNOWN và hỏi lại hai điều: cách lấy và mục đích, và giá trị chiếc máy.

### Thay đổi cho exp24

- Biến chưa gán (None, ví dụ không rõ chủ tài sản) cho UNKNOWN ở ATOM, DISTINCT và RANGE. Thêm 5 kiểm thử, test.py đạt 148/148.
- validate.py đọc thêm số tiền dạng "13 triệu đồng", "1,3 triệu", "1 tỷ VNĐ" (parse_vnd). Không đọc số viết bằng chữ. check.py vẫn 50/50.

### Giới hạn

- Chỉ chứng minh phần giữa chạy đúng kỹ thuật trên 2 nhánh và 4 phiếu soạn tay. Chưa đo LLM lập phiếu hay soạn quy tắc.
- Kết quả TRUE chỉ là "khớp nhánh điều kiện", không phải kết luận tội danh. Mọi kết luận pháp lý cần xác nhận.
- Chưa có phân cấp concept, phép đếm, ngày tháng, hiệu lực theo thời gian, nhiều người đồng sở hữu, chọn quy tắc tự động.
- Câu hỏi bổ sung khi không có dữ kiện mới sinh máy móc theo mẫu.

## Tái lập trên macOS

Chạy trong thư mục này. Cần textutil, tệp DOCX của dự án và đầu ra exp12. Không gọi API LLM.

    python3 -m venv .venv
    .venv/bin/python -m pip install -r requirements.txt
    .venv/bin/python check.py
    .venv/bin/python run.py
    .venv/bin/python test.py

Sửa schemas.py rồi chạy python3 schemas.py để sinh lại hai schema. Sửa examples.py rồi chạy python3 examples.py để sinh lại mẫu. Khi thay phiên bản văn bản cần rà thủ công các ngưỡng và quyết định mô hình hóa trước khi tái tạo nguồn.
