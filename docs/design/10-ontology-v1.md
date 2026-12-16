# Ontology v1 · Ngữ nghĩa luật hình sự

Chốt ngày 16/12/2026 theo D4. Đây là đặc tả để dựng mẫu. Chưa đánh giá độ bao phủ toàn bộ BLHS. Khi có khác biệt với ví dụ nháp 02–04, dùng đặc tả này cho lớp 2.

## Phạm vi và định danh

Tách phần dẫn, khoản và điểm chứa hành vi, điều kiện, ngoại lệ, định nghĩa, tình tiết hoặc hệ quả thành mệnh đề có nguồn. Giữ cả phần dẫn cần thiết khi đọc điểm. Đánh dấu đoạn chưa biểu diễn được và giữ nguyên văn ở lớp 1. Lớp 1 tiếp tục giữ văn bản, phiên bản, cấu trúc và dẫn chiếu.

- Concept có ID ổn định, loại, tên chuẩn, định nghĩa, bí danh đã duyệt. Chuẩn hóa NFC. Từ gần nghĩa chỉ giúp tìm ứng viên. Không gộp theo tên hay điểm embedding.
- Biến cục bộ như p, x định danh người và vật trong mẫu. Tách ID biến khỏi ID concept. Dùng lại x cho cùng vật. Khi chưa rõ đồng tham chiếu, giữ hai biến và đánh dấu chưa rõ. Tách dữ kiện vụ việc khỏi mẫu luật.
- Dùng cạnh trực tiếp cho quan hệ không phụ thuộc lần xảy ra. Dùng context_id để nhóm mệnh đề trong cùng nguồn. Khi một lần xảy ra có vai trò riêng, được tham chiếu lại, có trình tự hoặc quan hệ nhân quả, tạo EVENT. ACTION là loại hành vi, EVENT là lần xảy ra hoặc mẫu sự kiện.
- Mỗi khẳng định có ID, chủ thể, quan hệ, đối tượng, nguồn (phiên bản, điều, khoản, điểm nếu có, đoạn chứng cứ), phạm vi và cực tính. Một bộ ba có thể có nhiều bản ghi nguồn. Không gộp các bản ghi khác phạm vi, vai trò hay cực tính. Phân biệt phủ định tường minh và thiếu dữ kiện.
- References của node và cạnh là chỉ mục ngược sinh từ bản ghi nguồn, kể cả đề cập đơn lẻ. Khi dựng lại subgraph, lọc bản ghi theo nguồn trước khi lấy hai đầu cạnh. Quan hệ phân cấp do người biên soạn thêm phải có căn cứ và trạng thái duyệt riêng, không tự gán cho văn bản.

## Danh mục đóng

| Loại | Ý nghĩa |
|---|---|
| PERSON, ORGANIZATION | Cá nhân, tổ chức. Vai trò thay đổi theo sự kiện. |
| ACTION, EVENT, OBJECT | Loại hành vi, sự kiện, đối tượng |
| STATE, MENTAL_STATE | Trạng thái và trạng thái nhận thức |
| CHARACTERISTIC, LEGAL_CONCEPT | Tính chất và khái niệm pháp lý tách riêng. Ví dụ tính chất chuyên nghiệp và tái phạm. |
| METHOD, PURPOSE, CONSEQUENCE | Phương thức, mục đích, hậu quả |
| QUANTITY, TIME, LOCATION | Đại lượng, mốc hoặc khoảng thời gian, địa điểm |
| SANCTION, OBLIGATION | Chế tài, nghĩa vụ |

QUANTITY lưu đơn vị, toán tử, giá trị hoặc hai cận với cờ đóng/mở, phạm vi từng lần hoặc tổng và dấu ước lượng. TIME phân biệt mốc với thời lượng. Tuổi và giá giao dịch phải gắn đúng người hoặc giao dịch tại thời điểm xét.

