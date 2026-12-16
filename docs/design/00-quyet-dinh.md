# Quyết định

Mỗi mục: mã, ngày, quyết định, lý do. Không xoá mục cũ; khi thay thì ghi "thay bởi Dx".

## Đã chốt

- **D1 (2026-12-15)** Dự án **độc lập** với legal-reasoner-vn và Agent-Graph-Rag. Chỉ kế thừa có chọn lọc thiết kế, dữ liệu và bộ chấm (xem [06-ke-thua.md](06-ke-thua.md)); không sửa hai repo đó.
- **D2 (2026-12-15)** Giả thuyết làm việc: **đồ thị tri thức 3 lớp** (cấu trúc, ngữ nghĩa, logic), mô tả ở [02-mo-hinh-3-lop.md](02-mo-hinh-3-lop.md). Đây là giả thuyết cần kiểm bằng thử nghiệm, không phải kết luận.
  - Lý do: đồ thị chỉ có cấu trúc + dẫn chiếu bỏ sót các quy định liên quan mà không ghi số điều (ví dụ Điều 53 với Điều 173); đồ thị chỉ có triplet không giữ được logic VÀ/HOẶC, ngưỡng, ngoại lệ.
- **D3 (2026-12-15)** **Thiết kế và nghiên cứu trước khi xây dựng.** Chỉ viết code sản phẩm khi người dùng đồng ý.

- **D4 (2026-12-16)** Chốt [Ontology v1](10-ontology-v1.md) cho N1–N2. Dùng concept chung, nguồn trên từng mệnh đề, nhóm theo ngữ cảnh và tạo node sự kiện khi cần tham chiếu riêng. Mẫu 09 cho thấy nguồn phân biệt được các đơn vị, còn thuộc tính cùng nguồn có thể bị ghép sai. B có mã nhóm và D ngang nhau khi biết nhóm. Chuyển sang dựng mẫu trực tiếp theo yêu cầu chủ dự án.

- **D5 (2026-12-16)** Chốt [Ontology v1.1](12-ontology-v1.1.md) mở rộng D4 sau khảo sát 10 văn bản. Thêm quan hệ danh mục, thành phần, quyền, thẩm quyền và bên nhận để phân biệt vai trò theo nguồn. Tách phạm vi và nhãn đoạn khỏi ID khái niệm. Các mục từ hạt giống chờ duyệt riêng.

## Kế thừa từ legal-reasoner-vn: CHỜ XÁC NHẬN

Các quyết định Q1–Q16 trong `~/workspace/legal-reasoner-vn/design/00-quyet-dinh-chot.md` (2026-12-07). Đề xuất giữ các ý sau, cần người dùng xác nhận từng ý (câu N0 trong [cau-hoi-mo.md](cau-hoi-mo.md)):

| Đề xuất | Nguồn | Ghi chú |
|---|---|---|
| Sản phẩm cuối là câu trả lời có kết luận + căn cứ + phân tích, không dừng ở tìm đúng điều | Q1 | Lỗi chính của hệ thống cũ là áp dụng sai |
| LLM hiểu ngôn ngữ và viết; code tính và áp dụng quy tắc; đồ thị giữ cấu trúc và liên kết | Q2 | Trùng với D2 |
| Giữ node Điều, thêm Khoản/Điểm; mỗi khoản/điểm có vai trò | Q6, Q7 | Thành lớp 1 |
| Từ điển khái niệm có cách gọi khác | Q8 | Thành một phần của lớp 2 |
| Văn bản hướng dẫn gắn vào khoản/điểm | Q9 | |
| Một lần gọi LLM điền phiếu phân tích câu hỏi theo khuôn cố định | Q10 | Ở đây: phiếu dùng từ vựng lớp 2 |
| Logic ba giá trị đúng / sai / chưa rõ; không đoán | Q12 | |
| Điều kiện định tính gắn nhãn, LLM quyết kèm lý do | Q13 | |
| Phân biệt hệ quả bắt buộc / tuỳ nghi | Q14 | |
| Câu trả lời qua bước kiểm tra bằng code | Q15 | |
| Xây theo mốc nhỏ, mốc nào cũng đo; có điểm dừng sau mốc truy xuất | Q16 | |
| Đo trên cùng bộ câu hỏi với Agent-Graph-Rag để so trực tiếp | Q5 | |
| Mô hình, embedding: Qwen3-8B trên Kaggle, GPT-4o-mini dựng dữ liệu, bkai bi-encoder | kế thừa của legal-reasoner-vn, chính nó cũng chưa xác nhận (M1) | Câu N9 |
