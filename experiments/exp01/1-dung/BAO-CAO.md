# Báo cáo dựng đồ thị exp01

Ngày dựng: 2026-12-15. Người dựng: agent dựng đồ thị (Claude Code). Schema: `exp01-0.1`.
Dựng lại: `python3 dung.py` (0 lỗi, 5 cảnh báo). Kiểm thử: `python3 kiem_thu.py` (31 kiểm tra, 0 lỗi).
Cách dùng: xem `HUONG-DAN.md`.

## 1. Nguồn đã đọc

- `experiments/exp01/pham-vi.md`, `experiments/exp01/src/*.txt` (BLHS hợp nhất 135/VBHN-VPQH, BLTTHS, NQ 04/2025/NQ-HĐTP).
- `docs/design/*.md`, `AGENTS.md`, `examples/vi-du-subgraph-build.py` (tham khảo cách parse).
- Không mở bất kỳ đường dẫn bị cấm nào (xem mục 8).

## 2. Thống kê

### Node (1.145)
| Loại | Số |
|---|---|
| VanBan | 3 |
| Dieu | 111 (64 trong phạm vi có nguyên văn, 5 không có trong bộ nguồn, 42 node giữ chỗ ngoài phạm vi) |
| Khoan | 203 |
| Diem | 525 |
| HuongDan (khoản NQ04) | 54 |
| Toi | 30 |
| ThucThe | 219 (HV 35, DT 17, CT 29, SK 19, TT 4, TC 89, KN 26; 8 derived, 21 suy ra được, 6 định tính) |

### Cạnh (2.327)
- Lớp 1: THUOC 851, DAN_CHIEU 408 (56 trỏ ra ngoài phạm vi), HUONG_DAN 56, CO_KHUNG 107, LA_TOI 30.
- Lớp 2: 647 bộ ba (yeu_cau 304, doi_tuong 172, co_hanh_vi 76, nan_nhan_la 45, dung_khai_niem 41, chu_the_la 9). Quan hệ giữa thực thể: dinh_nghia_tai 72, la_loai_cua 12, la_dang_cua 11, la_trang_thai_cua 3, ve_hanh_vi 2, thuoc_ve 2.
- Lớp 3: SUY_RA 107, LOAI_TRU 19 (ngoai_le 13, khong_dung_trung 3, uu_tien 2, khong_giao_nhau 1).

### Độ phủ biểu thức theo nhóm
"Cần ĐK" = khoản/điểm có vai trò CAU_THANH, KHUNG_HP, DIEU_KIEN, TINH_TIET_DINH_KHUNG, TINH_TIET, DIEU_KIEN_AP_DUNG, LOAI_TRU hoặc HP_BO_SUNG (không tính điểm bị bãi bỏ). Node DINH_NGHIA/NGUYEN_TAC có biểu thức khi định nghĩa tính được, nhưng không bắt buộc.

| Nhóm | Điều | Khoản | Điểm | Có biểu thức | Cần ĐK | Đã có ĐK |
|---|---|---|---|---|---|---|
| BLHS 8–19 | 12 | 27 | 4 | 22 | 10 | 10 |
| BLHS 50–73 | 20 | 41 | 55 | 77 | 65 | 63 |
| Chương XIV (134–146) | 8 | 32 | 83 | 115 | 115 | 115 |
| Chương XVI (168–180) | 13 | 59 | 123 | 182 | 182 | 182 |
| Ma túy (248–256) | 7 | 35 | 203 | 238 | 238 | 238 |
| Đánh bạc (321–322) | 2 | 6 | 13 | 19 | 19 | 19 |
| BLTTHS 155 | 1 | 3 | 0 | 3 | 3 | 3 |
| NQ04 | 6 | 54 | 38 | 23 | 9 | 9 |

- 2 node phần chung "thiếu ĐK" là 51 k3 và 52 k2: vai trò LOAI_TRU, chỉ có `he_qua`; được thực thi bằng cạnh LOAI_TRU và sổ đã dùng.
- Nguồn biểu thức: regex 210, viết tay 196, cụm lặp 193, mẫu câu khoản 1 là 110.
- Hậu quả: 107 khung hình phạt, 26 hình phạt bổ sung, 23 tình tiết giảm nhẹ, 15 tình tiết tăng nặng, 13 khái niệm, 10 thời hạn xóa án tích…
- Lá định tính: 41.
- Node có ghi sửa đổi: 58. Ngày hiệu lực của chữ hiện tại:
  - 2018-01-01: 571 node;
  - 2025-07-01: 172 node (Luật 86/2025/QH15);
  - 2025-11-15: 98 node (NQ04);
  - các ngày khác: 4 node.

