# exp02 · Thu thập ứng viên cho từ điển

Ngày 16/12/2026. Chạy thử cục bộ trên 10 DOCX của [khảo sát 11](../../docs/design/11-khao-sat-10-van-ban.md). Không gọi API mô hình. [24 mục hạt giống](../../docs/design/12-seed.json) vẫn ở trạng thái proposed. Không ghi vào đồ thị.

[Vòng 3 · Kiểm tra và phân luồng 1.084 tên](validation/README.md)

[Vòng 4 · Kiểm tra 546 tên còn lại và 55 cặp](adjudication/README.md)

## Vòng 2 · 16/12/2026

[100 nhãn và nguồn](audit/sample.csv) · [1.084 tên sau sửa](refined/candidates.csv) · [143 tên có cờ](refined/review.json) · [Thống kê](refined/summary.json)

Chọn ngẫu nhiên không hoàn lại bằng Random(42), 50/151 tên có cờ và 50/940 tên không cờ từ results. Codex xem ngữ cảnh lần xuất hiện đầu theo thứ tự tệp CSV, gán nhãn thủ công. Giữ nghĩa là cụm đủ rõ để đề xuất kiểu trong ontology v1.1. Xem lại gồm cụm cần phân tách, điều kiện hoặc vai trò chưa rõ. Nhiễu gồm câu dẫn và mảnh bị cắt sai. Chưa kiểm mọi nghĩa và chưa có duyệt chuyên gia. Chưa xác nhận cặp đồng nghĩa nào. Mẫu 14 và 18 cần so mốc thời gian trước khi gộp.

| Nhóm | Giữ | Xem lại | Nhiễu |
|---|---:|---:|---:|
| Có cờ | 37 | 9 | 4 |
| Không cờ | 32 | 13 | 5 |

Sửa biến dùng sai ở bộ lọc cụm lặp, tránh cắt giữa thẩm quyền và năng lực hành vi, tránh tách vế định nghĩa trước phủ định. Bổ sung mẫu lấy quyền thành phần, chủ thể của quyền, nội dung thẩm quyền, tài liệu, danh mục và thiệt hại. Các quy tắc có dùng các trường hợp đã biết. Kết quả trên mẫu hiệu chỉnh giữ cả 69 tên đề xuất và 22 tên xem lại, loại 9 tên nhiễu. Không dùng con số này để suy ra độ chính xác ngoài mẫu. Việc bỏ vế định nghĩa có phủ định có thể gây bỏ sót.

| Chỉ số | Ban đầu | Sau sửa |
|---|---:|---:|
| Tên | 1.091 | 1.084 |
| Cặp tên và dòng | 3.047 | 2.716 |
| Khớp tên seed | 15/23 | 23/23 |
| Tên có cờ | 151 | 143 |
| Dự toán nhóm 10 có cờ | 32.017 | 29.936 |

29 tên cũ bị loại và 22 tên mới được thêm. Khớp 23 tên không chứng minh chọn đúng 24 ID. Tổng dự trù mới gồm 18.496 input và 11.440 output. Các cờ tìm nhập nhằng về chữ và nguồn, chưa đủ để phát hiện nhiễu. Cần kiểm tra độc lập tên mới và nhóm không cờ trước khi tự động nạp. Không thay đổi seed.

## Kết quả vòng 1

