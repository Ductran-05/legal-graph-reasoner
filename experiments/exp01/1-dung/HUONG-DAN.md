# Hướng dẫn dùng đồ thị exp01 (cho agent truy vấn)

Tài liệu này đủ để dùng đồ thị mà không cần đọc code. Mọi lệnh chạy trong thư mục `experiments/exp01/1-dung/`. Chỉ cần Python 3.9, không cần cài gì.

## 1. Có gì trong thư mục

| File | Dùng để |
|---|---|
| `do-thi.json` | Đồ thị đã dựng: `nodes`, `edges`, `schema_phien_ban`. Đọc thẳng được. |
| `schema.json` | Danh sách đóng: loại node, loại thực thể, vai trò, quan hệ, biến số, dạng biểu thức, hàm. |
| `tra.py` | Tra cứu: câu chữ → thực thể → khoản/điểm → mở rộng → nguyên văn. Tìm từ khóa. |
| `chay.py` | Chạy biểu thức điều kiện trên một phiếu sự kiện, logic 3 giá trị, in chuỗi lập luận. |
| `kiem_thu.py` | Kiểm thử nhỏ. `python3 kiem_thu.py` phải ra `0 lỗi`. |
| `vi-du/*.json` | Phiếu sự kiện mẫu. |
| `dung.py`, `lop1.py`, `lop2.py`, `lop3.py`, `bt.py` | Mã dựng đồ thị. Chỉ cần khi muốn dựng lại: `python3 dung.py`. |

## 2. Phạm vi

Đồ thị chỉ có các điều trong `experiments/exp01/pham-vi.md`:
- BLHS (hợp nhất 135/VBHN-VPQH): Điều 8–19, 50–58, 65, 69–73, 134–136, 141, 142, 144–146, 168–180, 248–252, 255, 256, 321, 322.
- BLHS Điều 90, 91, 101–103: **không có nguyên văn**. Chương XII đã bị bãi bỏ (chú thích [34] của văn bản hợp nhất: điểm a khoản 1 Điều 177 Luật Tư pháp người chưa thành niên 59/2024/QH15, hiệu lực 01/01/2026). Node có cờ `khong_co_trong_bo_nguon`.
- BLTTHS Điều 155. Toàn bộ NQ 04/2025/NQ-HĐTP.

Điều khác chỉ có node giữ chỗ (`ngoai_pham_vi: true`, không có nguyên văn), sinh ra vì có điều trong phạm vi dẫn chiếu tới. Gặp node này hoặc id không có trong đồ thị: trả lời là **"ngoài đồ thị"**, không tự viết nội dung luật.

## 3. Cấu trúc đồ thị

### Node
- `VanBan`: BLHS, BLTTHS, NQ04 (`hieu_luc_tu`).
- `Dieu`: id `BLHS.173`. Trường `tieu_de`, `chuong`, `toan_van`, `khoan` (danh sách id), cờ `ap_dung_chung` (điều phần chung luôn phải xét), `loi` (lỗi mặc định của tội, `can_cu` = `van_ban` hoặc `suy_ra`).
- `Khoan`: id `BLHS.173.k1`. `HuongDan`: khoản của NQ04, id `NQ04.4.k8`.
- `Diem`: id `BLHS.173.k1.b`.
- Điều/khoản không đánh số: đoạn `.p1`, `.p2` (cờ `khong_danh_so`).
- `Toi`: id `Toi:BLHS.173`, tên tội + `goi_khac`.
- `ThucThe`: id `HV:trom_cap`… (xem mục 7).

Trường chung của khoản/điểm:
- `vi_tri`: vị trí đọc được, ví dụ `BLHS, Điều 173, khoản 1, điểm b`. **Luôn trích kèm vị trí này.**
- `nguyen_van`: nguyên văn đã chuẩn NFC. Chỉ bỏ số chú thích `[n]` và câu ghi sửa đổi chèn giữa dòng. Câu sửa đổi nằm trong `sua_doi` (kèm `hieu_luc`).
- `doan_tiep`: các đoạn tiếp theo không đánh số. `vi_du`: các đoạn "Ví dụ" trong NQ04.
- `dan_nhap` (trên node Điều): câu dẫn trước khoản 1, nếu có.
- `vai_tro`: **danh sách** (một khoản có thể vừa là CAU_THANH vừa là KHUNG_HP).
- `bieu_thuc`: `{dieu_kien, he_qua, nguon}`. `nguon` = `tay` (viết tay), `regex`, `cum` (cụm lặp), `mau` (mẫu câu khoản 1).
- `hieu_luc_tu`: ngày hiệu lực của chữ hiện tại (lấy từ chú thích sửa đổi nếu có).

### Cạnh lớp 1 (cấu trúc)
`THUOC` (con → cha), `LA_TOI` (Dieu → Toi), `CO_KHUNG` (Dieu → khoản khung hình phạt), `DAN_CHIEU` (node → node được nhắc tới; `ngoai_pham_vi` nếu đích ngoài phạm vi; `cum` là cụm chữ gốc), `HUONG_DAN` (NQ04 → BLHS).

### Cạnh lớp 2 (ngữ nghĩa)
Bộ ba từ node tới thực thể: `co_hanh_vi`, `doi_tuong`, `yeu_cau`, `nan_nhan_la`, `chu_the_la`, `dung_khai_niem`. Mỗi cạnh có `bang_chung` (cụm chữ trong nguyên văn) và `bang_chung_tai` (node chứa cụm đó). Cạnh có `tu_cau_thanh_co_ban` là dấu hiệu chung của tội (lấy từ khoản CAU_THANH). Cạnh `phu_dinh` là điều kiện phủ định.

Giữa thực thể: `la_dang_cua` (trộm cắp là dạng của chiếm đoạt), `la_loai_cua`, `la_trang_thai_cua`, `ve_hanh_vi`, `thuoc_ve`, `dinh_nghia_tai` (thực thể → node định nghĩa nó).