## 3. Phần chưa làm hoặc làm chưa hết

1. **BLHS 90, 91, 101–103: không dựng được.** Bộ nguồn không có các điều này. Chương XII đã bị bãi bỏ (chú thích [34]: điểm a khoản 1 Điều 177 Luật 59/2024/QH15, hiệu lực 01/01/2026). Đồ thị giữ node Điều với cờ `khong_co_trong_bo_nguon` và lý do. Câu hỏi về người dưới 18 tuổi theo các điều này: trả lời "ngoài đồ thị".
2. **NQ04:** phần lớn là nguyên tắc (NGUYEN_TAC, 41 node). Các node này không có biểu thức, chỉ đọc nguyên văn. Có biểu thức:
   - định nghĩa: 2.k6, 2.k9, 2.k14, 3.k1–k9, 4.k1, 4.k2, 4.k7–k9, 4.k14;
   - 5.k1;
   - NQ04.5.k2.a được thực thi trong `chay.py`.

   Chưa thực thi:
   - 5.k2.b (một tình tiết định khung trong cùng khoản);
   - 5.k3–k5 (nhiều lần phạm tội, tự thú kèm thành khẩn, tái phạm nguy hiểm với 02 tội).
3. **Điều 55, 56:** chỉ có máy tính đơn giản `--tong-hop`: tổng tù cùng loại, quy đổi cải tạo không giam giữ, mức trần 30 năm hoặc 3 năm. Chưa xử lý:
   - tổng hợp có tử hình hoặc chung thân với nhiều bản án (Điều 56);
   - hình phạt bổ sung khác loại.
4. **Điều 54:** có điều kiện áp dụng. "Khung liền kề nhẹ hơn" chỉ do hàm `khung_duy_nhat_hoac_nhe_nhat` xét. Code không tự tính mức hình phạt cụ thể.
5. **Điều 65 (án treo), 66–68:** chỉ có 65. Điều kiện "nhân thân tốt", "không cần bắt chấp hành" là định tính.
6. **Điều 72, 73:** có điều kiện. Tính ngày xin xóa án tích lại (72 k3) chưa có hàm.
7. **Cấu thành tội với lỗi:** 25/30 tội có `loi` suy ra từ tên tội, không có chữ "cố ý" trong điều luật. Các lỗi này ghi `can_cu: suy_ra` và runner in "cần xác nhận".
8. **Biểu thức `DAN_CHIEU` ra ngoài phạm vi** (ví dụ 173 k1 b nhắc Điều 290; 177 k1 nhắc Điều 219, 220): điều kiện "thuộc tội ở điều đó" vẫn chạy được bằng id. Nhưng nội dung các điều đó là "ngoài đồ thị".
9. **Điểm bị bãi bỏ** (172 k2 đ, k3 b, k4 b; 174 k2 g, k3 b, k4 b): giữ node với cờ `bai_bo`, không có điều kiện.

## 4. Quyết định thiết kế

### Lớp 1
- **Id ổn định:** `BLHS.173.k1.b`; NQ04 là `NQ04.4.k8`; đoạn không đánh số là `.p1`, `.p2`; tội là `Toi:BLHS.173`. `vi_tri` dạng "BLHS, Điều 173, khoản 1, điểm b".
- **Nguyên văn:** chuẩn NFC, đổi khoảng trắng cứng thành khoảng trắng thường khi so khớp (gặp ở 177 k1 "xóa án tích"). Chỉ bỏ số chú thích `[n]` (cả dạng "1.[94]", "2[87].", "hoặc[19]") và câu ghi sửa đổi chèn giữa dòng. Câu sửa đổi chuyển sang `sua_doi` kèm luật sửa và ngày hiệu lực. `kiem()` kiểm mọi `nguyen_van` có trong nguồn đã làm sạch.
- **Điểm viết liền** trong một dòng (175 k2 "c) …; d) …") được tách theo mẫu `; x) `.
- **Đoạn tiếp** không đánh số vào `doan_tiep`. Đoạn "Ví dụ" của NQ04 vào `vi_du`, để làm dữ liệu kiểm thử.
- **Dẫn chiếu:** văn bản đích là cụm văn bản **đầu tiên** đứng sau chỗ nhắc trong cùng câu ("Điều 51 và Điều 52 của Bộ luật Hình sự" trong NQ04 → BLHS). "Điều này", "khoản này", "Nghị quyết này" giải theo ngữ cảnh. Pháp lệnh/Luật khác: `dan_chieu_ngoai`. Dẫn chiếu "Chương XIII, XXVI": `dan_chieu_chuong`.
- **HUONG_DAN:** NQ04 → BLHS khi NQ04 nhắc điều 51–54, cộng 7 cạnh viết tay (nguồn ghi trong cạnh).
- **H9 (hiệu lực):** `hieu_luc_tu` của node = ngày hiệu lực muộn nhất trong `sua_doi`, mặc định là ngày hiệu lực văn bản. Runner cảnh báo khi ngày phạm tội trước ngày đó, vì có thể phải dùng chữ cũ (ngoài đồ thị). Không cảnh báo với NQ04, vì hướng dẫn áp dụng cả vụ đang xét.

