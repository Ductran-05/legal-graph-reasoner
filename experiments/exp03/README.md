# exp03 · So khớp tên bằng embedding tiếng Việt

Ngày 16/12/2026. Kết quả chính nằm ở [42 cặp đã rà](review42.csv) và [84 vị trí nguồn](evidence.csv). Mã tệp và dòng LF theo [khảo sát 11](../../docs/design/11-khao-sat-10-van-ban.md). Đánh giá là đề xuất kỹ thuật của Codex, cần xác nhận nếu dùng để suy luận pháp lý.

## Từ 746 tên tới 42 cặp

Dùng [shortlist](../exp02/adjudication/shortlist.csv) và model AITeamVN/Vietnamese_Embedding_v2 đã lưu trên máy. Mỗi tên có một vector CLS 1.024 chiều chuẩn hóa L2. Không thêm loại, nguồn hay định nghĩa vào đầu vào. Tích vô hướng cho cosine. [vectors.npz](vectors.npz) lưu names, vectors và cosine theo cùng thứ tự. [metadata.json](metadata.json) ghi phiên bản thư viện, revision và SHA-256 dữ liệu.

| Lọc cặp không thứ tự | Còn lại |
|---|---:|
| Mọi cặp khác tên | 277.885 |
| [Ít nhất một chiều trong top 5](top5.csv) | 2.758 |
| Hai chiều trong top 5 | 972 |
| [Loại cặp đã xét ở vòng 4](new.csv) | 931 |
| Trong nhóm mới, cosine ≥ 0,85 | 161 |
| Trong nhóm mới, cosine ≥ 0,90 | 42 |

Có 44/55 cặp cũ còn đủ hai tên trong shortlist, gồm 42 cặp gần chữ và 2 đối chứng. 39/42 cặp gần chữ lọt vào top 5 hai chiều. Đây là độ giao giữa hai cách tìm ứng viên, chưa đo recall đồng nghĩa. Xem [đối chiếu cũ](previous.csv).

## Cách đọc

Ngưỡng 0,90 giới hạn khối lượng đọc. 35 cặp đề xuất giữ riêng và 7 cặp cần rà phạm vi (STT 5, 12, 13, 17, 22, 30, 42). Chưa gộp ID. Mỗi vế có một dòng đại diện kiểm tra bằng mã trên bản DOCX chuẩn hóa NFC. Đoạn nguồn không bao quát mọi cách dùng. Ví dụ cặp 13 có thể cùng nghĩa trong một phạm vi nhưng vẫn cần kiểm tra các lần xuất hiện trước khi thêm alias. Với cặp 30, bảo toàn mốc thời gian kể cả khi tái sử dụng cùng concept.

Ưu tiên kiểm các dòng còn lại của 7 cặp qua [mentions](../exp02/refined/mentions.csv). Chọn thêm mẫu dưới ngưỡng và đối chứng đồng nghĩa đã duyệt để đo bỏ sót. Không tự gộp theo cosine. Chưa hiệu chỉnh ngưỡng, chưa phân tích sâu 889 cặp mới còn lại.

## Chạy lại

Dùng Python với thư viện theo metadata.json. Chạy trong thư mục này. Bước đầu cần model đúng revision trong cache Hugging Face. Hai bước sau dùng dữ liệu đã lưu, bước cuối cần textutil và assets. Đổi đầu vào hoặc tập cặp được chọn phải rà lại labels.csv.

```sh
python3 embed.py
python3 rank.py
python3 evidence.py
```