### Cạnh lớp 3 (logic)
- `SUY_RA`: khoản khung → loại tội (`KN:toi_it_nghiem_trong`…), `theo` điểm của Điều 9.
- `LOAI_TRU`: `loai` = `khong_dung_trung` (Điều 51 k3, 52 k2: tình tiết đã là dấu hiệu định tội/định khung thì không dùng lại) `ngoai_le` (quy định riêng loại trừ quy định chung, ví dụ "trừ trường hợp…"), `uu_tien` (áp dụng cái này trước), `khong_giao_nhau` (hai trường hợp không cùng đúng). Có `ghi_chu`. Chỉ `khong_dung_trung` được `chay.py` dùng tự động; ba loại kia để đọc khi lập luận.

## 4. Ngôn ngữ biểu thức (trường `bieu_thuc.dieu_kien`)

| Dạng | Ý nghĩa |
|---|---|
| `{"VA": [...]}` / `{"HOAC": [...]}` / `{"MOT_TRONG": [...]}` | và / hoặc / "thuộc một trong các trường hợp" (như hoặc) |
| `{"KHONG": x}` | phủ định |
| `{"co": "TC:...", "vai": "bi_hai"}` | phiếu có sự kiện/thực thể này (vai tùy chọn) |
| `{"so": "gia_tri_tai_san", "tu": 2000000, "duoi": 50000000, "nguon_so": "..."}` | so sánh số. `tu` ≥, `tren` >, `duoi` <, `den` ≤. `nguon_so` là cụm chữ gốc. |
| `{"dem": "ty_le_ton_thuong", "it_nhat": 2, "tu": 11}` | ít nhất n phần tử của danh sách thỏa khoảng |
| `{"bang": x, "gia_tri": v}`, `{"thuoc": x, "trong": [...]}` | bằng / thuộc tập |
| `{"ton_tai": "SK:da_bi_ket_an", "ma": [...]}` | có một bản ghi thỏa mọi điều kiện; trong `ma` dùng `@thuộc_tính` của bản ghi |
| `{"la": "@x"}`, `{"la_dang": "@hanh_vi", "cua": "HV:..."}` | thuộc tính đúng / hành vi của bản ghi là dạng của HV |
| `{"goi": "BLHS.173.k1.b"}` | chạy biểu thức của node khác |
| `{"ham": "chua_xoa_an_tich", "theo": "BLHS.70"}` | hàm code tính (xem `schema.json` mục `ham`) |
| `{"dem_dung": [ids], "it_nhat": n}` | ít nhất n node đúng |

- Lá có `"kind": "dinh_tinh"` là điều kiện định tính (ví dụ "có tính chất côn đồ"): code không tự quyết.
- `ENT.thuoc_tinh` (ví dụ `DT:mt_heroine_cocaine_nhom.khoi_luong_gam`) đọc thuộc tính của thực thể trong phiếu.
- Biểu thức của Điều tội (node `Dieu`) là **cấu thành cơ bản** ("phạm tội này"). Khoản 1 gọi nó qua `{"goi": "BLHS.173"}`.

`he_qua` (hậu quả pháp lý):
- `loai = khung_hinh_phat`: `lua_chon` là các hình phạt lựa chọn `{hinh_phat, min_thang, max_thang, min_dong, max_dong}`; `muc_cao_nhat_nam` (chung thân = 99, tử hình = 100); `hang_loai_toi` 1–4 theo Điều 9; `tinh_chat = bat_buoc`.
- `hinh_phat_bo_sung`: `tinh_chat = tuy_nghi` ("có thể bị").
- Loại khác: `tinh_tiet_giam_nhe`, `tinh_tiet_tang_nang`, `khai_niem`, `chiu_tnhs`, `an_treo`, `thoi_han_xoa_an_tich`…

## 5. Logic 3 giá trị
Mỗi biểu thức cho **ĐÚNG**, **SAI** hoặc **CHƯA RÕ**.
- VÀ: có SAI → SAI; tất cả ĐÚNG → ĐÚNG; còn lại CHƯA RÕ.
- HOẶC: có ĐÚNG → ĐÚNG; tất cả SAI → SAI; còn lại CHƯA RÕ.
- KHÔNG: đổi ĐÚNG/SAI, giữ CHƯA RÕ.
- Thiếu dữ kiện thì **CHƯA RÕ**, không bao giờ tự cho là SAI. Khi trả lời, nêu rõ cần thêm dữ kiện gì (chuỗi lập luận in ra lá nào CHƯA RÕ).

## 6. Phiếu sự kiện (đầu vào của `chay.py`)

```json
{
  "ngay_pham_toi": "2025-10-01",
  "ngay_sinh": "1995-01-01",
  "su_kien": {
    "HV:trom_cap": true,
    "DT:tai_san_cua_nguoi_khac": true,
    "DT:phuong_tien_kiem_song_chinh": null,
    "CT:nguoi_du_70_tuoi": {"vai": "bi_hai"},
    "DT:mt_heroine_cocaine_nhom": {"khoi_luong_gam": 3.5},
    "SK:da_bi_ket_an": [
      {"toi": "BLHS.175", "khoan": "BLHS.175.k1", "loi": "co_y",
       "hinh_phat": {"loai": "tu", "thang": 24},
       "ngay_chap_hanh_xong": "2024-10-01", "da_chap_hanh_xong_hp_bo_sung": true}
    ],
    "SK:da_bi_xu_phat_vphc": [{"hanh_vi": "HV:danh_bac_trai_phep", "chua_het_thoi_han": true}]
  },
  "so_lieu": {"gia_tri_tai_san": 1800000, "tuoi": 30, "ty_le_ton_thuong": [25], "so_lan_pham_toi": 1},
  "danh_gia": {"TC:co_tinh_chat_con_do": {"gia_tri": true, "ly_do": "đánh người vô cớ giữa đường"}}
}
```