### Lớp 2
- **Loại thực thể đóng:** HV (hành vi), DT (đối tượng), CT (chủ thể/nạn nhân), SK (sự kiện, có bản ghi), TT (trạng thái), TC (tình tiết, tính chất), KN (khái niệm pháp lý).
- **Quan hệ đóng.** Thêm 3 quan hệ, lý do ghi trong `schema.json`:
  - `nan_nhan_la`: tách nạn nhân khỏi chủ thể;
  - `chu_the_la`: chủ thể đặc biệt;
  - `la_loai_cua`: loại ma túy → chất ma túy; tái phạm nguy hiểm → tái phạm.
- **Bộ ba sinh từ biểu thức**, không gán tay: mỗi lá `co`/`ton_tai` trong biểu thức của node tạo một bộ ba. Quan hệ lấy theo loại thực thể (HV → co_hanh_vi, DT → doi_tuong, CT có vai bị hại → nan_nhan_la…). Mỗi bộ ba có `bang_chung` là cụm chữ trong nguyên văn (`mau` của thực thể). `kiem()` báo lỗi nếu không tìm thấy cụm đó. Đây là cách bảo đảm "không bịa": nhãn nào cũng truy được về chữ.
- **Thực thể dùng chung giữa các điều:** ví dụ `SK:da_bi_ket_an` dùng ở 173 k1 b, 53, 69–71, NQ04.2.k9; `TC:co_tinh_chat_chuyen_nghiep` dùng ở 52 k1 b và khoản 2 của nhiều tội.
- **`cach_goi_khac`** (trường `goi_khac`): cách nói đời thường do agent viết. Đây là phần duy nhất không lấy từ chữ luật, chỉ dùng để khớp câu hỏi, không dùng làm căn cứ.
- **H4 (input và derived):**
  - `nguon = derived`: loại tội, tuổi chịu TNHS, tái phạm, tái phạm nguy hiểm, chưa xóa án tích. Code tự tính, phiếu không nên ghi.
  - `suy_ra_duoc = true`: thực thể input có cách suy ra. Gồm nhóm tuổi qua `dinh_nghia_tuoi`, chuyên nghiệp / 02 lần trở lên / lần đầu / khuyết tật nặng qua `suy_ra_theo` node NQ04, và chết người qua `dinh_nghia`. Phiếu có thể ghi thẳng; bỏ trống thì code suy ra.
- **Định tính:** 6 thực thể và 41 lá có `kind: dinh_tinh`. Giá trị lấy từ `danh_gia` (LLM đánh giá kèm lý do), nếu không có thì CHƯA RÕ.
- **H5:** hành vi lấy từ chữ trong khoản ("trộm cắp tài sản của người khác"), không lấy từ tên tội.
- **H6:** hành vi chính của điều tội = `co_hanh_vi` của khoản CAU_THANH. Biểu thức cấu thành cơ bản đặt trên node Điều, các bộ ba của nó gắn vào khoản CAU_THANH với cờ `tu_cau_thanh_co_ban`.

### Lớp 3
- **H1:** `vai_tro` là danh sách.
- **H3:** ràng buộc trên thuộc tính nằm trong biểu thức bằng cú pháp `@thuoc_tinh` trong `ton_tai … ma`, hoặc `THỰC_THỂ.thuoc_tinh`. Không tạo node riêng cho ràng buộc.
- **Ngưỡng số bằng regex:** tiền, %, khối lượng ma túy (đổi về gam hoặc ml), số người. Mọi lá `so` có `nguon_so` là cụm chữ gốc; `kiem()` báo lỗi nếu thiếu. Khoản 1 các tội tài sản có ba mẫu câu:
  - "trị giá … hoặc dưới … nhưng thuộc một trong các trường hợp";
  - biến thể theo %;
  - "thuộc một trong các trường hợp".
