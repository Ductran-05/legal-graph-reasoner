# exp01 · Báo cáo kiểm (bước 3)

Ngày 2026-12-15. Chưa có đáp án chuẩn; mọi kết luận pháp lý trong `2-truy-van/` là tự suy ra, **cần xác nhận**.

## Kiểm quy trình
- Hash bước 0 (phạm vi, câu hỏi, nguồn): 5/5 khớp sau cả hai bước.
- Hash bước 1 (đồ thị + công cụ, 22 file): 22/22 khớp sau truy vấn ⇒ agent truy vấn không sửa đồ thị.
- Cô lập: dựa vào chỉ dẫn và tự khai của hai agent, không phải chặn bằng quyền hệ thống. Cả hai đều là Claude: độc lập về thông tin, không độc lập về mô hình.
- Lỗi của chính bước kiểm: `kiem.py` lần đầu gõ sai "bltths" nên báo nhầm 4 trích dẫn BLTTHS là sai. Đã sửa; 4 trích dẫn đó khớp nguyên văn Điều 155.

## Kiểm trích dẫn (so với văn bản gốc `src/`, tới mức khoản/điểm)
- Trích dẫn khớp nguyên văn và đúng vị trí: **91/91**.
- Khẳng định pháp lý không có căn cứ: **0/58**. Không dùng `kien_thuc_ngoai`.
- Mức trả lời: 3 trả lời được, 7 một phần, 0 không trả lời được.
Lưu ý: trích đúng chữ không có nghĩa là áp dụng đúng luật. Phần đúng/sai về nội dung cần luật sư.

## Nguyên nhân các câu chỉ trả lời một phần
| Loại | Ví dụ | Câu |
|---|---|---|
| Bộ nguồn thiếu | Chương XII BLHS (người dưới 18) bị bãi bỏ, chuyển sang Luật 59/2024/QH15 không có trong assets | Q09 |
| Phạm vi đồ thị thiếu | Điều 29, 59 (miễn TNHS, miễn hình phạt); trừ thời gian tạm giam; định nghĩa hung khí nguy hiểm; cách tính tiền đánh bạc; hướng dẫn án treo; xử phạt hành chính | Q01, Q02, Q05, Q06, Q07, Q08 |
| Câu hỏi thiếu sự kiện | loại ma tuý, tuổi người phạm tội, trị giá tài sản định lấy | Q03, Q09, Q10 |
| Lỗi công cụ | xem dưới | nhiều câu |

## Lỗi công cụ/đồ thị (agent truy vấn phát hiện, tôi chưa kiểm lại từng lỗi bằng code)
1. **Nặng:** `chay.py` so chương sai (`@chuong thuộc [13, 26]` với 13 ra SAI) ⇒ 70.k1 / 71.k1 ra ngược luật; mâu thuẫn với hàm `chua_xoa_an_tich`.
2. **Nặng:** tuổi 17 không kích hoạt cảnh báo "quy định người dưới 18 ngoài đồ thị"; bộ chạy in khung người lớn.
3. Khoản 2 Điều 321 ra ĐÚNG khi chưa có yếu tố cơ bản của khoản 1 (khung tăng nặng không kiểm cấu thành cơ bản).
4. `tra.py`: bỏ sót Điều 134 (câu hỏi ghi rõ "điều 134"), bỏ sót Điều 16; lấy nhầm 141, 142; không hiểu phủ định ("chưa có tiền sự").
5. BLTTHS 155.k2 chạy tách khỏi 155.k1. 54.k1, 65.k1 gần như không bao giờ ra ĐÚNG. Kết luận hay ra CHƯA RÕ vì tình tiết khung cao không được nhắc tới.

## Việc cho exp02
- Bổ sung nguồn: Luật Tư pháp người chưa thành niên 59/2024/QH15; hướng dẫn án treo; hướng dẫn tội đánh bạc (nếu có).
- Mở rộng phạm vi: Điều 29, 59, 38 (trừ tạm giam).
- Sửa 5 lỗi công cụ trên; thêm cảnh báo khi phiếu có sự kiện chạm vào quy định ngoài đồ thị.
- Phân biệt "CHƯA RÕ vì thiếu sự kiện câu hỏi nên nêu" và "CHƯA RÕ ở khung cao mà không ai nhắc" (giả định mặc định).
- Cần người có chuyên môn chấm nội dung 10 câu.
