# 02. Mô hình 3 lớp

Trạng thái: **nháp**. Ví dụ trực quan: `examples/vi-du-3-lop-173-175-53.html`.

## Lớp 1 · Cấu trúc văn bản

| Node | Khoá | Thuộc tính |
|---|---|---|
| `VanBan` | số hiệu | loại, ngày ban hành, hiệu lực, nguồn; cờ `ngoai_pham_vi`, `khong_co_trong_bo_nguon` |
| `Dieu` | (văn bản, số điều) | tiêu đề, chương, toàn văn; cờ `ap_dung_chung` |
| `Khoan` | (điều, số khoản) | nguyên văn, **vai trò** |
| `Diem` | (khoản, ký hiệu) | nguyên văn, **vai trò** |
| `HuongDan` | (văn bản, điều, khoản) | nguyên văn, ví dụ |
| `Toi` | tên tội | cách gọi khác |

Vai trò (danh sách nháp, chốt ở N3): `CAU_THANH`, `KHUNG_HP`, `HP_BO_SUNG`, `DIEU_KIEN`, `TINH_TIET_DINH_KHUNG`, `TINH_TIET`, `DINH_NGHIA`, `DIEU_KIEN_AP_DUNG`, `LOAI_TRU`, `THU_TUC`, `THAM_QUYEN`, `NGUYEN_TAC`.

| Cạnh | Từ → đến | Lấy bằng |
|---|---|---|
| `THUOC` | Diem → Khoan → Dieu → VanBan | parser |
| `LA_TOI` | Dieu → Toi | parser |
| `CO_KHUNG` | Dieu → Khoan khung | parser + quy tắc |
| `DAN_CHIEU` | Khoan/Diem → Dieu/Khoan | regex số điều |
| `HUONG_DAN` | HuongDan → Khoan/Diem | regex "quy định tại điểm … khoản … Điều …" |

## Lớp 2 · Ngữ nghĩa: thực thể dùng chung

> D4 thay phần nháp dưới đây bằng [Ontology v1](10-ontology-v1.md). Khi dựng mới dùng ID ổn định thay cho tên node.

Đây là lớp tạo ra **liên kết qua điểm chung**. Mỗi khoản/điểm được tách thành triplet trỏ tới các thực thể. Thực thể là node **dùng chung** giữa nhiều quy định.

| Loại thực thể | Ví dụ |
|---|---|
| `HV` hành vi | trộm cắp, lạm dụng tín nhiệm, chiếm đoạt tài sản, hành hung |
| `DT` đối tượng | tài sản của người khác, phương tiện kiếm sống chính, di vật cổ vật |
| `CT` chủ thể | người bị hại, người dưới 16 tuổi, phụ nữ có thai |
| `SK` sự kiện (quá khứ) | đã bị kết án, đã bị xử phạt VPHC |
| `TT` trạng thái | chưa xoá án tích |
| `TC` tính chất | lỗi cố ý, có tổ chức, tính chất chuyên nghiệp |
| `KN` khái niệm pháp lý | án tích, tái phạm, loại tội phạm |

Quan hệ (danh sách nháp, phải là **danh sách đóng**, chốt ở N2):

| Quan hệ | Từ → đến | Ví dụ |
|---|---|---|
| `co_hanh_vi` | Khoan/Diem → HV | (173 k1) → (trộm cắp) |
| `doi_tuong` | Khoan/Diem → DT | (173 k1 d) → (phương tiện kiếm sống chính) |
| `yeu_cau` | Khoan/Diem → SK/TT/TC | (173 k1 b) → (đã bị kết án) |
| `la_dang_cua` | HV → HV | (trộm cắp) → (chiếm đoạt tài sản) |
| `ve_hanh_vi` | SK → HV | (đã bị xử phạt VPHC) → (chiếm đoạt tài sản) |
| `la_trang_thai_cua` | TT → SK | (chưa xoá án tích) → (đã bị kết án) |
| `thuoc_ve` | DT → CT | (phương tiện kiếm sống chính) → (người bị hại) |
| `dung_khai_niem` | Khoan/Diem → KN | (173 k2 g) → (tái phạm nguy hiểm) |
| `dinh_nghia_tai` | KN/TC/TT → Khoan/Diem/VanBan | (chưa xoá án tích) → (Điều 70 k2) |

Ví dụ liên kết chỉ có ở lớp 2: Điều 53 k1 không ghi số điều nào, nhưng nối với 173 k1 b và 175 k1 qua hai node *đã bị kết án* và *chưa xoá án tích*.

Thực thể có **cách gọi khác** để khớp câu hỏi đời thường (án tích: "tiền án", "từng đi tù"…).

## Lớp 3 · Logic

Mỗi khoản/điểm có điều kiện mang một **biểu thức điều kiện** (thuộc tính, không phải cạnh). Biểu thức **dùng tên node lớp 2 làm từ vựng**:

```yaml
175.k1:
  HOAC:
    - gia_tri IN [4.000.000, 50.000.000)
    - VA:
      - gia_tri < 4.000.000
      - MOT_TRONG:
        - [SK:đã bị xử phạt VPHC, con_vi_pham]
        - [SK:đã bị kết án, TT:chưa xoá án tích]
        - [DT:phương tiện kiếm sống chính]
```

Nhìn ở lớp 2 thì 173 k1 và 175 k1 gần như giống nhau. Khác biệt (ngưỡng 2 triệu và 4 triệu) chỉ nằm ở lớp 3.

Cạnh và cờ thuộc lớp 3 (đề xuất mới, chốt ở N4):
- `LOAI_TRU`: quy định này chặn quy định kia (52 k2 chặn 52 k1; 71 k1 và 70 k1 không giao nhau).
- `SUY_RA`: quan hệ do code tính (khung có mức cao nhất 3 năm → ít nghiêm trọng theo Điều 9).
- `ap_dung_chung` (cờ trên Dieu): bộ quy tắc luôn xét, không cần cạnh.
- `kind: dinh_tinh` (cờ trên điều kiện): code không tự quyết.

Chi tiết ngôn ngữ biểu thức và cách chạy: [04-lop-logic.md](04-lop-logic.md).

## So với các dạng đồ thị khác
| | Graph view Obsidian | Đồ thị cũ (Agent-Graph-Rag) | Mô hình này |
|---|---|---|---|
| Node | ghi chú | điều (toàn văn) | khoản/điểm **và** thực thể |
| Cạnh có tên | không | có (3 loại) | có, danh sách đóng |
| Nối qua điểm chung | chỉ qua tag | không | có (lớp 2) |
| Logic | không | không | có (lớp 3) |
