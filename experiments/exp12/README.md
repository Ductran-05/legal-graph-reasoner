# Exp12 · Giá trị truy xuất của lớp 2

17/12/2026 · [Bảng tương tác](index.html) · [Thứ hạng theo từng điều](ranks.csv) · [Điểm tổng hợp](summary.json)

## Kết luận

Trên 24 câu chính, B → C tăng Recall@5 14,58 điểm phần trăm. C → D tăng 2,08 điểm, chỉ nhờ một điều ở câu 6503. C và D cùng tìm được 24/38 lượt điều tham chiếu trong top 10. Ưu tiên kiểm thử liên kết concept và cách diễn đạt trên mẫu mới. Chưa có bằng chứng đủ mạnh để mở rộng mạng quan hệ tự động. Chưa chấm suy luận lớp 3.

| Nhóm | Cấu hình | Recall@5 | Recall@10 | Precision@5 | MRR@10 |
|---|---|---:|---:|---:|---:|
| Sở hữu | A | 45,8% | 53,5% | 13,3% | 0,482 |
| Sở hữu | B | 49,3% | 55,6% | 15,0% | 0,477 |
| Sở hữu | C | 63,9% | 66,0% | 19,2% | 0,640 |
| Sở hữu | D | 66,0% | 66,0% | 20,0% | 0,656 |
| Phần chung | A | 79,2% | 80,3% | 19,1% | 0,848 |
| Phần chung | B | 77,7% | 80,3% | 18,2% | 0,820 |
| Phần chung | C | 82,2% | 84,8% | 19,1% | 0,907 |
| Phần chung | D | 82,2% | 84,8% | 19,1% | 0,907 |
| Tự thiết kế | A | 41,7% | 45,0% | 18,0% | 0,650 |
| Tự thiết kế | B | 36,7% | 50,0% | 16,0% | 0,667 |
| Tự thiết kế | C | 95,0% | 95,0% | 40,0% | 0,900 |
| Tự thiết kế | D | 95,0% | 95,0% | 40,0% | 0,950 |

## Đường truy xuất và nhiễu

- Câu 138, B đưa Điều 51 từ ngoài 10 lên hạng 2 qua NQ/2.17.b → NQ/2 → 51.1. C đưa Điều 173 từ hạng 7 lên 1 nhờ concept theft.
- Câu 6503, gợi ý làm giả → deceit đưa Điều 174 từ ngoài top 10 lên hạng 9. Liên kết deceit → fraud đẩy lên hạng 2 ở D. Điều 341 vẫn nằm ngoài top 10.
- Câu 8081, Điều 17 từ hạng 3 ở A xuống 8 ở B, 9 ở D. Câu 11896 mất Điều 175 khỏi top 10 khi thêm lớp 1.
- 24 câu chính có 120 vị trí top 5. Số vị trí ngoài phiếu ở A/B/C/D là 104/102/97/96. Đây là chỉ báo nhiễu. Không thể coi mọi điều ngoài phiếu là sai. changes.json liệt kê gain, loss và outside mới cho từng bước. results.json ghi điểm và nguồn từng thành phần.
- Đối chứng bổ sung sau khi đã xem điểm (diagnostic.py). Giữ B, tăng điểm cho các cụm neo trùng nguyên văn trên toàn kho đạt 57,6% Recall@5 ở nhóm chính. Giới hạn cụm neo theo phạm vi concept dựng tay đạt 59,7%. Thêm cách diễn đạt gợi ý đạt 63,9%. Một phần lợi ích đến từ tăng trọng số cụm từ và thu hẹp phạm vi. Kết quả chưa tách được hoàn toàn hiệu ứng của cấu trúc đồ thị.

## Dữ liệu và giới hạn

