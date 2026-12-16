# Vòng 4 · Kiểm tra 546 tên còn lại

16/12/2026. Mở [bảng hợp nhất](merged-review.csv) để theo dõi đủ 1.084 tên hoặc [danh sách 746 ứng viên](shortlist.csv) để thử liên kết. PRIOR là 538 tên giữ tạm từ vòng 3, CANDIDATE là 208 tên mới đề xuất. Tất cả còn chờ kiểm duyệt. Không cấp ID, thêm bí danh, kết luận pháp lý hay thay đổi seed.

## Cách kiểm tra

Codex đọc danh sách, gán nhóm theo từng tên và kiểm tra trực tiếp ngữ cảnh của các trường hợp khó. Script kiểm tra mọi cặp tên–dòng bằng NFC, bỏ ký hiệu chú thích số khi so khớp, ghép [1.256 dòng bằng chứng](sources.csv) của 546 tên với [bảng quyết định](decisions.csv) qua STT. Mã tệp, vị trí LF và đơn vị gần nhất theo [khảo sát nguồn](../../../docs/design/11-khao-sat-10-van-ban.md). Tra thêm phần dẫn khi cần. Đây là một vòng gán nhãn thiết kế, chưa đọc thủ công mọi lần xuất hiện hay đo độ chính xác trên mẫu độc lập.

| Nhóm | Số tên | Xử lý |
|---|---:|---|
| CANDIDATE | 208 | Có thể tra độc lập, đã đề xuất kiểu. |
| SPLIT | 228 | Giữ nguyên nguồn để tách danh sách, sự kiện, vai trò và điều kiện trước khi lập mục. |
| CONTEXT | 41 | Lưu trong ngữ cảnh quy định. |
| SCOPE | 32 | [Đối chiếu phạm vi](scope.csv) trước khi quyết định. |
| FRAGMENT | 29 | Trích lại vì mất thành phần. |
| VALUE | 8 | Đưa vào trường thời lượng, giữ điều kiện quy đổi. |

Trong 26 tên từng bị nghi nhiễu, STT 14 có định nghĩa ở nguồn nên được giữ tạm. 15 tên thuộc ngữ cảnh, 4 cần tách, 4 cần trích lại và 2 cần kiểm phạm vi. Không xóa nguồn.

## Liên kết thử

[55 cặp](pairs.csv) gồm 52 cặp gần chữ sẵn có và 3 đối chứng thêm tay là cảnh cáo và phạt cảnh cáo, tự thú và đầu thú, bảo lãnh và bảo lĩnh. Giữ riêng 47 cặp để tránh gộp nhầm, bỏ qua phép so nghĩa trên 3 cặp có mảnh câu, 5 cặp chờ đối chiếu. Không cặp nào được tự động gộp. Chưa chạy embedding. Cặp không được tìm thấy vẫn có thể đồng nghĩa.

Ưu tiên kiểm tra tên có nhiều nghĩa trước khi đưa 746 ứng viên vào từ điển. Xét quyền theo vai trò của cá nhân và tổ chức ở STT 165, 341. Không mặc định mọi vai tố tụng đều mang kiểu PERSON. Kiểm tra tiếp các cụm được trích trước từ là, ví dụ STT 343.

Chạy từ gốc dự án bằng `python3 experiments/exp02/adjudication/check.py` trên macOS có textutil. Nhãn gắn với STT của ba tệp vòng 3. Chương trình dừng nếu SHA-256 thay đổi để tránh gán nhầm. Không tự áp dụng nhãn này cho dữ liệu mới.