- [3.047 cặp tên–dòng](results/mentions.csv) cho [1.091 tên](results/candidates.csv) sau NFC, chữ thường và chuẩn hóa khoảng trắng. 185 tên có nhiều dòng. 1.956 lượt vượt lần đầu vẫn giữ tham chiếu. Không thể suy từ đó ra số khái niệm đồng nghĩa.
- Tự phát hiện 15/23 tên trong seed, tương ứng 16 ID có thể tra cứu. Phạt tiền có hai ID. 1.076 tên còn lại chưa khớp chính xác. Có thể có biến thể và nhiễu.
- [Đối chứng dò theo tên](results/seed-hits.csv) có 5.592 cặp tên–dòng và thấy cả 23 tên. Tám tên bị bộ phát hiện độc lập bỏ qua gồm quyền sử dụng, quyền định đoạt, hội đồng định giá tài sản, văn bản yêu cầu định giá tài sản, các hình thức xử phạt chính, hành vi xâm phạm, thiệt hại và giải quyết tố giác, tin báo về tội phạm. Những lần dò trúng này có thể là một phần của cụm dài hơn.
- [151 tên ưu tiên rà soát](results/review.json) gồm 81 tên xuất hiện trong nhiều tệp, 77 tên gần chữ, một tên trùng nhiều ID. Các nhóm giao nhau. Cờ chỉ giúp chọn mẫu. Chưa có nhãn chuẩn để biết bao nhiêu trường hợp thực sự cần LLM. 940 tên còn lại cũng chưa được duyệt.

## Cách tạo và giới hạn

Dùng mốc LF của [chỉ mục](../../docs/design/11-chi-muc.csv), đối chiếu đầu dòng sau textutil và NFC. Quét tiêu đề tội danh, vế trước dấu hiệu định nghĩa, ngoặc kép, danh mục ngắn và cụm lặp có đầu từ chọn trước ở ít nhất bốn đơn vị. Tên dài, đơn âm tiết, cách viết không điển hình, danh sách lồng và câu tiếp diễn có thể bị bỏ sót. Cụm trong ví dụ có thể gây nhiễu. Đơn vị gần nhất là gợi ý để đọc lại tài liệu gốc.

So tên có ít nhất hai từ chung, tỷ lệ độ dài từ 0,76 và điểm SequenceMatcher từ 0,88. Không tự gộp. Ví dụ người phạm tội tự thú và người phạm tội đầu thú cần xem riêng. Không dùng embedding. Các tham số là lựa chọn cho thử nghiệm, chưa hiệu chỉnh. Duyệt cả mẫu không có cờ trước khi quyết định tự động hóa.

## Dự toán token

Đếm nội dung [hướng dẫn](results/prompt.txt) cộng JSON cô đọng bằng o200k_base. Mỗi tên có tối đa ba ứng viên gần chữ và một đoạn tối đa 220 ký tự mỗi tệp, thêm các dòng seed khác đã phát hiện. Khi đọc cần lấy thêm phần dẫn và các nguồn còn lại nếu thiếu. Ngân sách đầu ra giả định 80 token/tên. Chưa tính vỏ tin nhắn, suy luận, gọi lại hay bổ sung ngữ cảnh.

| Kịch bản | Lượt | Input | Output dự trù | Tổng |
|---|---:|---:|---:|---:|
| Toàn bộ, nhóm 10 | 110 | 87.272 | 87.280 | 174.552 |
| Ưu tiên, từng tên | 151 | 33.309 | 12.080 | 45.389 |
| Ưu tiên, nhóm 10 | 16 | 19.937 | 12.080 | 32.017 |

So hai dòng cuối để đo tác dụng gom nhóm. Dòng đầu xử lý nhiều tên hơn. [Thống kê từng tệp](results/summary.json) lưu per_doc theo thứ tự số tên riêng trong tệp và số cặp tên–dòng.

## Chạy lại

Trên macOS có textutil, từ thư mục này, dùng môi trường Python riêng. Lần đầu tiktoken có thể tải bảng mã công khai. Không gửi văn bản đi. Script ghi vào refined. Giữ results làm mốc vòng 1. Bước hai tái lập mẫu và nối nhãn cố định theo số thứ tự của mẫu gốc.

```sh
python3 -m pip install tiktoken==0.14.0
python3 survey.py
python3 audit/sample.py
```

Đã chạy lặp và so SHA của sáu tệp. Script kiểm tra mốc nguồn, sự hiện diện của từng thuật ngữ, chuẩn hóa Unicode, phủ định và ca trùng ID.
