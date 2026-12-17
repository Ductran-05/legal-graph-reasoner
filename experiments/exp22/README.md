# Exp22 · Kiểm tra khả năng tổng quát hóa trên câu chưa dùng

17/12/2026. [Giao thức](protocol.md) và [mã băm](lock.json) được lưu sau khi rà nhãn, viết lại truy vấn và trước khi tính thứ hạng. [Bảng rà cục bộ](index.html) và [đối chiếu từng mục tiêu](audit.csv).

## Mẫu và nhãn

Từ 154 mã unused của exp18, loại 11903 thiếu nội dung và 2 bản trùng (12089 trùng 12090, 6489 trùng 6490). So với 77 câu thực cũ và các câu trước, dùng Dice trên tập bộ ba từ với ngưỡng 0,55. Không bảo đảm loại hết câu diễn đạt khác cùng tình huống. Sau đó 46 câu không có địa chỉ BLHS khớp và 70 câu không giao với 43 điều đã có lớp 2. Còn 35 câu. Tiêu chí chọn dựa vào dẫn chiếu trong đáp án nên có thiên lệch về phạm vi đồ thị.

Codex rà theo câu hỏi, danh sách dẫn chiếu và kiểm tra trích đoạn ở các ca cần làm rõ. DeepSeek xem câu hỏi và trích đoạn đầu tiên quanh mỗi số điều khớp, không nhận nhãn Codex. Hai lượt đều trước khi xếp hạng và cùng phụ thuộc bộ tách exp18A. Có 21 câu trùng hoàn toàn bộ nhãn, 14 bất đồng. Giao rỗng ở 13105, 12108 và 9663, loại ba câu này khỏi điểm chính. Còn 32 câu, 51 cặp câu–điều. 23 câu có ít nhất một mục tiêu trong 43 điều, 9 câu chỉ có mục tiêu ngoài phạm vi này. Chưa có chuyên gia xác nhận. Phép lấy giao có thể bỏ sót căn cứ cần thiết.

Chỉ chấm BLHS, mỗi câu trọng số bằng nhau. Không so trực tiếp với điểm all của exp21 vì mẫu và cách gán nhãn khác nhau. Tập mới theo mã câu đối với exp12–21, không phải kiểm thử mù hoàn toàn vì exp18A đã quét cả 231 đáp án.

## Thực hiện

- B dùng cụm viết lại theo exp16 với gpt-6-luna, BM25, cấu trúc và dẫn chiếu lớp 1. Có chuẩn hóa dấu theo hàm norm exp16 và thay hai địa danh trong câu hỏi. C cộng điểm concept trực tiếp. B10 lấy 10 điều đầu. Union hợp B10 và các điều có concept khớp trực tiếp. Equal lấy từ B đúng số ứng viên của union từng câu (trung bình 14,03 ở mẫu chính).
- Xếp toàn điều hoặc theo khoản có cosine lớn nhất dùng Vietnamese_Embedding_v2 theo exp21A. LLM dùng deepseek-v4-1-flash theo exp21B, một lượt trên union, sai cấu trúc dùng top 10 theo khoản. Chỉ đánh giá xếp hạng. Không tự động đưa dự đoán vào lớp 3.
- API viết lại và xếp hạng nhận thân câu hỏi, API rà nhãn nhận thêm trích đoạn đáp án. Dữ liệu nguồn có thể chứa tình tiết nhạy cảm. Cache raw, vector và HTML chỉ lưu cục bộ.

## Tái lập

Chạy từ thư mục này với dữ liệu exp18, exp17 và môi trường Python exp21A. Có vectors.npz và raw thì chạy python3 score.py, python3 check.py, python3 view.py. Khi thiếu vector, chạy python3 build.py để tái tạo từ mô hình đã cache. Không chạy lại bước lock. Chỉ khi muốn gọi API có phí cho phản hồi còn thiếu mới dùng python3 score.py call. judge.py và rewrite.py là bước chuẩn bị trước khóa. Gọi lại có thể thay đổi đầu vào và bị kiểm tra hash chặn.

cohort.json lưu lý do chọn, labels.json lưu bất đồng, pools.json lưu tập ứng viên, ranks.json lưu thứ hạng, report.json có chỉ số và các cặp đối chứng. Các cột hạng rỗng trong audit.csv biểu thị điều vắng khỏi danh sách tương ứng. B, C và LLM lưu tối đa 10 vị trí.

## Kết quả chính trên 32 câu

| Phương án | R@3 | R@5 | R@10 | MRR@10 |
|---|---:|---:|---:|---:|
| B |41,67%|44,79%|55,21%|47,01%|
| C |48,70%|50,52%|60,94%|53,69%|
| B10 + khoản |51,82%|53,65%|55,21%|51,82%|
| Equal + khoản |51,82%|55,47%|56,25%|49,74%|
| Union + toàn điều |45,57%|58,59%|60,16%|51,67%|
| Union + khoản |54,95%|58,59%|59,38%|54,69%|
| Union + LLM có dự phòng |59,90%|61,72%|61,72%|71,88%|

B10 có 26/51 cặp, Equal 28/51 và Union 30/51. Độ phủ tính trung bình theo câu lần lượt 55,21%, 57,81%, 61,72%. Khi giữ cùng kích thước, Union thêm ở 12454, 8080, 1118 và mất ở 6397. Sau khi xếp bằng khoản, chỉ 8080 và 1118 còn tăng (cùng BLHS:155), 6397 giảm. Chênh R@5 +3,125 điểm phần trăm, khoảng bootstrap 95% từ −3,125 đến +10,94. Với 21 câu mà hai lượt rà chọn giống hệt, R@5 tăng từ 58,3% lên 63,1%. Trên 23 câu có ít nhất một mục tiêu trong đồ thị, tăng từ 62,7% lên 67,0%. Trên 9 câu còn lại cả hai đạt 37,0%.

LLM có dự phòng đưa thêm mục tiêu ở 12454 và 5496, tăng 3,125 điểm so với Union + khoản (khoảng 95% từ 0 đến 7,81). Trong 35 câu có 8 phản hồi không đạt cấu trúc, gồm 7/32 câu chấm chính dùng dự phòng. 30 mục tiêu có trong Union đều vào top 5. Còn 21/51 vắng khỏi tập ứng viên. Nên ưu tiên phân tích các ca bỏ sót trước khi tinh chỉnh xếp hạng. Các khoảng ước lượng rộng, chưa thể kết luận riêng phần đóng góp của đồ thị hay LLM ổn định.

Tổng 47 phản hồi đã lưu gồm 7 lượt rà nhãn, 5 lượt viết lại và 35 lượt xếp hạng. API báo 73.920 total_tokens và 154.012 cache_creation_input_tokens riêng. Có lỗi HTTP 502, chỉ chạy tiếp các yêu cầu thiếu phản hồi. Không suy ra chi phí tiền từ các trường này.
