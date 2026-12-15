# Câu hỏi thiết kế còn mở

Khi một câu được trả lời: ghi quyết định vào [00-quyet-dinh.md](00-quyet-dinh.md) kèm ngày, rồi đánh dấu ở đây "→ Dx".

Ưu tiên: **N0–N4 trước**, vì các câu sau phụ thuộc vào chúng.

| # | Câu hỏi | Liên quan | Gợi ý hiện tại |
|---|---|---|---|
| N0 | Giữ những quyết định nào của legal-reasoner-vn (bảng trong 00)? | 00 | Giữ gần hết; xác nhận từng dòng |
| N1 | Lớp 2 tách tới mức nào: mỗi điểm → triplet, hay chỉ các điểm có điều kiện? Khái niệm pháp lý (KN) và tính chất (TC) có gộp không? | 02 | Mọi khoản/điểm có vai trò cấu thành, điều kiện, tình tiết |
| N2 | **Danh sách đóng** loại thực thể và quan hệ của lớp 2 là gì? Ai duyệt, thêm mới thế nào? | 02 | Bắt đầu từ bảng trong 02; thêm qua đề xuất + duyệt |
| N3 | Danh sách vai trò cuối cùng của khoản/điểm | 02 | Bảng nháp trong 02 |
| N4 | Có thêm `LOAI_TRU`, `SUY_RA`, `ap_dung_chung`, `kind: dinh_tinh` như đề xuất không? | 02, 04 | Có |
| N5 | Bộ chạy logic: tự viết, Prolog/Datalog, Catala, hay theo LegalRuleML? | 04 | Tự viết, mượn khái niệm LegalRuleML; đọc tài liệu trước |
| N6 | Gặp câu hỏi bộ quy tắc không xử lý được thì làm gì (chỉ truy xuất + LLM / từ chối / báo mức tin cậy)? | 01, 04 | |
| N7 | Phạm vi giai đoạn đầu: cụm 168–175 + phần chung? Có đưa Luật XLVPHC (cần cho "đã bị xử phạt VPHC") vào không? | 01 | Cụm sở hữu + phần chung; XLVPHC chỉ Điều 7 |
| N8 | Mô hình hoá ngày hiệu lực, sửa đổi của luật thế nào? | 02, 04 | Mỗi Khoan/Diem có khoảng hiệu lực |
| N9 | Mô hình LLM và embedding: giữ Qwen3-8B / GPT-4o-mini / bkai như hệ thống cũ để so công bằng, hay đổi? | 05 | Giữ cho thử nghiệm so sánh |
| N10 | "Đúng kết luận" định nghĩa thế nào, đáp án lấy từ đâu? | 05 | Trích kết luận từ đáp án luật sư |
| N11 | Lưu đồ thị bằng gì (networkx / SQLite / Neo4j / RDF)? | 02 | Quyết sau thử nghiệm; thử nghiệm dùng file YAML/JSON |
| N12 | Xác nhận với luật sư: tái phạm không được tính tăng nặng khi án tích đã là dấu hiệu định tội (52 k2) | 03 | Ghi "cần xác nhận" cho tới khi có ý kiến |