Quy tắc:
- `su_kien`: khóa là id thực thể. Giá trị `true` / `false` / `null` (chưa biết) / object (có, kèm thuộc tính) / danh sách bản ghi (với `SK:da_bi_ket_an`, `SK:da_bi_xu_phat_vphc`). Danh sách rỗng `[]` nghĩa là **chắc chắn không có**. Không ghi khóa nghĩa là chưa biết.
- `so_lieu`: biến số trong `schema.json` mục `bien_so` (tiền tính bằng đồng, khối lượng ma túy trong thuộc tính thực thể tính bằng gam hoặc ml).
- `danh_gia`: kết quả **định tính** do LLM đánh giá, luôn kèm `ly_do`. Chỉ dùng cho thực thể có cờ định tính. Code in rõ là "LLM đánh giá".
- Thực thể `nguon = derived` (loại tội, tái phạm, chưa xóa án tích…): **không ghi vào phiếu**, code tự suy ra. Nếu vẫn ghi, code chỉ dùng khi không tự tính được.
- Thực thể `input` có `suy_ra_duoc` (nhóm tuổi, phạm tội 02 lần trở lên, chuyên nghiệp, lần đầu…): có thể ghi thẳng; nếu không ghi, code suy ra từ `so_lieu`/định nghĩa.
- Bản ghi `SK:da_bi_ket_an`: nên có `toi`, `khoan` (để code tính loại tội theo Điều 9), `loi`, `hinh_phat {loai, thang}` và **một** mốc chấp hành xong (`ngay_chap_hanh_xong` hoặc `thang_tu_khi_chap_hanh_xong`). Thiếu mốc thì án tích ra CHƯA RÕ.

## 7. Cách dùng `tra.py` (tìm điều luật liên quan)

```
python3 tra.py khop "lấy trộm điện thoại của người chạy xe ôm"     # (a) câu chữ → thực thể
python3 tra.py nguoc HV:trom_cap                                  # (b) thực thể → khoản/điểm
python3 tra.py mo-rong BLHS.173.k1.b --sau 1                      # (c) mở rộng
python3 tra.py hanh-vi BLHS.173                                   # hành vi chính của điều tội
python3 tra.py hoi "trộm điện thoại 1,8 triệu, từng bị kết án"    # (a)→(e) gộp, có lọc theo hành vi
python3 tra.py xem BLHS.173.k1 BLHS.52.k1.h --day-du              # (e) nguyên văn + vị trí
python3 tra.py tim "phương tiện kiếm sống"                        # (f) tìm từ khóa trên nguyên văn
python3 tra.py thuc-the HV DT                                     # danh sách thực thể để viết phiếu
```
Thêm `--json` để lấy kết quả máy đọc. Mỗi node trả về kèm **lý do** nó được chọn (đường đi trên đồ thị).

Cách `hoi` hoạt động:
1. Khớp câu chữ với `ten`, `goi_khac`, `mau` của thực thể và tội (theo ranh giới từ, ưu tiên cụm dài).
2. Đi ngược từ thực thể (và họ hàng 1 bước qua `la_dang_cua`/`la_loai_cua`) về khoản/điểm có bộ ba nhắc tới nó.
3. Mở rộng: lên khoản/điều cha, các khung của điều (`CO_KHUNG`), `DAN_CHIEU`, `goi` trong biểu thức, nơi định nghĩa thực thể (`dinh_nghia_tai`, `suy_ra_theo`), hướng dẫn NQ04 (`HUONG_DAN`).
4. Lọc theo hành vi chính: giữ node của điều tội có hành vi chính (co_hanh_vi ở khoản CAU_THANH) trùng hành vi trong câu. Node phần chung, NQ04, BLTTHS luôn giữ. Tên tội chỉ dùng để lọc khi câu không nêu hành vi.
5. In danh sách điều `ap_dung_chung` (luôn phải xét: Điều 8–17, 50–58, 65, 69–73).

`tra.py` chỉ tìm ứng viên. Kết luận phải đến từ `chay.py` hoặc từ việc đọc nguyên văn.

## 8. Cách dùng `chay.py` (suy luận)

```
python3 chay.py --su-kien vi-du/03-trom-xe-om.json --toi BLHS.173 --gon --sau 2
python3 chay.py --su-kien phieu.json --node BLHS.53.k1 --node BLHS.52.k1.h
python3 chay.py --su-kien phieu.json --node BLHS.70.k2 --ban-ghi 0        # chạy trên bản ghi kết án số 0
python3 chay.py --su-kien phieu.json --node BLHS.12.k2 --khoan BLHS.173.k1 # đặt khung đang xét
python3 chay.py --su-kien phieu.json --tong-hop                           # Điều 55, đọc so_lieu.hinh_phat_cac_toi
python3 chay.py --su-kien phieu.json --chua-dat BLHS.173.k2               # Điều 57 k3
python3 chay.py --su-kien phieu.json --toi BLHS.173 --json                # máy đọc
```

`--toi` làm các việc sau:
1. Chạy cấu thành cơ bản (biểu thức trên node Điều).
2. Chạy mọi khung (`CO_KHUNG`). **Khung áp dụng** = khung cao nhất cho ĐÚNG. Khung cao hơn đang CHƯA RÕ được liệt kê là "nhánh chưa rõ": cần thêm dữ kiện trước khi kết luận.
3. Ghi **sổ đã dùng**: thực thể ở các lá ĐÚNG thực sự làm khung được chọn (và khoản 1) đúng. Theo NQ04.5.k2.a, tình tiết định khung ở khoản khác cũng ĐÚNG được ghi sổ thêm.
4. Chạy phần chung: Điều 12, 53, 52 k1 (từng điểm), 51 k1 (từng điểm), 51 k2, 54, 65, BLTTHS 155 k1. Điểm 51/52 trùng sổ đã dùng thì bị **LOẠI TRỪ** (SAI, có ghi lý do). Trùng gián tiếp (qua thành phần định nghĩa, ví dụ "đã bị kết án" nằm trong "tái phạm") thì vẫn ĐÚNG nhưng có ghi chú **"cần xác nhận"**.
5. Loại tội theo Điều 9 (`SUY_RA`).

