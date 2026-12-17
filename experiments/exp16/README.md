# exp16 · Cải tiến pipeline dựng lớp 2 trên tập phát triển

17/12/2026 · Claude Code. Sửa các điểm yếu thấy ở exp14 và exp15, chỉnh trên 17 điều và 56 câu của exp12 (tập phát triển, đã xem nhiều lần). Bản cuối (v2) được **đóng băng** để kiểm thử mù ở [exp17](../exp17/README.md).

Thử nghiệm nội bộ. Concept, gợi ý và liên kết đều là đề xuất cần duyệt. Không nhập registry.

## Thay đổi so với exp14

`pipeline.py` là mô-đun dùng chung. Mọi đầu ra nằm trong thư mục làm việc truyền vào.

1. Gọi lại tới khi JSON hợp lệ, tối đa 3 lượt mỗi yêu cầu. Lỗi mạng không được lưu. Phản hồi chỉ được dùng lại khi hash prompt khớp.
2. Bắt buộc trích cả tên tội đầy đủ và hành vi lõi ("tổ chức đánh bạc" và "đánh bạc").
3. Cách nói đời thường sinh ở bước riêng theo từng concept, có ví dụ lấy từ lĩnh vực ma tuý và đánh bạc (không thuộc tập phát triển hay tập kiểm thử). Cấm dùng tên tội khác và cụm rộng hơn.
4. Gợi ý bị nhiều concept nhận được gán cho concept gần nghĩa nhất bằng embedding. Gợi ý nằm gọn trong term của concept khác bị loại ("cướp" nằm trong "cướp tài sản").
5. Viết lại câu hỏi lúc truy vấn (prompt exp15 v2) là một bước của pipeline. Riêng trên tập phát triển dùng lại cụm viết lại của exp15, để chênh lệch chỉ đến từ lớp 2.

## Kết quả trên tập phát triển (Recall@5)

| Lớp 2 | Sở hữu, câu gốc | Sở hữu, viết lại | Phần chung, viết lại | Tự thiết kế, viết lại |
|---|---:|---:|---:|---:|
| Không có (B) | 49,3 | 64,6 | 79,2 | 53,3 |
| exp14 | 57,6 | 79,2 | 83,7 | 71,7 |
| exp16 v1 | 55,6 | 74,3 | 86,0 | 80,0 |
| **exp16 v2 (đóng băng)** | **63,9** | **77,1** | **84,9** | **80,0** |
| Dựng tay exp12 | 66,0 | 83,3 | 83,7 | 100,0 |

CI95 nhóm sở hữu: v2 − exp14 khi viết lại −2,1 [−8,3; +4,2]; v2 − exp14 với câu gốc +6,3 [−8,3; +20,8]; v2 viết lại − chỉ viết lại +12,5 [0; +27,1].

v2 ngang exp14 khi có viết lại câu hỏi, tốt hơn khi không viết lại và tốt hơn ở nhóm phần chung. Không chỉnh thêm để tránh khớp quá mức với 56 câu.

Đồ thị v2: 17/17 điều trích được ở lượt đầu, 440 đề cập, 210 concept, 63 concept ở từ 2 điều trở lên, 267 gợi ý, 37 liên kết, khoảng 550 mục cần duyệt.

## Vòng chỉnh và lỗi

- **v1.** Concept "cưỡng đoạt" nhận gợi ý "cướp", làm câu 7108 mất Điều 168. LLM không tách "lừa đảo" khỏi "lừa đảo chiếm đoạt tài sản", nên câu 6503 mất Điều 174. Kết quả v1 lưu ở `v1/`.
- **v2.** Siết quy tắc hành vi lõi và quy tắc gợi ý trong prompt, thêm luật loại gợi ý nằm trong term khác.
- **Lỗi hạ tầng và lỗi của tôi.** Lượt đầu proxy trả 502 cho Điều 170 và 171. Bản đầu của pipeline lưu cả phản hồi lỗi và dùng lại phản hồi theo số lô, nên khi danh sách cặp đổi thì nhận nhầm phản hồi cũ. Đã sửa cả hai trước khi chấm lần nào. Phản hồi không khớp lưu với đuôi `.stale-*`.

## Tái lập

```sh
python3 run.py build && python3 run.py score
```

Không chạy lại `run.py lock`. Lượt gọi API chỉ xảy ra khi thiếu phản hồi khớp hash prompt. Mô hình gpt-6-luna qua proxy TrollLLM, reasoning_effort minimal.