- Đọc 231 dòng questions.xlsx ở repo Agent-Graph-Rag. inventory.json lưu số điều phát hiện tự động, không gán luật mặc định cho số điều. Có 31 ứng viên có số 168–175 khi tính cả danh sách. Loại 11978, 8079 vì văn bản khác, 11950 vì ví dụ và 4 dòng chỉ nhắc trong danh sách lồng. Giữ 24 câu với 38 lượt điều BLHS tham chiếu. Nhóm phần chung chọn có chủ đích 22 câu với 32 lượt điều. 10 câu tự thiết kế có 21 lượt điều, chỉ thử cơ chế. Không dùng câu trả lời làm truy vấn, chỉ dùng cột question.
- Phiếu cases.json chọn điều được dẫn trực tiếp trong đáp án. Có thể gồm viện dẫn bổ trợ. Không xem danh sách lồng trong đoạn trích, điều của văn bản khác hoặc viện dẫn có dấu hiệu lỗi đánh máy là đích chính. Mẫu 138 không nhận số 73 trong đoạn đang giải thích Điều 173. Đây là quyết định gán nhãn cần xác nhận. Không xác minh hiệu lực pháp luật. Các diễn giải cần luật sư xác nhận.
- Người lập concept đã thấy tiêu đề, một số đoạn đáp án và biết phạm vi. Đây là thử nghiệm thăm dò, không phải kiểm thử mù. Không so trực tiếp với mốc 57% của hệ thống cũ vì khác mẫu, tập ứng viên và tiêu chí. Chưa chạy lại hệ thống cũ. Không dùng điểm để kết luận pháp lý hay ước lượng toàn bộ 231 câu.
- Lớp 1 dùng chỉ mục 11 để xác định đầu điều, đọc NFC từ exp01/src/blhs.txt (BLHS 135/VBHN-VPQH) và nq04.txt (NQ 04/2025/NQ-HĐTP). Tách lại khoản, điểm sau khi bỏ chú thích, sửa trường hợp dòng 1164. Có 410 mốc điều BLHS, loại Điều 292 có nhãn bãi bỏ, giữ 409 điều dự tuyển. NQ chỉ là đường dẫn phụ. 950 lượt DAN_CHIEU và 43 lượt HUONG_DAN. Rà mẫu 40 + 10 ở audit50.json, không đo độ bao phủ toàn văn. Các mẫu không bao quát dẫn chiếu ngầm, dải số hoặc tất cả ngoại lệ. Phạm vi của đoạn nối sau điểm cuối vẫn có thể sai.
- Lớp 2 là chỉ mục truy xuất thử nghiệm. 42 mục thủ công, 152 neo vào đơn vị bằng cụm từ và phạm vi điều đã chọn, 38 liên kết định hướng cần duyệt. Mỗi neo trỏ đến dòng ở layer1.json. Liên kết mở rộng và cách nói gợi ý không phải quan hệ pháp lý đã xác nhận hoặc đồng nghĩa tuyệt đối. Không nhập registry.

## Phép đo và tái lập

A chấm BM25 trên từng đơn vị với từ và cặp từ liền kề, k1 = 1,5 và b = 0,75. Dùng điểm lớn nhất của các đơn vị trong điều, chuẩn hóa theo điểm lớn nhất BLHS. B cộng thưởng khớp cùng cha và dẫn chiếu một bước từ dòng hoặc tổ tiên, giảm theo căn số đích. C cộng điểm khi nhận diện cụm neo hoặc cách diễn đạt gợi ý; mỗi concept lan tới các điều có cùng ID. D đi thêm tối đa một liên kết định hướng từ concept đã kích hoạt. Mỗi thành phần lấy điểm tốt nhất, không cộng lặp theo số lần nhắc. Chi tiết trọng số ở retrieve.py.

Tính trung bình đều theo câu. Recall@k là số điều trong phiếu xuất hiện ở k vị trí đầu chia số điều trong phiếu câu đó. Precision@5 chia số khớp cho 5. MRR@10 tính nghịch đảo vị trí khớp đầu tiên, bằng 0 nếu không có. Chấm ở cấp điều, đường đi lưu cả cấp khoản và điểm.

Chạy tại experiments/exp12 với Python 3.9+ và openpyxl. Cần bản questions.xlsx tại đường dẫn trong data.py. Không gọi API.

```sh
python3 labels.py && python3 parse.py && python3 concepts.py
python3 run.py && python3 checks.py
python3 diagnostic.py && python3 report.py
```

lock.json kiểm tra hash nguồn, mẫu và cấu hình A–D. initial/ lưu parser và điểm cấu hình đầu tiên. Sau lượt đầu đã sửa lỗi gán khoản cho cả danh sách khi chỉ điều đầu mang khoản. Số lượt DAN_CHIEU giảm từ 958 xuống 950. Không thay đổi điểm tổng hợp ở bất kỳ cấu hình nào. Đối chứng bổ sung không nằm trong khóa ban đầu.