Mỗi dòng chuỗi lập luận có: vị trí + nguyên văn rút gọn, giá trị, lý do (giá trị phiếu, cụm số gốc, "suy ra theo…", "định tính…"). Gọi vòng bị chặn và báo "chặn gọi vòng". Ngày phạm tội trước ngày hiệu lực của chữ hiện tại thì có **CẢNH BÁO** (có thể phải dùng bản cũ, ngoài đồ thị).

## 9. Khi trả lời người dùng
- Trích nguyên văn bằng `tra.py xem`, ghi `vi_tri`.
- Nêu rõ kết quả ĐÚNG / SAI / CHƯA RÕ và dữ kiện còn thiếu.
- Kết luận suy ra (chưa có luật sư xác nhận) ghi "cần xác nhận". Mọi chỗ code in "cần xác nhận" phải giữ nguyên trong câu trả lời.
- Không có trong đồ thị thì nói "ngoài đồ thị".

## 10. Danh sách thực thể

Sinh bằng `python3 tra.py thuc-the` (ngày dựng: xem `do-thi.json` trường `ngay_dung`). Cột 3: `input` = ghi trong phiếu; `derived` = code suy ra; "suy ra được" = có thể bỏ trống để code suy ra; "định tính" = cần đánh giá, ghi vào `danh_gia`.

### HV

| id | tên | nguồn |
|---|---|---|
| `HV:bat_coc_lam_con_tin` | bắt cóc người khác làm con tin | input |
| `HV:bo_tron` | bỏ trốn để chiếm đoạt | input |
| `HV:che_giau_toi_pham` | che giấu người phạm tội, dấu vết, tang vật | input |
| `HV:chiem_doat_chat_ma_tuy` | chiếm đoạt chất ma túy | input |
| `HV:chiem_doat_tai_san` | chiếm đoạt tài sản | input |
| `HV:chiem_giu_trai_phep` | cố tình không trả lại tài sản bị giao nhầm hoặc tìm được, bắt được | input |
| `HV:chua_chap_su_dung_ma_tuy` | chứa chấp việc sử dụng trái phép chất ma túy | input |
| `HV:co_tinh_khong_tra` | đến hạn có điều kiện nhưng cố tình không trả | input |
| `HV:co_y_gay_thuong_tich` | cố ý gây thương tích hoặc gây tổn hại cho sức khỏe | input |
| `HV:cong_nhien_chiem_doat` | công nhiên chiếm đoạt tài sản | input |
| `HV:cuong_ep_mien_cuong_giao_cau` | dùng thủ đoạn khiến nạn nhân miễn cưỡng giao cấu | input |
| `HV:cuop_giat` | cướp giật tài sản | input |
| `HV:dam_o` | hành vi dâm ô | input |
| `HV:danh_bac_trai_phep` | đánh bạc trái phép | input |
| `HV:de_doa_dung_vu_luc` | đe dọa dùng vũ lực (ngay tức khắc) | input |
| `HV:de_doa_se_dung_vu_luc_uy_hiep_tinh_than` | đe dọa sẽ dùng vũ lực hoặc uy hiếp tinh thần | input |
| `HV:dung_thu_doan_gian_doi` | dùng thủ đoạn gian dối | input |
| `HV:dung_vu_luc` | dùng vũ lực | input |
| `HV:giao_cau` | giao cấu | input |
| `HV:hanh_vi_lam_te_liet_chong_cu` | hành vi khác làm người bị tấn công không thể chống cự | input |
| `HV:huy_hoai_lam_hu_hong_tai_san` | hủy hoại hoặc cố ý làm hư hỏng tài sản | input |
| `HV:khong_to_giac` | không tố giác tội phạm | input |
| `HV:mua_ban_trai_phep_ma_tuy` | mua bán trái phép chất ma túy | input |
| `HV:nhan_tai_san_qua_hop_dong` | vay, mượn, thuê hoặc nhận tài sản bằng hợp đồng | input |
| `HV:quan_he_tinh_duc_khac` | thực hiện hành vi quan hệ tình dục khác | input |
| `HV:san_xuat_trai_phep_ma_tuy` | sản xuất trái phép chất ma túy | input |
| `HV:su_dung_tai_san_vao_muc_dich_bat_hop_phap` | sử dụng tài sản vào mục đích bất hợp pháp | input |
| `HV:su_dung_trai_phep_tai_san` | sử dụng trái phép tài sản của người khác | input |
| `HV:tang_tru_trai_phep_ma_tuy` | tàng trữ trái phép chất ma túy | input |
| `HV:thieu_trach_nhiem_de_thiet_hai_tai_san` | thiếu trách nhiệm để mất mát, hư hỏng, lãng phí tài sản | input |
| `HV:to_chuc_danh_bac_ga_bac` | tổ chức đánh bạc hoặc gá bạc | input |
| `HV:to_chuc_su_dung_ma_tuy` | tổ chức sử dụng trái phép chất ma túy | input |
| `HV:trom_cap` | trộm cắp tài sản | input |
| `HV:van_chuyen_trai_phep_ma_tuy` | vận chuyển trái phép chất ma túy | input |
| `HV:vo_y_gay_thiet_hai_tai_san` | vô ý gây thiệt hại cho tài sản | input |

### DT