Trong bảng dưới, người tham gia là PERSON hoặc ORGANIZATION. Đơn vị là node nguồn lớp 1. Dấu phẩy chỉ các lựa chọn. Mỗi tên quan hệ cùng dòng dùng chung miền và đích.

| Miền | Cạnh | Đích |
|---|---|---|
| Concept | IS_A | Concept rộng hơn cùng loại |
| Biến cục bộ | INSTANCE_OF | Concept cùng loại |
| EVENT | HAS_ACTION | ACTION |
| EVENT | HAS_ACTOR, HAS_VICTIM | Người tham gia |
| EVENT | HAS_OBJECT | OBJECT, người tham gia |
| Người tham gia | OWNS, POSSESSES, MANAGES | OBJECT |
| EVENT | HAS_METHOD | METHOD |
| EVENT | HAS_PURPOSE | PURPOSE |
| EVENT, người tham gia, OBJECT | HAS_STATE | STATE, MENTAL_STATE |
| EVENT, ACTION, người tham gia | HAS_CHARACTERISTIC | CHARACTERISTIC |
| EVENT | CAUSES | EVENT, CONSEQUENCE, STATE |
| EVENT | BEFORE | EVENT |
| EVENT, STATE, MENTAL_STATE, OBLIGATION, SANCTION | HAS_TIME | TIME |
| EVENT | AT_LOCATION | LOCATION |
| EVENT, OBJECT, người tham gia, CONSEQUENCE, SANCTION | HAS_VALUE | QUANTITY |
| Người tham gia | HAS_OBLIGATION | OBLIGATION |
| Đơn vị | HAS_SANCTION | SANCTION |
| Đơn vị | DESCRIBES | EVENT |
| Đơn vị | MENTIONS, REQUIRES | Concept hoặc biến cục bộ |
| Concept | DEFINED_IN | Đơn vị |

HAS_VALUE bắt buộc ghi đại lượng đo gì. HAS_STATE gắn với đúng người và mốc qua biến trạng thái cục bộ nếu trạng thái thay đổi. Dùng chiều ngược của BEFORE để hỏi sự kiện sau. Không suy ra CAUSES từ BEFORE.

## Giao tiếp với rule

Rule dùng ID mệnh đề và phép gán biến, giữ AND, OR, NOT, ngoại lệ và so sánh ở lớp 3. Ví dụ tự dựng cho cùng một mẫu, e1 và e2 cùng có HAS_ACTOR p và HAS_OBJECT x. Nếu phiếu xác định hai vật khác nhau thì phép gán x thất bại. Nếu thiếu thông tin đồng nhất hai vật, kết quả là chưa rõ. Không dùng số concept khớp làm kết luận.

## Kiểm thử và thay đổi

Dựng tay phần dẫn và điểm a, b khoản 1 Điều 172 và 174 từ [nguồn](../../experiments/exp01/src/blhs.txt). Giữ vị trí từng điểm. So với [CQ](07-cq-ontology-v1.md) và [mẫu trước](09-doi-chieu-10-don-vi.md).

1. Hợp nhất rồi tách theo từng nguồn. Tập mệnh đề và vị trí dẫn chiếu phải trùng với bản trước hợp nhất, không thêm hoặc mất cạnh.
2. Truy vấn concept chung phải tìm được cả hai khoản. Khi hỏi riêng phương thức của từng khoản, không mang phương thức từ khoản kia sang.
3. Dùng phiếu có hành vi hiện tại và sự kiện quá khứ. Đổi riêng người hoặc vật ở một sự kiện, kiểm tra rule không lấy dữ kiện chéo. Ghi riêng trường hợp chưa rõ.

Không thêm loại hoặc cạnh tự động. Ghi CQ thất bại, ví dụ và phản ví dụ, miền/đích đề xuất, ảnh hưởng tới dữ liệu cũ. Chủ dự án duyệt trước khi tăng phiên bản. Lưu kết quả chưa đạt kể cả khi chưa sửa schema.
