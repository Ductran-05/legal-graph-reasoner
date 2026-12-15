# legal-graph-reasoner

Hỏi–đáp luật hình sự Việt Nam **có kết luận và chuỗi suy luận kiểm chứng được**, dựa trên đồ thị tri thức 3 lớp:

| Lớp | Node | Dùng để |
|---|---|---|
| 1 · Cấu trúc | điều, khoản, điểm, văn bản | trích dẫn chính xác, dẫn chiếu tường minh |
| 2 · Ngữ nghĩa | hành vi, đối tượng, chủ thể, sự kiện, trạng thái, tính chất, khái niệm (dùng chung) | liên kết qua điểm chung, khớp câu hỏi với luật |
| 3 · Logic | biểu thức điều kiện gắn vào khoản/điểm, dùng từ vựng của lớp 2 | code suy luận: VÀ/HOẶC, ngưỡng, thời hạn, loại trừ |

Phân vai: **LLM** đọc câu hỏi và viết câu trả lời; **đồ thị** tìm đủ các mảnh luật cần dùng; **code** chạy quy tắc và tính toán.

**Trạng thái:** thiết kế và nghiên cứu. Chưa có code.

## Đọc từ đâu
- Thiết kế: [docs/design/README.md](docs/design/README.md)
- Tài liệu nghiên cứu: [docs/research/tai-lieu.md](docs/research/tai-lieu.md)
- Ví dụ trực quan (mở bằng trình duyệt):
  - [examples/vi-du-3-lop-173-175-53.html](examples/vi-du-3-lop-173-175-53.html): subgraph nhỏ, bật/tắt từng lớp
  - [examples/vi-du-subgraph-dieu-173.html](examples/vi-du-subgraph-dieu-173.html): subgraph lớn quanh Điều 173 và ví dụ chạy 13 bước