- **Biến tiền theo tội:**
  - 178–180: `gia_tri_thiet_hai`;
  - 321: `tien_danh_bac`;
  - 322: `tong_tien_danh_bac_mot_lan`;
  - các tội còn lại: `gia_tri_tai_san`.
- **Phần chung viết tay:** Điều 8, 9, 12–19, 50–58, 65, 69–73, BLTTHS 155 và các định nghĩa NQ04.
- **`he_qua`:**
  - Khung hình phạt có `lua_chon`, `muc_cao_nhat_nam` và `hang_loai_toi` theo Điều 9. Chung thân = 99, tử hình = 100.
  - "Có thể bị" là tùy nghi; khung chính là bắt buộc.
- **SUY_RA:** khung → loại tội, tính từ mức cao nhất của khung theo Điều 9 k1. Có thể khác với cách tính theo "mức hình phạt cụ thể" trong thực tiễn (cần xác nhận).
- **`goi`:** gọi biểu thức node khác. Ví dụ khoản 2 điểm đ Điều 134 gọi các điểm khoản 1; 52 k1 h gọi KN:tai_pham → 53 k1.
- **`ap_dung_chung`:** cờ trên Điều 8–17, 50–58, 65, 69–73.
- **Logic 3 giá trị:** VÀ/HOẶC theo Kleene. Thiếu dữ kiện thì CHƯA RÕ, không bao giờ SAI.
- **Chọn khung:** khung cao nhất cho ĐÚNG. Khung cao hơn đang CHƯA RÕ được liệt kê là nhánh, không bị bỏ qua.
- **H7 (sổ đã dùng):**
  - Sổ chỉ ghi thực thể ở nhánh **thực sự** làm khung đúng. Nhánh HOẶC sai bị bỏ, nhánh KHÔNG không tính, bản ghi `ton_tai` chỉ tính khi đúng. Ví dụ NQ04.4.k8: trộm 20 triệu đủ khoản 1 nhờ trị giá, nên "đã bị kết án" không bị ghi sổ và 52 k1 h vẫn áp dụng, đúng như ví dụ trong NQ04.
  - Điểm 51 k1/52 k1 trùng trực tiếp với sổ thì SAI (LOẠI TRỪ, ghi rõ căn cứ). Trùng qua thành phần định nghĩa (đã bị kết án ⊂ tái phạm) thì vẫn ĐÚNG, ghi "cần xác nhận".
  - **NQ04.5.k2.a:** tình tiết định khung ở khoản khác cũng ĐÚNG (không phải khung được chọn) cũng ghi sổ, nên không coi là tăng nặng.
- **Mâu thuẫn ghi nhận:** ví dụ tại NQ04.4.k2 (10 vụ trộm, tổng 500 triệu) kết luận áp dụng 52 k1 b. Theo NQ04.5.k2.a đọc theo chữ thì "chuyên nghiệp" là định khung ở 173 k2 b, còn khung cao nhất là 173 k4 a. Vậy chuyên nghiệp không còn là tăng nặng. Runner theo NQ04.5.k2.a và in "cần xác nhận" kèm mâu thuẫn này. **Cần luật sư xác nhận.**
- **Hàm `chua_xoa_an_tich`:**
  - Xét 69 k2 trước (không bị coi là có án tích). Sau đó chọn Điều 71 nếu tội cũ thuộc Chương XIII hoặc XXVI, còn lại Điều 70.
  - Thời hạn lấy theo điểm của k2, theo mức hình phạt đã tuyên. Mốc tính là ngày chấp hành xong (hoặc số tháng từ khi chấp hành xong). Có quy tắc 70 k2: hình phạt bổ sung phải chấp hành xong.
  - Với Điều 71, đã đủ thời hạn vẫn ra CHƯA RÕ, vì cần Tòa án quyết định.
  - Thiếu thông tin hình phạt bổ sung thì coi là đã chấp hành xong và ghi "cần xác nhận".
- **Chặn gọi vòng:** ngăn xếp (node, bản ghi). Gặp lại thì CHƯA RÕ, ghi đường vòng.
- **Lỗi mặc định của tội** (`loi`): dùng khi biểu thức cần TC:loi_co_y / loi_vo_y (Điều 53). Nguồn chữ luật: 5 tội. Suy ra: 25 tội (cần xác nhận).

