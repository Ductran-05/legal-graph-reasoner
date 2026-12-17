# exp15 · LLM viết lại câu hỏi lúc truy vấn, so với lớp 2

17/12/2026 · Claude Code. Đối chứng đề xuất sau exp14: nếu chỉ cần LLM viết lại câu hỏi bằng thuật ngữ luật thì lớp 2 có còn cần cho truy xuất không?

Cùng 56 câu, cùng bộ truy xuất và cách chấm của exp12. Thử nghiệm nội bộ, không dùng để kết luận pháp lý.

## Kết luận

- **Viết lại câu hỏi ngang lớp 2 dựng tay.** Nối cụm viết lại vào câu gốc, chỉ dùng lớp 1, Recall@5 nhóm chính đạt 64,6%, so với 66,0% của lớp 2 tay và 57,6% của lớp 2 tự dựng exp14. Mức tăng so với B là +15,3 điểm, CI95 [+4,2; +29,2].
- **Lớp 2 vẫn thêm được điểm khi đã viết lại câu hỏi.** Viết lại cộng lớp 2 tự dựng đạt 79,2%, cộng lớp 2 tay đạt 83,3%. Phần lớp 2 thêm vào sau khi đã viết lại: +14,6 [+4,2; +27,1] với bản tự dựng, +18,8 [+4,2; +35,4] với bản tay. Hai cách bổ sung cho nhau, không thay thế nhau.
- Chỉ dùng cụm viết lại, bỏ câu gốc dài, đạt 73,6%. Câu hỏi đời thường dài (trung bình 75 từ) làm nhiễu BM25.
- Nhóm phần chung ít phân biệt: mọi cấu hình nằm trong 77,7–83,7%.
- Luna từ chối đoán số điều khi không có tài liệu ("không truy cập được cơ sở dữ liệu luật"), nên không có mốc đoán trực tiếp.

## Recall@5 (trung bình theo câu)

| Cấu hình | 24 câu sở hữu | 22 câu phần chung | 10 câu tự thiết kế |
|---|---:|---:|---:|
| B · câu gốc, lớp 1 | 49,3 | 77,7 | 36,7 |
| Câu gốc + lớp 2 tự dựng exp14 (D) | 57,6 | 82,2 | 45,0 |
| Câu gốc + lớp 2 tay exp12 (D) | 66,0 | 82,2 | 95,0 |
| Câu gốc + cụm viết lại, lớp 1 | 64,6 | 79,2 | 53,3 |
| Chỉ cụm viết lại, lớp 1 | 73,6 | 80,3 | 48,3 |
| **Câu gốc + cụm viết lại + lớp 2 tự dựng** | **79,2** | 83,7 | 71,7 |
| Câu gốc + cụm viết lại + lớp 2 tay | 83,3 | 83,7 | 100,0 |

CI95 bootstrap 10.000 lần theo câu, nhóm chính:

| So sánh | Chênh | CI95 |
|---|---:|---|
| Viết lại − B | +15,3 | [+4,2; +29,2] |
| Viết lại − lớp 2 tay | −1,4 | [−17,4; +14,6] |
| Viết lại − lớp 2 tự dựng | +6,9 | [−4,2; +19,4] |
| Viết lại + lớp 2 tự dựng − viết lại | +14,6 | [+4,2; +27,1] |
| Viết lại + lớp 2 tay − viết lại | +18,8 | [+4,2; +35,4] |

Ví dụ cụm viết lại: câu 138 → "trộm cắp", "trả lại tiền", "tình tiết giảm nhẹ". Câu 6503 → "giả mạo chứng thư", "lừa đảo", "chứng thư bảo lãnh". Cấu hình nào cũng chưa đưa Điều 341 (làm giả tài liệu) vào top 5, vì 341 nằm ngoài 17 điều có lớp 2. Xem [results.json](results.json).

## Phương pháp

- `run.py lock` khoá mã, prompt và tệp so sánh. `run.py collect` gọi gpt-6-luna qua proxy TrollLLM, lô 8 câu, reasoning_effort minimal, gọi lại một lần nếu không dùng được. `run.py score` chấm ngoại tuyến, kiểm tra B và lớp 2 tay tái tạo đúng exp12.
- Viết lại: tối đa 12 cụm thuật ngữ cho mỗi câu, cấm ghi số điều. Code xoá mọi cụm "điều/khoản/điểm + số" còn sót. Truy vấn chính là câu gốc nối với các cụm.
- Các cấu hình đều được định nghĩa trong mã trước khi gọi API.
- 14 lượt gọi dùng được (7 viết lại, 7 đoán điều đều bị từ chối), proxy báo 20.474 total_tokens.

## Sai lệch và hạn chế

- **Lượt đầu (v1) hỏng do phía nhà cung cấp.** Prompt mở đầu "Bạn là trợ lý…" / "Bạn là chuyên gia…". Phần lớn phản hồi chỉ ghi "I am GPT-6-luna, developed by OpenAI.". Một phản hồi bằng tiếng Trung tự nhận "我是 Claude Code" (tôi là Claude Code) và từ chối. Lượt hai bỏ câu giao vai, giữ nguyên phần còn lại, khoá lại. Đã thấy điểm một phần của v1 (3/7 lô viết lại) trước khi sửa. Bản v1 lưu ở `v1-refusal/`.
- **Danh tính model qua proxy không đáng tin.** Cùng một tên model mà phản hồi tự nhận hai danh tính khác nhau. Điều này củng cố câu N9: cần gọi model trực tiếp để tái lập.
- **Không mù.** 56 câu đã dùng ở exp12–14. Người viết prompt đã biết kết quả exp12–14. Mẫu nhỏ, khoảng tin cậy rộng.
- Lớp 2 chỉ phủ 17 điều, còn viết lại câu hỏi tác động lên toàn bộ 409 điều. Chưa đo nhiễu ngoài phiếu.
