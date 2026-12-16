# exp08 · Tách trích xuất theo khoản

Ngày 17/12/2026. Thử nghiệm ngoại tuyến trên hai điều BLHS 172 và 174 đã dùng để thiết kế cách biểu diễn. Đầu vào lấy text, parent, line, retired từ 44 đơn vị ở exp05. Không chuyển cạnh mẫu cho Luna. Các biến cục bộ, loại quan hệ và cách dựng sự kiện đã được thiết kế theo hai điều này. Chỉ score.py đọc cạnh mẫu để chấm.

- extract.py gửi từng khoản và điểm còn hiệu lực, đánh số dòng cục bộ. raw/ lưu phản hồi. Không chạy lại nếu đã có nội dung. Khi thiếu phản hồi, script gọi API có phí, cần requests và cấu hình trong .env.
- build.py đối chiếu chuỗi NFC không phân biệt hoa thường, cấp ID theo kiểu và tên, tra seed-rc1 của exp04. Nếu trùng tên hình phạt thì ưu tiên nghĩa có ghi BLHS. Không ghép đồng nghĩa tự động. Mọi ID draft vẫn chờ duyệt. Mảng HAS_TIME tính theo tháng, HAS_VALUE theo đồng và hai cờ đóng cận.
- normalize.py sửa cách tách cụm bằng mẫu ngôn ngữ viết sau khi xem đầu ra. Chế độ baseline bỏ qua các sửa đổi này. Cả hai đều dùng code để tạo cấu trúc, dẫn chiếu, vai và khoảng số từ các trường trích được.
- check.py kiểm tra tập con ontology dùng ở đây, nguồn, cận và biến cục bộ. Không kiểm chứng ý nghĩa pháp lý.
- score.py đối chiếu đa tập nguồn, chủ thể, quan hệ, đối tượng theo cách chấm exp07. Không chấm context, role, polarity hoặc logic kết hợp điều kiện. Số khớp là mức tái tạo bản dựng tay, chưa được luật sư xác nhận.

Chạy lại không gọi API từ thư mục exp08

```sh
python3 build.py --baseline && python3 score.py --baseline
python3 build.py && python3 check.py && python3 score.py
```

## Kết quả

| Phiên bản | Sinh | Khớp | Thiếu | Thừa | Khớp ngoài THUOC và DAN_CHIEU |
|---|---:|---:|---:|---:|---:|
| exp07 đã căn chỉnh | 110 | 81 | 106 | 29 | 39/129 |
| exp08 baseline | 179 | 160 | 27 | 19 | 102/129 |
| exp08 sau chuẩn hóa | 188 | 187 | 0 | 1 | 129/129 |

Khớp toàn bộ cạnh trên 43/44 đơn vị sau chuẩn hóa. Ở 174.1.b Luna dùng kết án cho cả past và prior_action. Code vì thế thêm MENTIONS tới concept kết án ngoài HAS_ACTION của sự kiện quá khứ. Cạnh thừa vẫn hiện diện trong graph.json. Kiểm tra kiểu và chuỗi nguồn không phát hiện được lỗi vai này.

Tập thử cuối có 5 ID seed và 24 ID dự thảo, trong đó 11 dự thảo xuất hiện ở cả hai điều. 14 ID dùng chung nếu tính cả seed. Không cập nhật kho chính. baseline/ lưu kết quả trước khi sửa các mẫu Đã bị, Gây, cụm sau là, mục đích, tái phạm, cách thức và lựa chọn hình phạt. Không dùng số đo sau hiệu chỉnh làm ước lượng cho điều mới.

Bốn phản hồi rỗng trong incomplete/ gồm hai lượt giới hạn 2400 và hai lượt giới hạn 6000 token đầu ra. Khoản 3 Điều 172 dùng lại đầu ra khoản 3 Điều 174 sau khi kiểm tra toàn bộ đầu vào giống nhau. Các phản hồi dùng được đặt reasoning_effort low, riêng 174.1 thử lại minimal. Tổng total_tokens của 13 phản hồi API lưu được là 44.303, không bao gồm yêu cầu bị ngắt chưa có phản hồi. Nhà cung cấp còn báo cache riêng nên không suy ra số tiền từ tổng này.
