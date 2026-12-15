# 01. Tổng quan

Trạng thái: **nháp**.

## Mục tiêu
Trả lời câu hỏi về luật hình sự Việt Nam bằng **kết luận + căn cứ + chuỗi lập luận kiểm chứng được**. Mỗi câu trong câu trả lời phải trỏ về được một quy định, một sự kiện của câu hỏi, hoặc một phép tính.

## Vì sao cần đồ thị, và đồ thị không làm gì
- Đồ thị **không tự trả lời**. Nó gom đủ các mảnh luật cần dùng, kể cả mảnh nằm ở điều khác mà câu hỏi không nhắc tới.
- Suy luận do **code** làm, bằng biểu thức điều kiện (lớp 3).
- **LLM** chỉ đọc câu hỏi (chuyển thành sự kiện theo từ vựng lớp 2) và viết câu trả lời từ kết quả của code.

| Thành phần | Làm | Không làm |
|---|---|---|
| LLM | Điền phiếu sự kiện; đánh giá điều kiện định tính kèm lý do; viết câu trả lời | Chọn điều luật, cộng ngày, so ngưỡng, xếp khung |
| Đồ thị | Lưu 3 lớp; tìm ứng viên qua thực thể dùng chung, dẫn chiếu, khái niệm | Suy luận |
| Code | Chạy biểu thức điều kiện; tính ngưỡng, thời hạn, loại tội; kiểm tra câu trả lời | Hiểu ngôn ngữ tự nhiên |

## Ba kiểu "quy định nằm ở chỗ khác"
1. **Dẫn chiếu tường minh:** văn bản ghi số điều (173 k1 b liệt kê 168, 169…, 290).
2. **Dẫn chiếu qua khái niệm / thực thể:** không ghi số điều ("chưa được xoá án tích" → Điều 69–71; "đã bị kết án" nối 173, 175, 53).
3. **Áp dụng chung:** không có chữ nào nối tới nhưng luôn có hiệu lực (Điều 9, 12, 51, 52, 65).

## Phạm vi đề xuất (chờ chốt: N7)
**Làm:**
- BLHS, bắt đầu từ cụm tội xâm phạm sở hữu (168–175) và phần chung liên quan (9, 12, 17, 51–53, 65, 69–71).
- Định tội, định khung, phân loại tội, tuổi, án tích, tái phạm, tình tiết tăng nặng/giảm nhẹ: những phần có ngưỡng và danh sách rõ ràng.

**Không tự động hoá:**
- Quyết định mức hình phạt cụ thể trong khung (Tòa cân nhắc).
- Điều kiện định tính ("ảnh hưởng xấu đến an ninh, trật tự", nhân thân khi xét án treo): chỉ nêu ra và hỏi lại.

**Lưu ý:** luật thay đổi theo thời gian (BLHS sửa 2017, 2024, 2025), nên mỗi quy định cần ngày hiệu lực (N8).

## Vì sao BLHS hợp với cách này
- Ngưỡng tiền ghi bằng số; các điểm liệt kê rõ ràng.
- Điều 52 k1: "**Chỉ** các tình tiết sau đây mới là tình tiết tăng nặng", tức là danh sách đóng.
- Nghị quyết HĐTP có ví dụ cụ thể (NQ 04/2025 Đ4 k8: trộm xe máy 20 triệu), dùng được làm ca kiểm thử.
- Số liệu đo trên BLHS (từ legal-reasoner-vn, 2026-12-07): 877/877 khoản khung trích được mức hình phạt bằng regex; 53% điểm trong điều tội có con số; khoảng 24% là khái niệm pháp lý; 26% là sự kiện mô tả cần LLM đối chiếu.
