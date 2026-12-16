# Kiểm tra 1.084 tên ứng viên · 16/12/2026

Dùng [final.csv](final.csv) để lọc theo tên, kiểu và nguồn. Ba phần gồm [538 giữ tạm](keep.csv), [520 cần xem lại](review.csv), [26 nghi nhiễu](noise.csv). Không duyệt tự động hoặc xóa tên. 704 tên có kiểu dự kiến, 380 mang UNRESOLVED, một trạng thái chờ phân loại ngoài ontology. Code ưu tiên tên seed, nhãn mẫu cũ, tiêu đề tội danh rồi đến mẫu từ vựng. Cờ gần chữ chỉ là tín hiệu, chưa xác nhận trùng nghĩa. Tra các nguồn còn lại ở [mentions.csv](../refined/mentions.csv).

## Kiểm tra trước hậu kiểm

[all.csv](all.csv) giữ dự đoán ban đầu. Từ thứ tự refined/candidates.csv, bỏ tên seed và mẫu cũ, loại tiếp 50 tên đã xem sơ bộ bằng Random(20261216), lấy 40 tên bằng Random(20261217). Codex đối chiếu một ngữ cảnh nguồn mỗi tên, ghi [nhãn](labels.csv) trước khi so với kết quả từng dòng. Không có người đánh giá độc lập. Phép đo chỉ xét khả năng giữ tên, chưa chấm chính xác kiểu hay ID. Xem [đối chiếu](check.csv).

| Code | Đọc nguồn giữ | Cần xem | Nhiễu |
|---|---:|---:|---:|
| Giữ | 15 | 1 | 1 |
| Xem lại | 10 | 13 | 0 |
| Nghi nhiễu | 0 | 0 | 0 |

15/17 tên được giữ phù hợp trong mẫu. 10/25 tên có thể giữ vẫn bị chuyển sang xem lại. Không có mẫu thuộc hàng nghi nhiễu nên chưa kiểm định được bộ lọc này. Hai lỗi liên quan phần sau chữ là đã được chuyển sang xem lại ở final.csv. Cần mẫu mới để đo hiệu quả sau sửa.

Chạy lại bằng python3 experiments/exp02/validation/classify.py trên macOS với textutil. Không gọi API và không cập nhật ID. Ưu tiên đọc nhóm nghi nhiễu và các tên chưa xác định kiểu theo nguồn. Tránh gộp hai vai hoặc hai tên gần chữ khi chưa kiểm tra đủ nghĩa.
