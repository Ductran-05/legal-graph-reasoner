# Nhận xét hệ thống sau khi trả lời 10 câu (exp01, agent truy vấn)

Ngày: 2026-12-15. Mọi lệnh chạy trong `experiments/exp01/1-dung/`. Chi tiết lệnh và đầu ra: `nhat-ky/Qxx.md`, `chuoi/Qxx.txt`.

## 1. Tóm tắt

| Câu | Mức độ | B1 (phiếu) | B2–B3 (tra.py) | B4 (chay.py) | Đồ thị thiếu |
|---|---|---|---|---|---|
| Q01 xóa án tích tù 3 tháng 10 ngày | trả lời được | khó ghi "3 tháng 10 ngày", "bao lâu" | đúng hướng, quá nhiều node thừa | đúng thời hạn; lỗi so chương (71.k1) | trừ thời gian tạm giam |
| Q02 trộm vàng giả < 1 triệu | một phần | không có chỗ cho "định lấy vàng thật" | khớp nhầm phủ định ("chưa có tiền sự") | 173.k1 SAI đúng; kết luận chung "CHƯA RÕ" gây nhiễu | xử phạt hành chính; sai lầm đối tượng |
| Q03 vào nhà chưa lấy được | một phần | chưa đạt / tự ý mơ hồ | **bỏ sót Điều 16** | không suy KN chưa đạt từ 15.p1 | tội xâm nhập chỗ ở |
| Q04 án tích sau CTKGG đánh bạc | trả lời được | tốt | tốt | đúng, đủ | thủ tục lý lịch tư pháp |
| Q05 đánh bạc online 148 triệu | một phần | tiền "nạp" ≠ tiền đánh bạc | tốt, gọn | **khoản 2 ĐÚNG khi chưa biết đủ định lượng** | cách tính tiền đánh bạc |
| Q06 134, chém 6% và 31% | trả lời được | "hung khí nguy hiểm" thực chất là định tính | **lấy nhầm 141/142, bỏ sót 134** | đúng (k3 c) | định nghĩa hung khí nguy hiểm |
| Q07 cưỡng đoạt 10 triệu, án treo | một phần | tốt | tốt | 54, 65 gần như không thể ra ĐÚNG | hướng dẫn án treo |
| Q08 trộm 29 triệu người thân, rút đơn | một phần | câu hỏi "phải làm gì" | khớp nhầm phủ định ("không có án tích") | 155.k2 chạy tách khỏi 155.k1 | miễn TNHS, miễn hình phạt |
| Q09 17 tuổi, ma túy 30g | một phần | không biết loại ma túy | danh sách 78 node khó đọc | **không cảnh báo người dưới 18 tuổi** | luật người chưa thành niên |
| Q10 giao cấu với người 14 tuổi | một phần | thiếu tuổi A | tốt | đúng sau khi loại trừ cưỡng ép | luật người chưa thành niên |

Trích dẫn: 91 trích dẫn từ 63 node; mọi đoạn trích đã được kiểm tự động là chuỗi con của đầu ra `tra.py xem <id>` và `vi_tri` khớp (0 lỗi). Không có khẳng định pháp lý nào thiếu trích dẫn. Không dùng loại `kien_thuc_ngoai`.

## 2. Những gì làm tốt
- **Nguyên văn và vị trí đáng tin.** `tra.py xem` cho đúng chữ, có `vi_tri` dùng thẳng được. Việc kiểm trích dẫn tự động rất dễ.
- **Ngưỡng số rõ ràng, có cụm chữ gốc.** Mỗi lá so sánh in «cụm số gốc» và giá trị phiếu, ví dụ Q06: «từ 31% đến 60%» — giá trị = [6, 31], đếm được 1. Người đọc kiểm được ngay.
- **Logic 3 giá trị trung thực.** Thiếu dữ kiện thì CHƯA RÕ và chỉ đúng lá thiếu, ví dụ Q07 65.k1: "phiếu thiếu hinh_phat_tu_thang". Nhờ đó dễ viết mục "cần hỏi lại".
- **Xóa án tích (Q04) chạy trọn:** chương → Điều 70; lỗi cố ý → 69.k2 SAI; CTKGG → 70.k2.a; 12 tháng → đã đủ; kèm "cần xác nhận" về hình phạt bổ sung.
- **Gọi chéo giữa các điều đúng ý luật:** 145 gọi 142/144 ("nếu không thuộc trường hợp quy định tại Điều 142 và Điều 144"), 249 đòi "không nhằm mục đích mua bán", 51.k1.i gọi NQ04.2.k9.a/b.
- **Sổ đã dùng:** Q06 ghi "hung khí nguy hiểm" đã dùng định khung nên không bị tính lại là tăng nặng.
- **Node "ngoài đồ thị" rõ ràng:** BLHS.91/101 in "ngoài đồ thị (không có nguyên văn trong phạm vi)" kèm lý do bãi bỏ; BLHS.38 trả "ngoài đồ thị".
- `--chua-dat` (Q03: 27 tháng), hàm `khung_duy_nhat_hoac_nhe_nhat` (Q07, Q08: khoản 1 là khung nhẹ nhất) cho kết quả dùng được ngay.

