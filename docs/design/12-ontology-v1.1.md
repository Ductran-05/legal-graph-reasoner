# Ontology v1.1 và từ điển khái niệm

D5 ngày 16/12/2026 mở rộng [v1](10-ontology-v1.md). Các quy tắc định danh, ngữ cảnh, phủ định và nguồn ở v1 tiếp tục áp dụng. Phạm vi thử dựa trên [10 văn bản](11-khao-sat-10-van-ban.md).

## Phần mở rộng

CATEGORY định danh một danh mục. RIGHT định danh quyền khi cần nêu thành phần hoặc chủ thể. scope là trường cấu trúc ghi phạm vi văn bản, đơn vị được hướng dẫn và điều kiện nếu có. provision_role là nhãn đoạn lớp 1, có thể gắn nhiều giá trị như định nghĩa, liệt kê, hướng dẫn, ví dụ. Không đưa ví dụ vào rule chung. N3 về toàn bộ vai trò vẫn mở.

| Cạnh | Miền → đích | Kiểm tra |
|---|---|---|
| MEMBER_OF | Concept → CATEGORY | Một cạnh cho mỗi tư cách thành viên. Điều kiện nằm trên mệnh đề tương ứng. Tra ngược để liệt kê. |
| PART_OF | Concept → Concept tổng thể | Quyền thành phần có thể nối tới quyền tổng thể. Không suy ra IS_A. |
| HAS_RIGHT | PERSON hoặc ORGANIZATION → RIGHT hoặc EVENT | Dùng EVENT nếu cần nêu hành vi được phép. |
| HAS_AUTHORITY | PERSON hoặc ORGANIZATION → EVENT | Không suy thẩm quyền từ việc tham gia hoặc tiếp nhận. |
| HAS_RECIPIENT | EVENT → PERSON hoặc ORGANIZATION | Giữ bên nhận riêng với bên thực hiện. |

## Concept Registry v1

[Từ điển hạt giống](12-seed.json) lưu ứng viên. Mỗi ID ổn định chỉ một nghĩa dự kiến. gloss là ghi chú phân biệt, cần xác nhận. aliases chỉ nhận cách gọi đã duyệt. references lưu lần xuất hiện kèm vị trí nguồn. Vị trí xuất hiện không tự xác định phạm vi áp dụng. Tên văn bản lấy theo số hiệu trong bộ dữ liệu. Dòng đếm từ 1 theo LF sau textutil, NFC. Không tạo concept toàn cục cho tên người trong ví dụ hoặc biến từng sự kiện.

1. Chuẩn hóa NFC và khoảng trắng, tìm theo tên và alias. Giữ phủ định. Tìm gần nghĩa chỉ bổ sung ứng viên.
2. So loại, nghĩa, ngữ cảnh, nguồn và phạm vi. Chỉ LINK khi có một ứng viên đã duyệt phù hợp. Nếu mơ hồ trả AMBIGUOUS cùng các ID. Nếu chưa có nghĩa tương ứng, trả NEW kèm bằng chứng. Mục proposed khớp được đưa ra duyệt bằng ID hiện có, không tạo thêm bản sao.
3. Trước khi cấp ID, tra lại cả hàng đợi. Duyệt nghĩa và alias riêng. Khi hợp nhất giữ chuyển hướng ID cũ, bảo toàn mọi nguồn và điều kiện. Mọi cạnh phải qua kiểm tra miền, đích và nguồn.

## Ca kiểm tra đầu tiên

- Tra phạt tiền không cho biết nguồn phải trả hai ứng viên. Trong BLHS, hai điểm tham chiếu cùng một ID nhưng khác danh mục. Điều kiện riêng của khoản 2 không được truyền sang khoản 1. Đối chiếu mẫu 1 và 6 của báo cáo 11.
- Tra quyền sử dụng trong BLDS Điều 158 phải giữ vai trò thành phần. Không dùng chuỗi con trong văn bản khác để tự tạo liên kết.
- Thử tiếp với khoản 1 Điều 172 và 174 BLHS. Đánh dấu từng đề cập trước, so kết quả tìm ID với nhãn tay, kiểm tra gộp nhầm và bỏ sót riêng. Chỉ sau đó dựng subgraph và thử khôi phục từng nguồn.
