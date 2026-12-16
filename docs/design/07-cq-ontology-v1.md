# Câu hỏi kiểm thử Ontology v1

Bản nháp ngày 2026-12-16. Chưa chốt mô hình. Mỗi CQ hỏi một điều có thể kiểm tra trên dữ liệu. Đáp án bên dưới là yêu cầu biểu diễn đề xuất, chưa phải kết quả chạy hay kết luận pháp lý.

## Mẫu thử

- M1 (tự dựng). X chứa (A, r, B) và (C, r, D). Y chứa (A, r, D) và (C, r, B). Hai nguồn dùng chung cả bốn concept.
- M2 (tự dựng). Trong cùng khoản Z, An mua sách của Bình giá 10 triệu rồi mua sách của Chi giá 20 triệu. Đơn vị tiền là đồng.
- [Q02](../../experiments/exp01/2-truy-van/phieu/Q02.json) và [Q03-A](../../experiments/exp01/2-truy-van/phieu/Q03-A.json), [Q03-B](../../experiments/exp01/2-truy-van/phieu/Q03-B.json) là phiếu thử nghiệm, không phải đáp án chuẩn. Dùng làm mẫu thiết kế, không dùng để báo cáo đánh giá độc lập.

## Câu hỏi và đáp án mong đợi

| Mã | Câu hỏi | Điều kiện đạt | Phần cần kiểm tra |
|---|---|---|---|
| CQ01 | M1 sau khi hợp nhất, X chứa cạnh nào? | Trả đúng hai cạnh của X, không thêm cạnh Y. Đổi sang Y cũng phải đúng. | Nguồn từng quan hệ ở lớp 2 |
| CQ02 | M1, từ cạnh (A, r, D) lần về đâu? | Chỉ Y. Từ Y phải mở được đơn vị nguồn tương ứng ở lớp 1. | Liên kết hai lớp |
| CQ03 | M2, An mua sách của Chi với giá nào? | 20 triệu. Không ghép Chi với 10 triệu dù cùng nguồn Z. | Phân biệt hai lần mua |
| CQ04 | M2, cùng một khái niệm mua được dùng mấy lần? | Một ID khái niệm, hai lần mua phân biệt được. | Định danh và phạm vi |
| CQ05 | Q02, biết chính xác giá trị tài sản không? | Chỉ biết dưới 1 triệu đồng. Không khẳng định giá trị bằng 999.999 đồng. | Phiếu sự kiện giữ toán tử, số và đơn vị |
| CQ06 | Q02, với phép thử giả định giá trị ≥ 800.000 đồng, trả gì? | Chưa rõ vì 700.000 và 900.000 đều phù hợp dữ kiện. | Lớp 3 đọc đúng khoảng từ phiếu |
| CQ07 | Q03, đâu là dữ kiện chung và đâu là nhận định riêng? | Cả hai phiếu có cùng hành vi. Hai cách giải thích nguyên nhân dừng phải mang nhãn giả thuyết A hoặc B. | Nguồn nhận định |
| CQ08 | Q03, khi đánh giá riêng A có dùng được nhận định chỉ có ở B không? | Không. Khi chưa chọn giả thuyết, giữ hai nhánh và nêu dữ kiện cần làm rõ. | Phạm vi gán biến của lớp 3 |

## Cách chạy thử bằng tay

1. Dựng M1 và M2 hai lần. B dùng concept chung và nguồn trên cạnh. D thêm node cho từng lần mua. Nếu B cần mã nhóm, ghi riêng kết quả B có mã nhóm.
2. Che mô tả mẫu, chỉ đọc đồ thị để trả lời CQ01–04. Ghi đáp án thực tế, cạnh thừa hoặc thiếu, số node, số cạnh và thông tin phụ cần thêm.
3. Dùng CQ05–08 kiểm tra dữ liệu trao đổi giữa các lớp. Nếu lỗi do phiếu hoặc bộ chạy, sửa đúng phần đó trước khi đề xuất thêm loại node.
4. Chỉ đưa một kiểu hoặc quan hệ vào bản nháp schema khi nêu được định nghĩa, ví dụ, phản ví dụ và CQ cần nó. Thử lại trên một khoản chưa dùng để thiết kế.

## Hai kiểm tra bằng tay

- M1 cho thấy lọc theo nguồn của node giữ cả bốn cạnh. Lọc theo nguồn của cạnh khôi phục đúng hai cạnh cho từng nguồn.
- M2 cho thấy nguồn Z không phân biệt được hai giá. Cả mã nhóm giao dịch và node lần mua đều có thể giữ đúng cặp người bán – giá. Mẫu này chưa đủ để chọn giữa hai cách.