## 3. Lỗi và thiếu sót, theo từng câu

### Q01
- **Lỗi bộ chạy (so chương):** với bản ghi tội `BLHS.113` (Chương XIII), `python3 chay.py --su-kien ../2-truy-van/phieu/Q01-tham-do-chuong13.json --node BLHS.70.k1 --node BLHS.71.k1 --ban-ghi 0` in `[SAI] @chuong thuộc [13, 26] — giá trị = [13]` → 71.k1 SAI, 70.k1 ĐÚNG. Phải ngược lại. Có thể do kiểu dữ liệu (chuỗi/số) khi đổi "XIII". Hàm `chua_xoa_an_tich` thì chọn đúng Điều 71, nên hai đường cho kết quả mâu thuẫn. Với Chương XXI (Q04) thì đúng.
- **Hàm `chua_xoa_an_tich` không báo CHƯA RÕ** khi bản ghi thiếu `toi` (mặc định Điều 70) và khi 69.k2 CHƯA RÕ (nếu 69.k2 đúng thì không có án tích để xóa). Q01 (phiếu không có tội, không có lỗi) vẫn ra "ĐÚNG: chưa đủ thời hạn … 2 năm (BLHS.70.k2.b)".
- **Ngữ nghĩa node gây nhầm:** `BLHS.70.k3` (hết thời hiệu thi hành bản án) mang biểu thức `{"ham": "chua_xoa_an_tich"}`, nên "70.k3 ĐÚNG" nghĩa là "chưa xóa án tích". `BLHS.70.k2` ĐÚNG chỉ vì có một điểm đúng, không xét hình phạt bổ sung hay thời gian.
- **B1 khó:** câu hỏi "bao lâu" cần một thời hạn; bộ chạy chỉ trả lời "tại mốc X đã đủ chưa". Phải chạy thăm dò hai mốc. Nên có lệnh in thẳng thời hạn và ngày dự kiến.
- `tra.py hoi` cho 97 node, kéo theo mọi điểm "chưa được xóa án tích mà còn vi phạm" của 172–178, 249–252 cùng mọi khung — nhiễu.
- `tra.py xem … --json` không in JSON (cờ không có tác dụng với `xem`).

### Q02
- `python3 tra.py hoi "chưa có tiền án tiền sự, …"` khớp `SK:da_bi_xu_phat_vphc` từ «tiền sự» trong cụm phủ định; khớp `TC:chuan_bi_cong_cu_phuong_tien` từ «lên kế hoạch» (lạc hướng sang Điều 14).
- Khi khoản 1 SAI, kết luận chung vẫn là "Phạm tội: CHƯA RÕ" vì mọi tình tiết khoản 2–4 (có tổ chức, thiên tai, chiến tranh…) để trống. Với câu hỏi đời thường, các tình tiết này gần như luôn để trống → kết luận "CHƯA RÕ" thường xuyên dù câu trả lời thực tế là "không đủ định lượng". Nên tách "CHƯA RÕ vì thiếu dữ kiện chính" khỏi "CHƯA RÕ vì tình tiết hiếm không được nêu".
- Điều 12 k2 được chạy với "hạng 4 suy ra từ khung BLHS.173.k4" dù không khung nào đúng.
- Đồ thị không có: xử phạt hành chính (người hỏi hỏi trực tiếp); trường hợp định trộm tài sản giá trị lớn nhưng lấy phải đồ giả. Phiếu chỉ có một biến `gia_tri_tai_san`.

