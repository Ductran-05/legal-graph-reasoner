# 03. Luồng truy vấn

Trạng thái: **nháp**.

## Các bước

```
Câu hỏi
 ├─ B1. LLM: câu hỏi → phiếu sự kiện, dùng ĐÚNG tên node lớp 2 (danh sách đóng)
 │        + code khớp cách gọi khác trong từ điển, song song để không phụ thuộc hết vào LLM
 ├─ B2. Đồ thị: từ các node lớp 2 đã khớp, đi NGƯỢC lên lớp 1 → khoản/điểm ứng viên
 │        lọc theo loại: hành vi chính phải khớp mới được giữ để định tội
 ├─ B3. Đồ thị: mở rộng theo DAN_CHIEU, dinh_nghia_tai, CO_KHUNG; thêm các điều ap_dung_chung
 ├─ B4. Code: chạy biểu thức lớp 3 bằng sự kiện → đúng / sai / chưa rõ, kèm chuỗi lập luận
 ├─ B5. LLM: viết câu trả lời từ chuỗi lập luận, không tự tính
 └─ B6. Code: kiểm tra trích dẫn, con số, kết luận khớp chuỗi lập luận
```

## Ví dụ

> Anh B từng bị kết án 2 năm tù về tội lạm dụng tín nhiệm chiếm đoạt tài sản, ra tù được 1 năm. Nay B lấy trộm chiếc điện thoại 1,8 triệu của một người chạy xe ôm công nghệ (máy duy nhất để nhận cuốc). B có phạm tội không? Có phải tái phạm không?

**B1. Phiếu sự kiện**
```
HV:trộm cắp; DT:tài sản của người khác; DT:phương tiện kiếm sống chính (cần xác nhận)
SK:đã bị kết án {toi: 175, hinh_phat: tù 2 năm, ra_tu: 1 năm trước}
TC:lỗi cố ý; gia_tri = 1.800.000
```
"Chưa xoá án tích" không do LLM điền: code tính từ Điều 70 k2 b (tù ≤ 5 năm → 2 năm; mới ra tù 1 năm → chưa xoá).

**B2. Ứng viên**

| Khoản/điểm | Khớp | Kết quả |
|---|---|---|
| 173 k1 | trộm cắp, tài sản người khác | giữ |
| 173 k1 b | đã bị kết án, chưa xoá án tích | giữ |
| 173 k1 d | phương tiện kiếm sống chính | giữ |
| 53 k1 | đã bị kết án, chưa xoá án tích, lỗi cố ý | giữ (quy định chung) |
| 175 k1 | 4 node, nhiều nhất | **loại khỏi định tội**: hành vi là lạm dụng tín nhiệm |

**B4. Code**
```
173 k1: 1,8tr ∈ [2tr, 50tr)? sai
        < 2tr VÀ một trong a, b, d:
          b: tội cũ 175 có trong danh sách điểm b (cạnh DAN_CHIEU)? đúng; chưa xoá án tích? đúng
        ⇒ khoản 1 thoả
53 k1:  đã bị kết án ✓ chưa xoá ✓ cố ý ✓ ⇒ tái phạm
(52 k2 quyết định tái phạm có được tính tăng nặng không: án tích đã là dấu hiệu định tội ⇒ không. Cần xác nhận.)
```

**B5. Câu trả lời** trích 173 k1 b, 70 k2 b, 53 k1; nêu điểm d là chưa rõ, nhưng không làm đổi kết quả.

## Tác dụng kỳ vọng (cần đo, xem 05)
1. Tìm được quy định không giống câu hỏi về mặt chữ (Điều 53 không có chữ "trộm").
2. Loại được quy định giống chữ nhưng sai bản chất (175).
3. Biết thiếu sự kiện nào thì hỏi lại, không đoán.
4. Kết luận kiểm tra được từng mắt xích.
5. Định nghĩa một lần, dùng nhiều nơi (node *chưa xoá án tích*).

Một ví dụ dài hơn (13 bước, có 52 k2, 51, 65): `examples/vi-du-subgraph-dieu-173.html`.
