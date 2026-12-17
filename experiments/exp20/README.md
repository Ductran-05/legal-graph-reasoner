# Exp20 · Tách lựa chọn ứng viên và xếp hạng

Ngày 17/12/2026. Thử nghiệm ngoại tuyến trên 31 câu exp17 đã xem. Giữ nguyên cụm viết lại, dữ liệu và trọng số exp19. Nhãn AI exp18B cần xác nhận. Đây là phân tích hậu nghiệm, chưa kiểm định trên mẫu mới.

## Xếp lại 10 ứng viên

B dùng BM25, cấu trúc và dẫn chiếu lớp 1. C cộng điểm khớp concept trực tiếp. D cộng thêm điểm truyền theo cạnh. B10_C và B10_D chỉ cho phép các điều trong top 10 của B, giữ nguyên thứ tự phá hòa theo chỉ mục như exp17. Thực nghiệm tính điểm toàn kho rồi lọc, không đo tốc độ triển khai.

| Phương án | Recall@3 | Recall@5 | Recall@10 | MRR@10 |
|---|---:|---:|---:|---:|
| B |52,69%|59,14%|63,98%|57,72%|
| C toàn kho |53,23%|63,98%|63,98%|59,78%|
| D toàn kho |53,23%|63,98%|63,98%|59,78%|
| B10_C |57,53%|63,98%|63,98%|60,75%|
| B10_D |57,53%|63,98%|63,98%|60,75%|

Mỗi câu có trọng số như nhau. Dùng mọi REQUIRED, tính 11 cặp ngoài BLHS và 2 cặp tạm giữ là trượt. B10_C đưa cả 31 cặp mục tiêu có mặt trong top 10 B vào top 5, chạm trần tập ứng viên. So với B, hai câu tăng Recall@5 là 7614 và 5154, 29 câu ngang điểm. So với D toàn kho, không câu nào đổi Recall@5. Recall@3 tăng nhờ 12290 (BLHS:134 từ hạng 5 lên 3) và 7081 (BLHS:123 từ 4 lên 2). Cả hai điều đã ở top 3 của B. Các phép đo trên bốn bộ lọc nhãn khác có trong report.json.

## Độ phủ trước khi xếp lại

| Tập ứng viên | Số điều trung bình | Cặp tìm thấy / 50 | Recall trung bình theo câu |
|---|---:|---:|---:|
| B10 |10|31|63,98%|
| B20 |20|32|67,20%|
| B30 |30|33|70,43%|
| B50 |50|33|70,43%|
| B100 |100|34|72,04%|
| B lấy đúng bằng kích thước union_C từng câu |16,71|32|67,20%|
| union_C · B10 hợp các điều có concept trực tiếp |16,71|34|72,04%|
| union_D · thêm điều nhận điểm cạnh |17,06|34|72,04%|

Ở cùng số ứng viên, union_C hơn B ở 5945 và 207. B đã tìm được mục tiêu bổ sung của 6131 khi lấy 27 điều. Số ứng viên bằng nhau không đảm bảo chi phí tính toán giống nhau.

| Câu | Mục tiêu | Hạng B | Hạng trong union_C sau cộng điểm C |
|---|---|---:|---:|
|6131|BLHS:123|19|12|
|5945|BLHS:123|158|16|
|207|BLHS:125|30|13|
|7519|BLHS:9|280|ngoài tập|
|5945|BLHS:15|94|ngoài tập|
|1440|BLHS:65|110|ngoài tập|

Chỉ có 3/6 cặp BLHS bị bỏ sót được bổ sung. Cả ba vẫn ở dưới top 10. Với phép cộng điểm không âm hiện tại, mọi ứng viên ngoài union_C giữ nguyên điểm B và đã đứng sau ít nhất 10 ứng viên. Vì vậy lọc union_C rồi xếp theo C tất yếu cho cùng top 10 với C toàn kho. Muốn tận dụng phần mở rộng cần thử tín hiệu xếp hạng khác.

## Tái lập

Chạy python3 run.py rồi python3 check.py trong thư mục này. Dùng môi trường exp19 với openpyxl và workbook gốc. Chương trình kiểm tra khóa exp17, top 10 B/C/D từng câu, điểm exp19 và tính lại độ phủ dựa trên các nút kích hoạt. Không gọi API.

- audit.csv tóm tắt 31 câu. Cột added và missing tính với union_C, ba cột cuối là top 5.
- targets.csv có hạng từng cặp trong mỗi phương án, ô trống nếu vắng mặt.
- cases.json lưu top 10, tập hợp ứng viên trực tiếp và chênh lệch Recall@5 theo câu so với B.
- report.json lưu chỉ số theo từng bộ nhãn. Trong ranking, hậu tố _C hoặc _D chỉ cách xếp điểm trên tập đứng trước. coverage đo độ phủ trước khi xếp.

Đề xuất giữ B10_C làm đối chứng gọn, thử xếp union_C theo độ phù hợp giữa tình huống gốc và đơn vị luật, khóa cách chấm trước khi kiểm tra trên câu mới đã loại trùng. Theo dõi riêng độ phủ và Recall@5 để phát hiện trường hợp đã tìm được nhưng xếp quá thấp.
