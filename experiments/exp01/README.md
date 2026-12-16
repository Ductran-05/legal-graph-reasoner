# exp01 · Dựng đồ thị và truy vấn tách biệt

Ngày: 2026-12-15. Code ở đây là **code thử nghiệm** (người dùng cho phép 2026-12-15), không phải code sản phẩm.

## Mục tiêu
Xem thiết kế 3 lớp (docs/design 02–04) trả lời câu hỏi thật ra sao, khi bước dựng đồ thị và bước truy vấn **không biết gì về nhau** ngoài file đồ thị đã khoá.
Chưa có đáp án chuẩn: chỉ đánh giá (1) trích dẫn có đúng nguyên văn và vị trí không, (2) khẳng định nào không có trích dẫn (xem như bịa), (3) chỗ nào đồ thị thiếu, (4) chuỗi lập luận có hợp lý không (người dùng/luật sư đọc).

## Giao thức
| Bước | Ai | Được đọc | Không được đọc | Ra |
|---|---|---|---|---|
| 0 · Chọn | Claude (phiên chính) | bộ câu hỏi, nguồn luật | | `pham-vi.md`, `_an/cau-hoi.json` |
| 1 · Dựng | agent dựng (agent con) | `pham-vi.md`, `src/`, `docs/design/` | `_an/`, `assets/`, `2-truy-van/`, repo Agent-Graph-Rag | `1-dung/` |
| khoá | Claude | | | sha256 của `1-dung/` trong `KHOA.txt` |
| 2 · Truy vấn | agent truy vấn (agent con) | `1-dung/` (chỉ đọc + chạy), `_an/cau-hoi.json` | `src/`, `assets/`, mọi văn bản luật ngoài đồ thị | `2-truy-van/` |
| 3 · Kiểm | Claude, bằng script | tất cả | | `3-kiem/` |

Quy tắc trả lời: mọi khẳng định pháp lý phải kèm trích dẫn nguyên văn lấy từ node của đồ thị, ghi đơn vị (văn bản, điều, khoản, điểm). Khẳng định không có trích dẫn = bịa.
Không sửa đồ thị trong lúc truy vấn. Lỗi tìm thấy chỉ sửa ở vòng sau (exp02).

## Câu hỏi
10 câu chọn từ sheet "Hình sự" của `assets/…/Bộ câu hỏi.xlsx` (STT 1, 12, 27, 36, 66, 117, 141, 142, 149, 22). Tiêu chí: hỏi nội dung luật hình sự (không chỉ thủ tục), đa dạng chủ đề.
