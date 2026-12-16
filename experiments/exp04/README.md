# exp04 · Từ điển hạt giống v1 RC1

16/12/2026. [Danh mục](entries.csv) · [JSON](seed-rc1.json) · [386 tên chờ xử lý](pending.csv) · [27 cặp](review.csv) · [287 dòng nguồn](evidence.csv) · [Thử truy xuất](probes.csv).

## Phạm vi

Giữ nguyên 24 mục C của seed ban đầu. Thêm 306 nhãn lấy nguyên tiêu đề tội danh từ BLHS và 32 thuật ngữ từ các vế giải thích ở BLHS Điều 8, 9, 17, BLTTHS Điều 4, BLDS Điều 20–21 và Luật XLVPHC Điều 2. Chỉ lấy mục thuộc shortlist, khớp mẫu, chưa có tên trong seed, loại cụm tên gọi bị cắt và danh sách người đồng phạm. Mã P-tệp-đơn vị là ID đề xuất trong phiên bản này. Chưa duyệt pháp lý. Với mục mới, evidence là dòng nguồn, có thể chỉ là phần dẫn. Tiêu đề dùng để định danh, chưa đủ để suy luận hay thay thế toàn bộ định nghĩa.

746 tên ban đầu có 22 tên trùng seed, 338 tên thêm và 386 tên chờ. Seed còn có hai nghĩa ứng viên cho phạt tiền nằm ngoài shortlist. Tổng cộng 361 tên, 362 ID đều proposed. Không tạo alias tự động. Hai cụm ở pending được đánh dấu trích lại, gồm quyền nhân dân và người được đại diện là cá nhân chết. Tệp entries lặp ID nếu có nhiều nguồn. Mã tệp và cách đếm dòng theo [khảo sát 11](../../docs/design/11-khao-sat-10-van-ban.md).

## Kiểm tra gần nghĩa

7 cặp còn mở từ exp03 và 20 cặp lấy bằng Random(16), mỗi dải 10 cặp từ new.csv, dưới 0,85 và từ 0,85 đến dưới 0,90. Dò toàn bộ lần xuất hiện mà exp02 đã ghi nhận, kiểm tra chuỗi trong DOCX và đọc chọn lọc ngữ cảnh. Đề xuất phân biệt nghĩa xem review.csv. Không xem đây là toàn bộ lần xuất hiện trong văn bản. Không đủ dữ liệu để ước lượng recall hay duyệt đồng nghĩa trên toàn bộ kho. Các nhận định pháp lý cần xác nhận.

## Thử cục bộ

Từ experiments/exp04, với môi trường exp03 đã có cache model và macOS textutil.

```sh
python3 build.py
python3 lookup.py "phạt tiền"
python3 lookup.py "phạt tiền" --doc 6
python3 lookup.py "lấy trộm tài sản"
python3 probes.py
```

index.npz gồm vectors chuẩn hóa, ids, names và docs. Dùng lại vector exp03 cho 360 tên, thêm vector phạt tiền trong extra.npy bằng cùng model. Tra đúng tên có thể ưu tiên tài liệu bằng --doc. Nếu không có tên trong tài liệu ưu tiên, trả ứng viên toàn kho. Nhánh vector tìm top 5 toàn kho. Không điền LINK. Đã kiểm tra NFC, hai ID phạt tiền, phân biệt tự thú với đầu thú và tra ngược mọi ID. Bốn truy vấn tạo tay đều có ID kỳ vọng ở hạng 1. Đây là phép thử truy xuất tên, chưa kiểm định tội danh hay khả năng trả lời câu hỏi thật.

Tiếp theo kiểm thử ghép từng đề cập trong phần dẫn và điểm a, b của khoản 1 Điều 172 và 174. Cần phân biệt loại hành vi với tên tội danh trước khi đưa vào rule.