## 5. Kiểm tra tự động (`dung.py`)
`dung.py` kiểm các điểm sau. Có lỗi thì in "LỖI:" và trả mã thoát 1 (file vẫn được ghi để xem).
- Đủ số điều trong phạm vi.
- Không có điều rỗng.
- Nguyên văn có trong nguồn đã làm sạch.
- Không còn `[n]`.
- Mọi chữ đã chuẩn NFC.
- Miền/đích của mọi cạnh khớp `schema.json`.
- Đích `goi` tồn tại.
- Thực thể và biến số nằm trong danh sách đóng.
- Mọi ngưỡng có `nguon_so`.
- Mọi bộ ba có bằng chứng chữ.

5 cảnh báo còn lại là 5 điều không có trong bộ nguồn.

## 6. Kiểm thử (`kiem_thu.py`, phiếu trong `vi-du/`)
| Ca | Nguồn | Kết quả |
|---|---|---|
| 03-trom-xe-om | docs/design/03 | 173 k1 qua điểm b; tái phạm; 52 k1 h đúng + "cần xác nhận"; tội ít nghiêm trọng |
| nq04-4k8-tai-pham | ví dụ NQ04.4.k8 | 52 k1 h đúng, không bị loại trừ |
| nq04-4k2-chuyen-nghiep | ví dụ NQ04.4.k2 | khung 173 k4; 52 k1 b bị loại theo NQ04.5.k2.a, ghi mâu thuẫn |
| trom-300tr-chuyen-nghiep | tự dựng | khung k3; 52 k1 b loại; 52 k1 g đúng |
| heroin-3g5 / heroin-6g | tự dựng từ 249 | k1 điểm c / k2 điểm g |
| co-y-gay-thuong-tich-dao | tự dựng từ 134 | k2 điểm đ |
| an-tich-da-xoa | tự dựng từ 70 k2 b | đã xóa án tích, không tái phạm |
| tuoi-15-trom | tự dựng từ 12 | 12 k1, 12 k2 đều sai |
| danh-bac-vphc | tự dựng từ 321 | khoản 1 qua VPHC |
| gọi vòng, Điều 55, Điều 57 k3, tra.py | tự dựng | đạt |

Kỳ vọng của ca tự dựng do agent suy ra từ chữ luật: **cần xác nhận**.

## 7. Hạn chế đã biết
- **Loại trừ cả node:** nếu một điểm 51/52 có nhiều thực thể (HOẶC) mà chỉ một thực thể đã dùng, cả điểm bị loại. Đáng lẽ chỉ loại khi thực thể đã dùng là cái làm điểm đúng.
- **Khớp câu chữ (`tra.py khop`)** là khớp chuỗi theo `goi_khac`, chưa hiểu ngữ nghĩa.
  - Có thể thiếu: "xe ôm" không tự ra "phương tiện kiếm sống chính".
  - Có thể thừa: tên tội cũ trong câu như "lạm dụng tín nhiệm" vẫn khớp Toi:BLHS.175.

  Agent truy vấn nên dùng LLM chọn thực thể, rồi dùng `nguoc`/`mo-rong`.
- **Mở rộng theo CO_KHUNG** kéo theo mọi khung của điều, nên danh sách node dài. Bộ lọc hành vi chỉ chạy khi câu có hành vi.
- **Loại tội theo Điều 9** tính từ khung. Chưa có nhánh "hình phạt Tòa tuyên".
- **Hiệu lực:** chỉ cảnh báo, không có chữ cũ. Riêng 134 k1 g có chữ từ 01/01/2026 (bỏ từ "tư pháp"); vụ trước ngày đó sẽ có cảnh báo dù nội dung gần như không đổi.
- **Đồng phạm, chuẩn bị, chưa đạt (Điều 14–17):** có điều kiện. Runner chưa tự chuyển khung theo 57 k3, chỉ có máy tính `--chua-dat`.
- **Biến `so_lan_pham_toi`** dùng chung cho "02 lần trở lên" và "05 lần trở lên". Chưa tách lần đã bị truy cứu và chưa bị truy cứu, nên phần này để định tính.
- **`goi_khac`** do agent viết theo hiểu biết chung, chưa kiểm với câu hỏi thật (agent không được xem câu hỏi).

## 8. Xác nhận cách ly
Agent dựng đồ thị **không** mở, liệt kê, grep hay đọc dưới bất kỳ hình thức nào:
- `experiments/exp01/_an/`;
- `assets/`;
- `experiments/exp01/2-truy-van/`;
- `experiments/exp01/3-kiem/`;
- `~/workspace/Agent-Graph-Rag`.

Agent không tìm câu hỏi trên web, chỉ ghi file vào `experiments/exp01/1-dung/` và không commit git.
