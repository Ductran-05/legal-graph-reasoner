# 06. Kế thừa

Trạng thái: **nháp**. Chưa sao chép dữ liệu hay code nào; chỉ chép khi vào giai đoạn xây dựng, kèm test.

## Từ legal-reasoner-vn (`~/workspace/legal-reasoner-vn/design/`)
Chỉ đọc để tham khảo, không phụ thuộc.

| File | Lấy gì |
|---|---|
| `00-quyet-dinh-chot.md` | Q1–Q16, đề xuất giữ có chọn lọc: xem [00-quyet-dinh.md](00-quyet-dinh.md) |
| `01-kien-truc-tong-quan.md` | Ví dụ chạy từ đầu đến cuối (trộm xe máy 60 triệu, có tiền án), dùng làm ca kiểm thử thứ hai |
| `02-mo-hinh-du-lieu.md` | Số liệu graph cũ; danh sách vai trò nháp; mẫu từ điển khái niệm |
| `03-phan-tich-cau-hoi-va-truy-xuat.md` | Ý tưởng ba nguồn ứng viên (tuyến, dẫn chiếu, khối mặc định theo loại câu hỏi) |
| `04-ap-dung-quy-tac.md` | Yêu cầu cho bộ quy tắc (ba giá trị, không dùng trùng…) |
| `07-danh-gia-kha-thi.md` | Số liệu đo trên BLHS: 410 điều / 1.324 khoản / 2.833 điểm; 877/877 khoản khung trích được bằng regex; phân loại điều kiện |
| `vi-du-*.html`, `vi-du-subgraph-*.py` | Đã chép sang `examples/` |

## Từ Agent-Graph-Rag (`~/workspace/Agent-Graph-Rag`)
Repo giữ nguyên làm mốc so sánh, không sửa.

| Phần | Đường dẫn | Ghi chú |
|---|---|---|
| Văn bản luật gốc (.doc) | `NGUỒN VĂN BẢN PHÁP LUẬT HÌNH SỰ/` | 10 văn bản, gồm BLHS, BLTTHS, Luật XLVPHC, NQ 04/2025… |
| Văn bản luật đã xử lý | `data/raw/law/`, `data/raw/guidance/` | BLHS hợp nhất, 13 văn bản hướng dẫn |
| Parser điều/khoản/điểm | `vn_legal_graph/law/parse_blhs.py` | **Phải sửa:** chuẩn hoá NFC (mất 5 điều do NFD) |
| Bộ câu hỏi + chấm | `data/raw/questions.xlsx`, `vn_legal_graph/qa/scoring.py`, `citations.py`, `auto_gold.py` | Bắt buộc để so với hệ thống cũ |
| Embedding, LLM client, chạy Kaggle/Modal | `vn_legal_graph/embedding.py`, `llm.py`, `notebooks/`, `modal_app.py` | Nếu giữ cùng mô hình (N9) |

## Không lấy
- Pipeline đoán tội từ bản án, crawler bản án.
- Các lớp vá bằng regex trong `reasoning/` của hệ thống cũ: thay bằng lớp logic. Có thể đọc lại để lấy danh sách lỗi cần xử lý.