| id | tên | nguồn |
|---|---|---|
| `DT:bao_vat_quoc_gia` | bảo vật quốc gia | input |
| `DT:chat_ma_tuy` | chất ma túy | input |
| `DT:di_vat_co_vat` | di vật, cổ vật | input |
| `DT:hang_cuu_tro` | hàng cứu trợ | input |
| `DT:mt_heroine_cocaine_nhom` | Heroine, Cocaine, Methamphetamine, Amphetamine, Ketamine, Fentanyl, MDMA hoặc XLR-11 | input; thuộc tính: khoi_luong_gam |
| `DT:mt_khac_the_long` | các chất ma túy khác ở thể lỏng | input; thuộc tính: the_tich_ml |
| `DT:mt_khac_the_ran` | các chất ma túy khác ở thể rắn | input; thuộc tính: khoi_luong_gam |
| `DT:mt_la_coca_can_sa` | lá cây côca, lá khát, lá/rễ/thân/cành/hoa/quả cây cần sa hoặc bộ phận cây khác có chứa chất ma túy | input; thuộc tính: khoi_luong_gam |
| `DT:mt_nhieu_chat` | 02 chất ma túy trở lên | input; thuộc tính: so_chat, tuong_duong_diem |
| `DT:mt_nhua_thuoc_phien_can_sa_coca` | nhựa thuốc phiện, nhựa cần sa hoặc cao côca | input; thuộc tính: khoi_luong_gam |
| `DT:mt_qua_thuoc_phien_kho` | quả thuốc phiện khô | input; thuộc tính: khoi_luong_gam |
| `DT:mt_qua_thuoc_phien_tuoi` | quả thuốc phiện tươi | input; thuộc tính: khoi_luong_gam |
| `DT:phuong_tien_kiem_song_chinh` | phương tiện kiếm sống chính của người bị hại và gia đình họ | input |
| `DT:tai_san_bi_giao_nham_tim_duoc` | tài sản bị giao nhầm hoặc do mình tìm được, bắt được | input |
| `DT:tai_san_cua_nguoi_khac` | tài sản của người khác | input |
| `DT:tai_san_nha_nuoc_co_quan_to_chuc` | tài sản của Nhà nước, cơ quan, tổ chức, doanh nghiệp | input |
| `DT:tien_hien_vat_danh_bac` | tiền hoặc hiện vật dùng đánh bạc | input |

### CT

| id | tên | nguồn |
|---|---|---|
| `CT:nguoi_bao_chua` | người bào chữa | input |
| `CT:nguoi_bi_hai` | người bị hại | input |
| `CT:nguoi_bi_han_che_kha_nang_nhan_thuc` | người bị hạn chế khả năng nhận thức | input |
| `CT:nguoi_co_cong_cach_mang_than_nhan_liet_si` | người có công với cách mạng hoặc cha, mẹ, vợ, chồng, con của liệt sĩ | input |
| `CT:nguoi_co_nhiem_vu_quan_ly_tai_san` | người có nhiệm vụ trực tiếp quản lý tài sản của Nhà nước, cơ quan, tổ chức | input |
| `CT:nguoi_dang_cai_nghien` | người đang cai nghiện | input |
| `CT:nguoi_du_70_tuoi` | người đủ 70 tuổi trở lên | input, suy ra được |
| `CT:nguoi_duoc_minh_cham_soc_giao_duc_chua_benh` | người mà người phạm tội có trách nhiệm chăm sóc, giáo dục, chữa bệnh | input |
| `CT:nguoi_duoi_10_tuoi` | người dưới 10 tuổi | input, suy ra được |
| `CT:nguoi_duoi_13_tuoi` | người dưới 13 tuổi | input, suy ra được |
| `CT:nguoi_duoi_16_tuoi` | người dưới 16 tuổi | input, suy ra được |
| `CT:nguoi_duoi_18_tuoi` | người dưới 18 tuổi | input, suy ra được |
| `CT:nguoi_gia_yeu_om_dau` | người già yếu, ốm đau | input |
| `CT:nguoi_giup_suc` | người giúp sức | input |
| `CT:nguoi_khong_the_tu_ve` | người không có khả năng tự vệ / ở trong tình trạng không thể tự vệ được | input |
| `CT:nguoi_khuyet_tat_nang` | người khuyết tật nặng hoặc khuyết tật đặc biệt nặng | input, suy ra được; thuộc tính: suy_giam_kha_nang_lao_dong |
| `CT:nguoi_le_thuoc` | người lệ thuộc người phạm tội (vật chất, tinh thần, công tác…) | input |
| `CT:nguoi_nuoi_duong_chua_benh_cho_minh` | người nuôi dưỡng, chữa bệnh cho mình | input |
| `CT:nguoi_thi_hanh_cong_vu` | người đang thi hành công vụ | input |
| `CT:nguoi_thuc_hanh` | người thực hành | input |
| `CT:nguoi_to_chuc` | người tổ chức (chủ mưu, cầm đầu, chỉ huy) | input |
| `CT:nguoi_tu_du_13_den_duoi_16_tuoi` | người từ đủ 13 tuổi đến dưới 16 tuổi | input, suy ra được |
| `CT:nguoi_tu_du_13_den_duoi_18_tuoi` | người từ đủ 13 tuổi đến dưới 18 tuổi | input, suy ra được |
| `CT:nguoi_tu_du_16_den_duoi_18_tuoi` | người từ đủ 16 tuổi đến dưới 18 tuổi | input, suy ra được |
| `CT:nguoi_xui_giuc` | người xúi giục | input |
| `CT:ong_ba_cha_me_thay_co` | ông, bà, cha, mẹ, thầy giáo, cô giáo của mình | input |
| `CT:phap_nhan_thuong_mai` | pháp nhân thương mại | input |
| `CT:phu_nu_co_thai` | phụ nữ có thai | input |
| `CT:than_thich_nguoi_pham_toi` | ông, bà, cha, mẹ, con, cháu, anh chị em ruột, vợ hoặc chồng của người phạm tội | input |

### SK

