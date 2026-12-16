# Ví dụ minh hoạ thiết kế

| File | Nội dung |
|---|---|
| `vi-du-3-lop-173-175-53.html` | Subgraph nhỏ: 173 k1 (a, b, d), 175 k1, 53 k1. Ba nút bật lớp 1 → 2 → 3 để so cách liên kết qua dẫn chiếu với cách liên kết qua thực thể dùng chung. Viết tay. |
| `vi-du-subgraph-dieu-173.html` | Subgraph lớn quanh Điều 173 (87 node, 138 triplet). Ví dụ một câu hỏi chạy 13 bước; mở thẳng một bước bằng `#buoc-7`. **Chưa có lớp 2 đầy đủ**: mới có 10 node khái niệm. |
| `vi-du-thiet-ke-hien-tai.html` | **Bản đồ thiết kế hiện tại** (31 node, 47 cạnh): có đủ mọi loại node, cạnh, cờ của 02–04 (Văn bản, Tội, Hướng dẫn, KN, `dinh_nghia_tai`, LOAI_TRU, SUY_RA, gọi, `ap_dung_chung`, `dinh_tinh`). Chạy câu hỏi của 03 qua B1–B6 (`#buoc-4`) và liệt kê 9 chỗ thiết kế còn hở (`#ho-3`). Sinh bằng `vi-du-thiet-ke-build.py` + `vi-du-thiet-ke-template.html`. |
| `vi-du-subgraph-build.py` + `vi-du-subgraph-template.html` | Script sinh file lớn. Nguyên văn điều luật được lấy thẳng từ file nguồn. |

## Sinh lại file lớn
Script đọc văn bản đã chuyển sang `.txt`:

```bash
SRC="$HOME/workspace/Agent-Graph-Rag/NGUỒN VĂN BẢN PHÁP LUẬT HÌNH SỰ"
OUT=/tmp/lgr-src && mkdir -p $OUT
textutil -convert txt -output $OUT/blhs.txt   "$SRC/1. Bộ luật hình sự 2015.doc"
textutil -convert txt -output $OUT/nq.txt     "$SRC/7. Nghị quyết 04 về các tình tiết tăng nặng, giảm nhẹ trách nhiệm hình sự.doc"
textutil -convert txt -output $OUT/xlvphc.txt "$SRC/4. Luật xử lý vi phạm hành chính 2012.doc"
python3 -I examples/vi-du-subgraph-build.py $OUT examples/vi-du-subgraph-template.html examples/vi-du-subgraph-dieu-173.html
python3 -I examples/vi-du-thiet-ke-build.py $OUT examples/vi-du-thiet-ke-template.html examples/vi-du-thiet-ke-hien-tai.html
```

Nhãn ngắn, vai trò, thuộc tính và biểu thức điều kiện trong các ví dụ là **bản nháp**, chưa được luật sư kiểm. Bước 10 của ví dụ lớn (tái phạm không được tính tăng nặng khi án tích đã là dấu hiệu định tội) cần xác nhận.
