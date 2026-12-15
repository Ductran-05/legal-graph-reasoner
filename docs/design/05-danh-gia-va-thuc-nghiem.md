# 05. Đánh giá và thực nghiệm

Trạng thái: **nháp**.

## Mốc so sánh (hệ thống cũ, Agent-Graph-Rag)
- Trên 132 câu khó: graph đưa được khoảng **57%** điều chuẩn vào ứng viên; Qwen3-8B trích được khoảng **55%** trong số đó.
- Lần chạy 3 (187 câu): recall / precision điều luật trích dẫn 0,52 / 0,59.
- Graph cũ thiếu 5 điều do lỗi Unicode NFD (BLHS 33, 69; BLTTHS 446; XLVPHC 99, 101). Kết quả cũ được đo trên graph thiếu các điều này.

## Bộ dữ liệu
- 231 câu hỏi có đáp án luật sư (`Agent-Graph-Rag/data/raw/questions.xlsx`); 187 câu trích BLHS/BLTTHS.
- Ca kiểm thử cho quy tắc: ví dụ trong Nghị quyết HĐTP, ví dụ tự dựng có đáp án đã được kiểm.

## Thước đo
| Thước đo | Đo gì |
|---|---|
| Điều chuẩn trong ứng viên | Truy xuất (B2–B3), không cần LLM viết |
| Recall / precision trích dẫn | Câu trả lời trích đúng điều |
| **Đúng kết luận** | Khung, có/không phạm tội, tái phạm… so với đáp án luật sư. Cách định nghĩa: N10 |
| Tỉ lệ "chưa rõ" hợp lý | Hệ thống hỏi lại đúng chỗ, không đoán |
| Độ đúng phiếu sự kiện | LLM gán đúng node lớp 2 (N9) |

## Thử nghiệm nhỏ trước khi xây (đề xuất)
1. **Dựng tay** 3 lớp cho cụm Điều 168–175 và 9, 12, 17, 51–53, 69–71. Đếm thời gian và số node/cạnh để ước lượng chi phí cho toàn BLHS.
2. **Truy xuất:** lọc các câu trong bộ 231 câu liên quan tới cụm này. So "điều chuẩn trong ứng viên" với hệ thống cũ trên cùng câu.
3. **Phiếu sự kiện:** cho LLM điền phiếu bằng danh sách node đóng trên 20–30 câu; người chấm tay.
4. **Kết luận:** chạy biểu thức trên các câu đó; so với đáp án luật sư.

**Điểm dừng:** nếu bước 2 không vượt hệ thống cũ rõ ràng, xem lại lớp 2 trước khi làm tiếp.

## Mốc xây dựng (sau khi thử nghiệm đạt)
1. Lớp 1 cho toàn BLHS (parser đã sửa NFC).
2. Lớp 2: danh sách thực thể + tách triplet (LLM đề xuất, người duyệt) cho điều tội.
3. Lớp 3: trích tự động khung và ngưỡng; viết tay phần chung.
4. Luồng truy vấn + kiểm tra; chạy toàn bộ câu hỏi.
5. Mở rộng BLTTHS, THAHS.