### Q03
- **B2 bỏ sót Điều 16.** `python3 tra.py hoi "…sợ bị phát hiện nên bỏ đi"` chỉ ra 15, 57; `tra.py khop` không khớp `TC:tu_y_cham_dut`. Phải `tra.py tim "tự ý nửa chừng"` mới thấy. Đây là ứng viên then chốt của câu hỏi.
- **B4:** `KN:pham_toi_chua_dat` và `KN:tu_y_nua_chung_cham_dut` có `dinh_nghia_tai` 15.p1/16.p1 nhưng không được suy ra; 15.p2, 16.p2, 57.k3 CHƯA RÕ dù 15.p1/16.p1 ĐÚNG. Phải ghi tay KN vào phiếu (Q03-A, Q03-B).
- `--toi BLHS.173` không tự chuyển sang chế độ chưa đạt (Điều 57) khi phiếu có KN:pham_toi_chua_dat (đã biết trong BAO-CAO).
- Không có giá trị tài sản (chưa lấy được) → mọi khung CHƯA RÕ; đồ thị không có cách xác định trị giá với phạm tội chưa đạt.

### Q04
- Không có lỗi ảnh hưởng kết quả. Thiếu: thủ tục xin phiếu lý lịch tư pháp (ngoài đồ thị, chỉ có 70.k4).

### Q05
- **Khoản 2 không đòi định lượng của khoản 1.** Phiếu chính không có số tiền: `python3 chay.py --su-kien ../2-truy-van/phieu/Q05.json --toi BLHS.321` → khoản 1 CHƯA RÕ nhưng "Phạm tội: ĐÚNG, Khung áp dụng: BLHS.321.k2" chỉ nhờ điểm c (online). Hệ quả: mọi lần đánh bạc online, dù 100 nghìn và chưa có tiền sự, đều ra khoản 2 (tù 3–7 năm). Cần luật sư xác nhận, nhưng theo cách đọc thông thường đây là lỗi mô hình hóa (khoản 2 "Phạm tội thuộc…" giả định đã là tội).
- Sổ đã dùng của Q05-B chỉ ghi điểm c, không ghi điểm b dù b cũng ĐÚNG (NQ04.5.k2.b chưa thực thi – đã biết).
- Đồ thị không có hướng dẫn tính tiền đánh bạc (từng lần hay cộng dồn); biến `so_lan_pham_toi` không phân biệt "lần nạp" với "lần đánh bạc".

### Q06
- **B2 lấy nhầm hoàn toàn.** `python3 tra.py hoi "dùng cạn rựa đánh vào vùng đầu và vùng mặt … giám định thương tích … điều 134"` chỉ khớp `HV:dung_vu_luc` («đánh») → 16 node của Điều 141, 142 (hiếp dâm). Không ra Điều 134 dù câu nêu "điều 134" và "thương tích". Thiếu `goi_khac` ("đánh", "chém", "gây thương tích", "giám định thương tích") cho `HV:co_y_gay_thuong_tich`; `hoi` không nhận số điều trong câu.
- `TC:dung_hung_khi_nguy_hiem` là input không cờ định tính, nhưng việc "cạn rựa có phải hung khí nguy hiểm" là đánh giá; đồ thị không có định nghĩa. Nên gắn cờ định tính để bộ chạy in "LLM đánh giá".
- `ty_le_ton_thuong` là danh sách không gắn tình tiết riêng của từng nạn nhân; điểm a khoản 1 được dùng chung cho mọi người. Đúng trong vụ này, sai khi mỗi nạn nhân có tình tiết khác nhau.

### Q07
- **54.k1/54.k3 hầu như không thể ra ĐÚNG**: hàm `hieu_giam_nhe_tang_nang` cần biết cả 15 tình tiết tăng nặng là SAI, trong khi quy tắc phiếu là "không biết thì để trống". Q07: "giảm nhẹ k1: đúng 2/chưa rõ 20; … tăng nặng: đúng 0/chưa rõ 15" → CHƯA RÕ.
- **65.k1 không thể ra ĐÚNG trước bản án**: cần `hinh_phat_tu_thang` (mức tù Tòa sẽ tuyên) và hai lá định tính. Câu hỏi án treo luôn hỏi trước bản án; bộ chạy nên trả lời dạng điều kiện ("được xét nếu mức tù ≤ 36 tháng và …").
- `tra.py khop` không khớp "khắc phục" với `TC:tu_nguyen_boi_thuong_khac_phuc`.