| id | tên | nguồn |
|---|---|---|
| `SK:bi_hai_xin_giam_nhe` | người bị hại hoặc người đại diện xin giảm nhẹ hình phạt | input |
| `SK:bi_toa_bac_don_xoa_an_tich` | bị Tòa án bác đơn xin xóa án tích | input; thuộc tính: lan, ngay |
| `SK:bien_dang_vung_mat` | gây thương tích làm biến dạng vùng mặt | input |
| `SK:chu_so_huu_yeu_cau_nhan_lai` | chủ sở hữu, người quản lý hợp pháp hoặc cơ quan có trách nhiệm đã yêu cầu nhận lại tài sản | input |
| `SK:da_bi_ket_an` | đã bị kết án | input; thuộc tính: toi, khoan, hang_loai_toi, loi, hinh_phat, ngay_chap_hanh_xong, thang_tu_khi_chap_hanh_xong, ngay_het_thoi_hieu_thi_hanh, da_chap_hanh_xong_hp_bo_sung, ngay_xong_hp_bo_sung, mien_hinh_phat, da_duoc_xoa_an_tich, la_tai_pham |
| `SK:da_bi_xu_ly_ky_luat` | đã bị xử lý kỷ luật về hành vi này | input |
| `SK:da_bi_xu_phat_vphc` | đã bị xử phạt vi phạm hành chính | input; thuộc tính: hanh_vi, dieu, chua_het_thoi_han, ngay |
| `SK:dang_bi_giu_tam_giam_chap_hanh_an` | đang bị giữ, tạm giữ, tạm giam, chấp hành án phạt tù, biện pháp giáo dục, cai nghiện bắt buộc | input |
| `SK:dang_chap_hanh_ban_an` | đang phải chấp hành một bản án | input |
| `SK:dang_trong_thoi_gian_thu_thach` | đang trong thời gian thử thách án treo | input |
| `SK:gay_benh_nguy_hiem` | gây bệnh nguy hiểm cho người khác | input; thuộc tính: so_nguoi |
| `SK:gay_roi_loan_tam_than` | gây rối loạn tâm thần và hành vi của nạn nhân | input |
| `SK:hanh_vi_trai_phap_luat_cua_nan_nhan` | hành vi trái pháp luật của nạn nhân | input; thuộc tính: nghiem_trong, xam_pham_nguoi_pham_toi_hoac_than_thich |
| `SK:hau_qua_chet_nguoi` | làm chết người | input, suy ra được |
| `SK:lam_nan_nhan_co_thai` | làm nạn nhân có thai | input |
| `SK:nan_nhan_tu_sat` | làm nạn nhân tự sát | input |
| `SK:rut_yeu_cau_khoi_to` | người đã yêu cầu khởi tố rút yêu cầu | input |
| `SK:vi_pham_nghia_vu_thu_thach` | cố ý vi phạm nghĩa vụ trong thời gian thử thách | input; thuộc tính: so_lan |
| `SK:yeu_cau_khoi_to_cua_bi_hai` | có yêu cầu khởi tố của bị hại hoặc người đại diện | input |

### TT

| id | tên | nguồn |
|---|---|---|
| `TT:bi_kich_dong_manh` | trạng thái tinh thần bị kích động mạnh | input |
| `TT:bi_kich_dong_tinh_than` | bị kích động về tinh thần do hành vi trái pháp luật của nạn nhân | input |
| `TT:chua_xoa_an_tich` | chưa được xóa án tích | derived, suy ra được |
| `TT:mat_kha_nang_nhan_thuc_do_ruou_bia` | mất khả năng nhận thức/điều khiển hành vi do dùng rượu, bia, chất kích thích | input |

### TC

