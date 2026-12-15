# 04. Lớp logic

Trạng thái: **nháp, nhiều câu mở** (N4, N5, N6).

## Yêu cầu
- **Ba giá trị:** đúng / sai / chưa rõ. "Chưa rõ" lan thành nhánh trong câu trả lời ("nếu… thì…").
- **Định tính:** điều kiện `kind: dinh_tinh` giao LLM đánh giá kèm lý do, hoặc hỏi lại; câu trả lời ghi rõ là nhận định.
- **Bắt buộc / tuỳ nghi:** hệ quả "thì bị phạt" khác "có thể bị phạt" (173 k5, Điều 54, 65).
- **Không dùng trùng (52 k2, 51 k3):** bộ máy ghi lại sự kiện nào đã dùng làm dấu hiệu định tội/định khung, chặn dùng lại làm tình tiết.
- **Gọi chéo:** một biểu thức có thể gọi hàm của quy định khác (173 k1 b gọi `da_xoa_an_tich` của Điều 70). Chặn vòng lặp.
- **Thời gian:** mọi phép tính ngày dùng ngày phạm tội và ngày hiệu lực của quy định.
- **Truy vết:** mỗi kết luận chỉ ra được các bước dẫn tới nó.

## Dạng biểu thức (nháp)
```yaml
HOAC / VA / KHONG / MOT_TRONG: [...]
gia_tri IN [a, b)                       # so ngưỡng
SK:<tên> / TT:<tên> / DT:<tên> / TC:<tên>  # tham chiếu node lớp 2, giá trị lấy từ phiếu sự kiện
goi: <quy định>, hoi: <hàm>              # gọi quy định khác
he_qua: {loai, min, max, tinh_chat: bat_buoc|tuy_nghi}
```

## Chọn công cụ chạy (câu N5)
| Phương án | Ưu | Nhược |
|---|---|---|
| Tự viết bộ chạy YAML/JSON trong Python | Đơn giản, kiểm soát hết, dễ ghép với đồ thị | Phải tự làm logic ba giá trị, ngoại lệ, truy vết |
| Prolog / Datalog | Đã được dùng trong các bài LLM + bộ giải (SARA); có truy vết | Thêm một ngôn ngữ; ba giá trị phải tự mô hình |
| Catala | Thiết kế riêng cho luật, có ngoại lệ (default logic) | Hướng tới tính toán (thuế); ít hợp với câu hỏi mở |
| LegalRuleML | Chuẩn OASIS, có defeasible rule, ngoại lệ, thời gian | Nặng; cần bộ suy luận riêng |

Gợi ý hiện tại: tự viết bộ chạy nhỏ cho thử nghiệm, nhưng **mượn khái niệm** của LegalRuleML (defeasible, loại trừ, thời gian) để không phải đổi mô hình sau này. Cần đọc tài liệu trước khi chốt (xem `docs/research/tai-lieu.md`).

## Nguồn quy tắc
- **Điều tội** (khoảng 315): khung rất đều, trích tự động bằng regex + test.
- **Điều kiện trong điều tội**: có con số thì sinh tự động; khái niệm thì qua từ điển; sự kiện mô tả thì LLM đối chiếu.
- **Phần chung** (9, 12, 51–54, 65, 69–71…): ít nhưng phức tạp, viết tay, mỗi quy tắc có test bằng ví dụ thật (ví dụ trong Nghị quyết HĐTP).