### Q08
- **BLTTHS.155.k2 chạy độc lập với 155.k1.** Với tội trộm cắp (155.k1 SAI), 155.k2 vẫn CHƯA RÕ; nếu phiếu ghi `TC:bi_ep_buoc_rut_yeu_cau = false` thì 155.k2 sẽ ĐÚNG = "vụ án phải được đình chỉ" – sai. Cần điều kiện "khoản 1 đúng".
- `tra.py hoi` khớp `SK:da_bi_ket_an` từ «có án tích» trong "muốn cháu không có án tích" (phủ định); không khớp "đền bù" → bồi thường, "chưa phạm tội lần nào" → phạm tội lần đầu.
- **Đồ thị thiếu Điều 29 (miễn trách nhiệm hình sự), Điều 59 (miễn hình phạt)** — không có cả node giữ chỗ vì không điều nào trong phạm vi dẫn chiếu. Đây đúng là câu người hỏi cần ("làm gì để không có án tích"). `tra.py tim "miễn hình phạt"` chỉ ra 69.k2, 73.k4.
- B1: câu hỏi tư vấn hành động ("phải làm gì"); phiếu sự kiện không có chỗ cho hành động tương lai (làm đơn xin giảm nhẹ, khai báo thành khẩn). Agent phải tự liệt kê các tình tiết còn CHƯA RÕ có thể tạo ra.

### Q09
- **Không cảnh báo người dưới 18 tuổi.** `--toi BLHS.251` với `tuoi = 17` in "khung BLHS.251.k3 (15–20 năm)" mà không nhắc rằng quy định hình phạt cho người dưới 18 tuổi ngoài đồ thị. Agent phải tự chạy `--node BLHS.91 --node BLHS.101` mới thấy "ngoài đồ thị". Đây là rủi ro lớn nhất gặp trong 10 câu: một câu trả lời trôi chảy "kịch khung 20 năm" sẽ sai.
- `tra.py hoi` khớp được `CT:nguoi_tu_du_16_den_duoi_18_tuoi` («17 tuổi») nhưng không đưa BLHS.90/91/101 vào danh sách hay in cờ `khong_co_trong_bo_nguon`.
- Danh sách 78 node chủ yếu là mọi điểm khối lượng của 249, khó đọc; không khớp "tổ chức … sử dụng" → `HV:to_chuc_su_dung_ma_tuy`.
- Không có `ngay_pham_toi` trong phiếu thì không có cảnh báo hiệu lực (251 sửa từ 01/07/2025); bộ chạy không nhắc là thiếu ngày.

### Q10
- Lần chạy đầu: chỉ ghi `TC:trai_y_muon_nan_nhan = false` thì 145 vẫn CHƯA RÕ vì 144 CHƯA RÕ (`HV:cuong_ep_mien_cuong_giao_cau` chưa rõ). Phải ghi thêm các hành vi cưỡng ép = false. Đúng logic, nhưng LLM dễ bỏ sót; nên có ghi chú trong HUONG-DAN về các điều "nếu không thuộc trường hợp…".
- Khi A dưới 18 tuổi (biến thể A17) bộ chạy chỉ báo 145 SAI, không gợi ý phần ngoài đồ thị.

## 4. Đề xuất cho exp02 (chỉ ghi nhận, không sửa trong exp01)
1. Sửa so sánh `@chuong` trong 70.k1/71.k1; cho `chua_xoa_an_tich` trả CHƯA RÕ khi thiếu `toi` hoặc 69.k2 CHƯA RÕ; thêm lệnh in thời hạn và ngày dự kiến xóa án tích.
2. Khoản khung ≥ 2 của tội có định lượng ở khoản 1 (321, 173…) nên đòi "đã là tội" (cấu thành cơ bản + định lượng), hoặc ít nhất in cảnh báo khi khoản 1 CHƯA RÕ.
3. Cảnh báo bắt buộc khi `tuoi < 18`: quy định riêng ngoài đồ thị (BLHS 90, 91, 101–103 / Luật 59/2024/QH15).
4. Suy ra KN từ đoạn định nghĩa (KN:pham_toi_chua_dat ← 15.p1, KN:tu_y_nua_chung_cham_dut ← 16.p1); `--toi` tự áp 57 khi chưa đạt.
5. 155.k2 gắn điều kiện 155.k1.
6. `tra.py`: xử lý phủ định ("chưa có", "không có"); thêm `goi_khac` cho cố ý gây thương tích, bồi thường/khắc phục/đền bù, tự ý dừng; nhận số điều trong câu ("điều 134"); gom các điểm khối lượng thay vì liệt kê.
7. Kết luận định khung: tách "CHƯA RÕ vì thiếu dữ kiện chính" và "CHƯA RÕ vì tình tiết không được nêu"; với 54/65, cho phép trả lời dạng điều kiện thay vì chỉ CHƯA RÕ.
8. Thêm vào phạm vi (hoặc node giữ chỗ): Điều 29, 59 (miễn), quy định trừ thời gian tạm giam, hướng dẫn án treo, cách tính tiền đánh bạc, định nghĩa hung khí nguy hiểm; gắn cờ định tính cho `TC:dung_hung_khi_nguy_hiem`.
