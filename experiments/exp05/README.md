# exp05 · Trích xuất thủ công Điều 172 và 174

16/12/2026. [Xem đồ thị tương tác](index.html) · [Dữ liệu hợp nhất](graph.json) · [Danh mục khái niệm](concepts.csv).

**Mục tiêu** kiểm tra khả năng lưu và khôi phục các mệnh đề theo nguồn khi dùng chung khái niệm. Đây là mẫu thủ công dành cho thiết kế. Các diễn giải pháp lý cần xác nhận. Chưa đo độ chính xác trích xuất tự động và chưa chạy bộ suy luận.

## Đầu vào và kết quả

Dùng [BLHS 135/VBHN-VPQH](../exp01/src/blhs.txt) dòng 1221–1241 và 1264–1286, [ontology](../../docs/design/12-ontology-v1.1.md) và [RC1](../exp04/seed-rc1.json). Đối chiếu cả 44 dòng với DOCX số 1 trong assets sau NFC. Bao gồm 2 tiêu đề, 10 khoản và 32 điểm. Sáu điểm bãi bỏ chỉ giữ vị trí.

- 131 node gồm 44 đơn vị gốc, 7 đích dẫn chiếu ngoài mẫu, 51 biến cục bộ và 29 khái niệm. 187 cạnh gồm cả cấu trúc và dẫn chiếu.
- 5 ID có sẵn gồm P-1-172, P-1-174, C0006, C0012, C0001. Hai tên tội danh không dùng làm ACTION. C0006 và C0012 là ứng viên khác nguồn, cần xác nhận trước khi dùng xuyên văn bản. 24 nhãn tmp/ là đề xuất ở phạm vi thử nghiệm, có cả cụm cần phân rã. Không cấp ID hay cập nhật RC1.
- Mở HTML cục bộ, chọn một concept rồi chọn từng nguồn. Mở phần JSON để xem cận giá trị. Chỉ mục là các nguồn của cạnh trực tiếp. Khi chấm rule phải lấy cả phần dẫn và các biến được tham chiếu.

## Extraction Schema v1 thử nghiệm

| Trường | Cách đọc |
|---|---|
| document, units | Số hiệu và phiên bản. Mỗi khóa là điều.khoản.điểm, giữ nguyên văn, dòng, cha và trạng thái bãi bỏ. |
| nodes | ID duy nhất, type, kind, name. Biến cục bộ có scope. Nguồn ngoài mẫu chỉ có ID, chưa nạp nội dung. |
| triples | id, subject, predicate, object, source, context, role, polarity. Đọc units[source] để lấy chứng cứ. Cạnh THUOC và DAN_CHIEU thuộc lớp 1. |
| branches, one_of | Gợi ý nhóm thay thế cho lớp 3. Điều kiện trong cùng điểm phải xét cùng nhau. Các cạnh REQUIRES riêng lẻ không tự biểu diễn phép VÀ. |
| HAS_VALUE | metric phân biệt trị giá tài sản và mức phạt tiền. measure là đơn vị. lower và upper kèm cờ đóng. null là thiếu cận. |
| HAS_TIME | months là hai cận sau khi đổi năm sang tháng. Giữ nguyên đơn vị gốc ở văn bản. |

ID cục bộ có tiền tố điều, khoản và điểm. Các biến người và vật của khoản 1 được tham chiếu lại trong các khoản khác cùng điều để biểu diễn mẫu chung. Sự kiện xử lý trước đó dùng HAS_OBJECT cho người chịu xử lý. Không coi người này là bên ra quyết định. Đây là lựa chọn mô hình hóa, cần kiểm tra vai trò riêng ở mẫu mới.

## Kiểm tra

Chạy trong thư mục này trên macOS với textutil.

```sh
python3 build.py
python3 check.py
```

Kiểm tra miền và đích của tập cạnh đã dùng, nguồn, ID, dẫn chiếu chéo, điểm bãi bỏ, cận khoảng, thời lượng tù và khôi phục [172](172.json) và [174](174.json) sau khi lọc nguồn. Kiểm tra HTML bằng Chrome headless trên cả 44 đơn vị và 29 mục chọn.

| Phép thử | Kết quả |
|---|---|
| Truy vấn hành vi chung | Cả hai khoản 1 dùng tmp/take. Phần dẫn 172.1 có HAS_CHARACTERISTIC, 174.1 có HAS_METHOD. |
| Cùng khoảng trị giá ở khoản 2 | Đúng 172.2.a và 174.2.c. |
| Truy vấn tmp/danger | Đúng 172.2.c và 174.2.d. |
| Thử các mốc 1.999.999, 2.000.000, 49.999.999, 50.000.000 | Nhánh cần điều kiện, nhánh khoảng, nhánh khoảng, ngoài hai nhánh khoản 1. Đây chỉ là kiểm tra số. |
| Khôi phục theo nguồn | Tập cạnh sau lọc trùng dữ liệu trước hợp nhất. |

## Giới hạn cần xử lý

Ca này không chứng minh tính đầy đủ của ontology. Các nhánh và cạnh do người thiết kế chọn bằng tay, nên phép khôi phục chỉ đo tính toàn vẹn. Chưa triển khai tất cả toán tử logic. Một số tổ hợp còn lưu nguyên cụm, nhất là các hình phạt bổ sung, thiên tai và dịch bệnh. Phủ định trong nhãn trạng thái giữ nguyên trong concept, polarity chỉ khẳng định sự hiện diện của trạng thái. Chưa gán vai nạn nhân và gia đình thành các biến riêng. Điều tiếp theo cần thử là yêu cầu LLM độc lập trích xuất cùng schema, so sánh từng nguồn và báo riêng lỗi gán vai, thiếu điều kiện, nhầm kiểu, sai cận.