| id | tên | nguồn |
|---|---|---|
| `TC:anh_huong_xau_an_ninh_trat_tu` | gây ảnh hưởng xấu đến an ninh, trật tự, an toàn xã hội | input, định tính |
| `TC:ban_ma_tuy_cho_nguoi_duoi_16` | bán ma túy cho người dưới 16 tuổi | input |
| `TC:bi_de_doa_cuong_buc` | phạm tội vì bị người khác đe dọa hoặc cưỡng bức | input |
| `TC:bi_ep_buoc_rut_yeu_cau` | rút yêu cầu khởi tố do bị ép buộc, cưỡng bức | input |
| `TC:bi_hai_cung_co_loi` | người bị hại cũng có lỗi hoặc thiệt hại do lỗi của người thứ ba | input |
| `TC:biet_minh_nhiem_hiv` | biết mình bị nhiễm HIV mà vẫn phạm tội | input |
| `TC:biet_nan_nhan_co_thai` | biết là (nạn nhân) có thai | input |
| `TC:biet_ro_nguoi_bi_xui_giuc_duoi_18` | biết rõ người bị xúi giục là người dưới 18 tuổi | input |
| `TC:biet_ro_toi_pham` | biết rõ tội phạm đang được chuẩn bị, đang/đã được thực hiện | input |
| `TC:cau_ket_chat_che` | câu kết chặt chẽ giữa những người cùng thực hiện tội phạm | input |
| `TC:cha_me_co_thanh_tich` | có cha, mẹ được tặng nhiều giấy khen, bằng khen | input |
| `TC:chua_gay_thiet_hai_hoac_khong_lon` | phạm tội nhưng chưa gây thiệt hại hoặc gây thiệt hại không lớn | input |
| `TC:chua_lan_nao_bi_truy_cuu` | mỗi lần đều đủ yếu tố cấu thành nhưng chưa lần nào bị truy cứu TNHS, chưa hết thời hiệu | input |
| `TC:chuan_bi_cong_cu_phuong_tien` | tìm kiếm, sửa soạn công cụ, phương tiện hoặc tạo điều kiện để thực hiện tội phạm | input |
| `TC:co_benh_han_che_nhan_thuc_dieu_khien` | người phạm tội có bệnh bị hạn chế khả năng nhận thức hoặc điều khiển hành vi | input |
| `TC:co_phuong_tien_phuc_vu_danh_bac` | tổ chức nơi cầm cố, lắp đặt thiết bị, phân công canh gác, sắp đặt lối thoát, dùng phương tiện trợ giúp đánh bạc | input |
| `TC:co_than_nhan_anh_hung` | có mẹ/bà là Bà mẹ Việt Nam anh hùng; cha, mẹ, ông, bà là Anh hùng | input |
| `TC:co_tinh_chat_chuyen_nghiep` | có tính chất chuyên nghiệp | input, suy ra được |
| `TC:co_tinh_chat_con_do` | có tính chất côn đồ | input |
| `TC:co_tinh_chat_loan_luan` | có tính chất loạn luân | input |
| `TC:co_tinh_thuc_hien_den_cung` | cố tình thực hiện tội phạm đến cùng | input |
| `TC:co_to_chuc` | phạm tội có tổ chức | input |
| `TC:dau_thu` | đầu thú | input |
| `TC:de_che_giau_toi_pham_khac` | để che giấu tội phạm khác | input |
| `TC:dong_co_de_hen` | động cơ đê hèn | input |
| `TC:dung_axit_hoa_chat_nguy_hiem` | dùng a-xít nguy hiểm hoặc hóa chất nguy hiểm | input |
| `TC:dung_chat_chay_no` | dùng chất nguy hiểm về cháy, nổ | input |
| `TC:dung_hung_khi_nguy_hiem` | dùng hung khí nguy hiểm | input |
| `TC:dung_phuong_tien_nguy_hiem` | sử dụng phương tiện nguy hiểm | input |
| `TC:dung_thu_doan_nguy_hiem` | dùng thủ đoạn nguy hiểm | input |
| `TC:dung_thu_doan_tan_ac` | dùng thủ đoạn tàn ác | input |
| `TC:dung_thu_doan_tinh_vi` | dùng thủ đoạn tinh vi | input |
| `TC:dung_thu_doan_xao_quyet` | dùng thủ đoạn xảo quyệt | input |
| `TC:dung_vat_lieu_no` | dùng vật liệu nổ | input |
| `TC:dung_vu_khi` | dùng vũ khí | input |
| `TC:han_che_nhan_thuc_khong_do_loi_minh` | bị hạn chế khả năng nhận thức mà không phải do lỗi của mình | input |
| `TC:hanh_dong_xao_quyet_hung_han_tron_tranh` | có hành động xảo quyệt hoặc hung hãn nhằm trốn tránh hoặc che giấu tội phạm | input |
| `TC:hanh_hung_de_tau_thoat` | hành hung để tẩu thoát | input |
| `TC:hoan_canh_dac_biet_kho_khan` | phạm tội vì hoàn cảnh đặc biệt khó khăn không do mình gây ra | input |
| `TC:hoan_canh_gia_dinh_kho_khan_con_nho` | có từ 03 con nhỏ dưới 15 tuổi hoặc con khuyết tật nặng, bệnh hiểm nghèo… gia đình khó khăn | input; thuộc tính: so_con_duoi_15 |
| `TC:hoat_dong_khang_chien_chua_co_huan_chuong` | người hoạt động kháng chiến… chưa có Huân chương, Huy chương | input |
| `TC:hua_hen_truoc` | có hứa hẹn trước (với người phạm tội) | input |
| `TC:khong_can_bat_chap_hanh_tu` | xét thấy không cần phải bắt chấp hành hình phạt tù (Điều 65) | input, định tính |
| `TC:khong_co_kha_nang_tra_lai` | dẫn đến không có khả năng trả lại tài sản | input |
| `TC:khong_thuc_hien_duoc_den_cung_ngoai_y_muon` | không thực hiện được đến cùng vì nguyên nhân ngoài ý muốn | input |
| `TC:lac_hau` | phạm tội do lạc hậu | input |
| `TC:lap_cong_chuoc_toi` | lập công chuộc tội | input |
| `TC:lay_loi_bat_chinh_lam_nguon_thu_nhap` | lấy khoản lợi bất chính thu được từ việc phạm tội làm nguồn thu nhập | input |
| `TC:loi_co_y` | lỗi cố ý | input |
| `TC:loi_dung_chien_tranh_khan_cap` | lợi dụng hoàn cảnh chiến tranh, tình trạng khẩn cấp | input |
| `TC:loi_dung_chuc_vu_quyen_han` | lợi dụng chức vụ, quyền hạn | input |
| `TC:loi_dung_danh_nghia_co_quan_to_chuc` | lợi dụng danh nghĩa cơ quan, tổ chức | input |
| `TC:loi_dung_kho_khan_dac_biet_khac` | lợi dụng những khó khăn đặc biệt khác của xã hội | input |
| `TC:loi_dung_thien_tai_dich_benh` | lợi dụng thiên tai, dịch bệnh | input |
| `TC:loi_dung_tinh_trang_khong_the_tu_ve` | lợi dụng tình trạng không thể tự vệ được của nạn nhân | input |
| `TC:loi_vo_y` | lỗi vô ý | input |
| `TC:ngan_chan_giam_tac_hai` | đã ngăn chặn hoặc làm giảm bớt tác hại của tội phạm | input |
| `TC:nham_ban_van_chuyen_san_xuat_ma_tuy` | nhằm mục đích mua bán, vận chuyển, sản xuất (hoặc tàng trữ) trái phép chất ma túy | input |
| `TC:nham_muc_dich_giao_cau` | nhằm mục đích giao cấu / quan hệ tình dục khác | input |
| `TC:nhan_than_tot` | nhân thân tốt, không cần bắt chấp hành hình phạt tù (Điều 65) | input, định tính |
| `TC:nhieu_nguoi_xam_hai_mot_nguoi` | nhiều người hiếp/cưỡng dâm một người | input |
| `TC:nhieu_tien_bo_thu_thach` | có nhiều tiến bộ trong thời gian thử thách | input, định tính |
| `TC:pham_toi_02_lan_tro_len` | phạm tội 02 lần trở lên | input, suy ra được |
| `TC:pham_toi_lan_dau` | phạm tội lần đầu | input, suy ra được |
| `TC:phuc_vu_cong_tac_dot_xuat` | phạm tội vì phục vụ yêu cầu công tác đột xuất | input |
| `TC:qua_bien_gioi` | qua biên giới | input |
| `TC:su_dung_dia_diem_cua_minh` | sử dụng địa điểm thuộc quyền sở hữu hoặc quản lý của mình | input |
| `TC:su_dung_mang_internet_dien_tu` | sử dụng mạng internet, mạng máy tính, mạng viễn thông, phương tiện điện tử để phạm tội | input |
| `TC:su_dung_nguoi_duoi_16_vao_pham_toi` | sử dụng người dưới 16 tuổi vào việc phạm tội | input |
| `TC:thanh_khan_khai_bao_an_nan` | thành khẩn khai báo, ăn năn hối cải | input |
| `TC:thanh_tich_xuat_sac` | có thành tích xuất sắc trong sản xuất, chiến đấu, học tập hoặc công tác | input |
| `TC:thu_doan_gay_nguy_hai_cho_nhieu_nguoi` | thủ đoạn hoặc phương tiện có khả năng gây nguy hại cho nhiều người | input |
| `TC:thu_doan_khac` | thủ đoạn khác (cưỡng ép) | input, định tính |
| `TC:thue_hoac_duoc_thue` | thuê hoặc được thuê gây thương tích | input |
| `TC:tich_cuc_hop_tac` | tích cực hợp tác với cơ quan có trách nhiệm | input |
| `TC:tien_bo_ro_ret_lap_cong` | có biểu hiện tiến bộ rõ rệt và đã lập công, được đề nghị (Điều 72) | input, định tính |
| `TC:tinh_trang_le_thuoc_quan_bach` | nạn nhân đang lệ thuộc người phạm tội hoặc trong tình trạng quẫn bách | input |
| `TC:trai_y_muon_nan_nhan` | trái với ý muốn của nạn nhân | input |
| `TC:tu_nguyen_boi_thuong_khac_phuc` | tự nguyện sửa chữa, bồi thường thiệt hại hoặc khắc phục hậu quả | input |
| `TC:tu_nguyen_nop_lai_thu_loi` | tự nguyện nộp lại ít nhất một phần hai tiền thu lợi bất chính hoặc tiền phạt bổ sung | input; thuộc tính: ty_le |
| `TC:tu_thu` | người phạm tội tự thú | input |
| `TC:tu_y_cham_dut` | tự mình không thực hiện tội phạm đến cùng, tuy không có gì ngăn cản | input |
| `TC:vai_tro_khong_dang_ke` | người giúp sức có vai trò không đáng kể | input |
| `TC:vi_ly_do_cong_vu_cua_nan_nhan` | vì lý do công vụ của nạn nhân/người bị hại | input |
| `TC:vi_vu_loi` | vì vụ lợi | input |
| `TC:vuot_qua_gioi_han_phong_ve_chinh_dang` | vượt quá giới hạn phòng vệ chính đáng | input |
| `TC:vuot_qua_muc_can_thiet_khi_bat_giu` | vượt quá mức cần thiết khi bắt giữ người phạm tội | input |
| `TC:vuot_qua_yeu_cau_tinh_the_cap_thiet` | vượt quá yêu cầu của tình thế cấp thiết | input |
| `TC:xui_giuc_nguoi_duoi_18` | xúi giục người dưới 18 tuổi phạm tội | input |

