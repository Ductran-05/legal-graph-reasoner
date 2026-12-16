# Thử trích xuất qua TrollLLM ngày 17/12/2026

Dùng phần dẫn 172.1, 174.1 và các điểm 172.2.a, 172.2.c, 174.2.c, 174.2.d trong exp05/graph.json. Cung cấp 29 ID và tên đã có. Chấm 12 cạnh thuộc 5 quan hệ theo nguồn, predicate và object. Mẫu dựng tay chưa được luật sư xác nhận. Chưa đo khả năng phát hiện concept mới.

| Model | Khớp sau bỏ Markdown | Sau chuẩn hóa | Token API báo | Giây |
|---|---:|---:|---:|---:|
| deepseek-v4-1-flash | 7/12 | 9/12 | 989 | 23,83 |
| gpt-6-luna | 10/12 | 12/12 | 1194 | 24,85 |

Cả hai trả 12 cạnh và dùng null thay false ở lower_closed khi thiếu cận dưới tại hai khoản 1. DeepSeek còn gán tmp/open thành HAS_METHOD và tmp/danger thành HAS_CHARACTERISTIC ở cả hai điểm. gpt-6-2-sol trả HTTP 429 hai lần, kể cả khi chạy riêng.

Chạy python3 score.py để chấm lại ngoại tuyến. python3 test_models.py dùng requests, gọi API có thể mất phí và ghi đè phản hồi thành công.
