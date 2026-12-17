# exp17 · Kiểm thử mù pipeline exp16 trên Chương XIV BLHS

17/12/2026 · Claude Code. Pipeline exp16 v2 được đóng băng (kiểm tra hash `exp16/pipeline.py`) rồi chạy trên phạm vi và câu hỏi mới: Điều 123–156 (tội xâm phạm tính mạng, sức khoẻ, nhân phẩm, danh dự) và 9 điều phần chung như exp12. Không có bước chỉnh nào sau khi xem điểm.

Thử nghiệm nội bộ. Không dùng để kết luận pháp lý.

## Kết luận

- **Lớp 2 tự dựng có ích theo cùng chiều với tập phát triển, nhưng mức tăng nhỏ hơn.** Ở mọi cặp so sánh, thêm lớp 2 đều làm Recall@5 tăng. Theo thước đo chốt trước (mọi điều chuẩn), chỉ một cặp có khoảng tin cậy không chạm 0.
- **Trong phạm vi lớp 2 phủ, lợi ích rõ hơn** (phân tích bổ sung sau khi xem điểm): viết lại + lớp 2 so với B là +17,1 [+2,9; +32,9], lớp 2 thêm sau viết lại là +14,5 [+1,6; +29,0].
- **Viết lại câu hỏi không tổng quát hoá như ở tập phát triển.** Nối cụm viết lại vào câu gốc chỉ thêm +0,4 điểm (dev: +15,3). Dùng riêng cụm viết lại, bỏ câu gốc dài, tốt hơn: 48,7% so với 39,0%.
- **Cấu hình tốt nhất:** chỉ dùng cụm viết lại + lớp 2 tự dựng, đạt 53,0% (B: 38,6%).

## Dữ liệu và nhãn

Gán nhãn bằng `label.py` trước khi pipeline chạy, khoá ở `labels-lock.json`. Không đọc nội dung câu hỏi khi chọn mẫu.

- Lấy các câu chưa dùng ở exp12–16, đáp án nhắc ít nhất một điều 123–156, không nhắc 168–175, có cụm "bộ luật hình sự" và không nhắc văn bản khác (BLTTHS, BLDS, Luật XLVPHC, nghị định, Luật Đất đai, Luật HN&GĐ, BLLĐ).
- Điều chuẩn là mọi số điều BLHS còn hiệu lực xuất hiện trong đáp án. Kết quả: 31 câu, 89 lượt điều, trung bình 2,9 điều/câu.
- Chỉ 53/89 lượt điều nằm trong phạm vi lớp 2. Phần còn lại gồm Điều 2, 3 (nguyên tắc), 319 và các điều phần chung khác. Nhãn tự động có thể gồm điều chỉ được nhắc phụ.

## Kết quả (Recall@5, trung bình theo câu, n = 31)

| Cấu hình | Mọi điều chuẩn (chốt trước) | Trong phạm vi lớp 2 (bổ sung) |
|---|---:|---:|
| B · câu gốc, lớp 1 | 38,6 | 43,7 |
| Câu gốc + lớp 2 | 42,1 | 52,8 |
| Câu gốc + cụm viết lại, lớp 1 | 39,0 | 46,2 |
| Câu gốc + cụm viết lại + lớp 2 | 47,1 | 60,8 |
| Chỉ cụm viết lại, lớp 1 | 48,7 | 55,7 |
| **Chỉ cụm viết lại + lớp 2** | **53,0** | **62,9** |

CI95 bootstrap theo câu:

| So sánh | Mọi điều chuẩn | Trong phạm vi |
|---|---|---|
| Câu gốc + lớp 2 − B | +3,5 [−3,8; +12,6] | +9,1 [−1,1; +21,0] |
| Câu gốc + viết lại + lớp 2 − B | +8,5 [−4,1; +21,9] | +17,1 [+2,9; +32,9] |
| Lớp 2 thêm sau câu gốc + viết lại | +8,1 [−1,1; +18,8] | +14,5 [+1,6; +29,0] |
| Lớp 2 thêm sau chỉ viết lại | +4,3 [+0,7; +8,8] | +7,2 [+1,1; +15,6] |
| Chỉ viết lại + lớp 2 − B | | +19,2 [+5,4; +34,7] |

Liên kết giữa concept (D so với C) không đổi điểm, giống exp14 và exp16.

## Đồ thị

43/43 điều trích được (Điều 51 cần lượt thứ hai do proxy trả 502). 876 đề cập, 336 concept, 114 concept ở từ 2 điều trở lên, 436 gợi ý, 36 liên kết. LLM gộp 39 cặp, giữ riêng 47, chưa chắc 2. Code chặn 7 cặp lệch phủ định. Khoảng 892 mục cần duyệt, tức khoảng 21 mục mỗi điều. 56 cụm bị loại vì quá dài, nhiều hơn hẳn exp16 (4). Văn phong Chương XIV dài hơn, cần xem lại ngưỡng 10 từ.

## Hạn chế

- Mẫu nhỏ (31 câu). Nhãn tự động từ đáp án luật sư, chưa ai rà.
- Cột "trong phạm vi" là phân tích sau khi đã xem điểm, chỉ để giải thích.
- Người thiết kế pipeline (Claude) đã biết lĩnh vực sẽ kiểm thử khi chọn ví dụ cho prompt. Ví dụ được lấy từ lĩnh vực khác, nhưng không mù tuyệt đối.
- Mô hình gpt-6-luna qua proxy TrollLLM, danh tính chưa xác thực (N9).

## Tái lập

```sh
python3 run.py score
```

Không chạy lại `label` và `lock`. `build` và `rewrite` chỉ gọi API khi thiếu phản hồi khớp hash prompt. Kết quả 7 cấu hình được lưu theo từng câu trong `results.json`.