### KN

| id | tên | nguồn |
|---|---|---|
| `KN:an_tich` | án tích | input |
| `KN:an_treo` | án treo | input |
| `KN:che_giau_toi_pham` | che giấu tội phạm | input |
| `KN:chuan_bi_pham_toi` | chuẩn bị phạm tội | input |
| `KN:dau_hieu_dinh_toi_dinh_khung` | dấu hiệu định tội hoặc định khung | input |
| `KN:dong_pham` | đồng phạm | input |
| `KN:hinh_phat_chinh_da_tuyen` | hình phạt chính đã tuyên | input |
| `KN:hinh_phat_duoi_muc_thap_nhat` | quyết định hình phạt dưới mức thấp nhất của khung | input |
| `KN:khoi_to_theo_yeu_cau_bi_hai` | khởi tố vụ án hình sự theo yêu cầu của bị hại | input |
| `KN:khong_to_giac_toi_pham` | không tố giác tội phạm | input |
| `KN:khung_hinh_phat` | khung hình phạt | input |
| `KN:nhom_toi_pham` | nhóm tội phạm | input |
| `KN:pham_toi_chua_dat` | phạm tội chưa đạt | input |
| `KN:tai_pham` | tái phạm | derived, suy ra được |
| `KN:tai_pham_nguy_hiem` | tái phạm nguy hiểm | derived, suy ra được |
| `KN:tinh_tiet_giam_nhe` | tình tiết giảm nhẹ trách nhiệm hình sự | input |
| `KN:tinh_tiet_tang_nang` | tình tiết tăng nặng trách nhiệm hình sự | input |
| `KN:toi_dac_biet_nghiem_trong` | tội phạm đặc biệt nghiêm trọng | derived, suy ra được |
| `KN:toi_it_nghiem_trong` | tội phạm ít nghiêm trọng | derived, suy ra được |
| `KN:toi_nghiem_trong` | tội phạm nghiêm trọng | derived, suy ra được |
| `KN:toi_pham` | tội phạm | input |
| `KN:toi_rat_nghiem_trong` | tội phạm rất nghiêm trọng | derived, suy ra được |
| `KN:tong_hop_hinh_phat` | tổng hợp hình phạt | input |
| `KN:tu_y_nua_chung_cham_dut` | tự ý nửa chừng chấm dứt việc phạm tội | input |
| `KN:tuoi_chiu_tnhs` | tuổi chịu trách nhiệm hình sự | derived, suy ra được |
| `KN:xoa_an_tich` | xóa án tích | input |
