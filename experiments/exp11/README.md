# exp11 · Kiểm tra ngoài mẫu của exp10

Ngày 17/12/2026. Mục tiêu là đo trên đơn vị mới sau khi khóa pipeline. Đây là phép thử nội bộ, người lập đáp án biết thiết kế exp10. Không có người chấm độc lập, các diễn giải pháp lý cần xác nhận.

## Phương pháp

1. frozen.json lưu SHA-256 mã exp10, danh sách vai trò, seed và dữ liệu trung gian exp09. Không sửa các tệp này. sample.json trích từ 10 DOCX qua textutil, chuẩn hóa NFC. Mỗi nguồn có mã tệp, mã đơn vị, dòng đầu và phần dẫn cha. Chỉ dùng dòng đầu, có thể mất nội dung tiếp diễn.
2. prepare.py chọn 5 đơn vị mỗi văn bản. Ưu tiên lần lượt định nghĩa, liệt kê, dẫn chiếu, quyền và nguyên tắc theo nhãn gợi ý, dự phòng bằng đơn vị khác nếu thiếu. Chọn theo độ dài, không lấy mẫu ngẫu nhiên. Loại mẫu exp10 và một số điều BLHS đã thử. Một số đoạn có thể từng xuất hiện trong khảo sát, seed hoặc ngữ cảnh cha. 14/16 nhãn xuất hiện, thiếu Phân loại và Phạm vi.
3. reference.py mã hóa thủ công 69 cạnh mục tiêu của 50 đơn vị. lock.json khóa mẫu và đáp án trước khi gọi API. Không thay đổi đáp án theo đầu ra. Các đích đến cấp điểm phải khớp đến cấp điểm. Dẫn chiếu đo địa chỉ, chưa kiểm tra phân giải văn bản đích. Mỗi cạnh được so theo mã nguồn, quan hệ, chủ thể và đối tượng, chuẩn hóa NFC và hoa thường. Không kiểm tra logic điều kiện, độ đúng kiểu concept hoặc toàn bộ nội dung điều luật.
4. Tất cả cạnh ngoài phiếu tính là FP theo chuẩn chấm nghiêm, kể cả cạnh có thể hữu ích. Vì đáp án chỉ tập trung vào quan hệ chính, precision là tỷ lệ đầu ra trùng phiếu. Cạnh thiếu tính là FN, kể cả khi model không trả được trường. Báo cáo dùng tổng TP, FP, FN toàn tập. Tỷ lệ ID trùng bằng số ID dư so với số cặp kiểu và tên chuẩn hóa chia tổng số ID registry. Phép đo này không phát hiện từ đồng nghĩa hoặc gộp sai nghĩa.
5. run.py chuyển thư mục dữ liệu sang exp11, dùng nguyên prompt, cách chia lô và cấu hình exp10. score.py chạy cùng bộ dựng hai lần, một lần không dùng trường mới, một lần dùng trường mới. Cả hai vẫn đọc dữ liệu exp09 theo code gốc. ID mẫu mới không khớp với khóa cũ nên bộ dựng hình phạt bị bỏ qua.

## Tái lập

Chạy python3 audit.py rồi python3 score.py từ thư mục exp11 để chấm ngoại tuyến. run.py chỉ cần khi thiếu phản hồi, sử dụng requests và API có phí. Không chạy lại khâu chọn mẫu hoặc tạo đáp án khi chấm.

## Kết quả

Pipeline nguyên khối dừng ở assert kiểm tra finish trong build.py của exp10. Không có điểm chạy nguyên khối. isolate.py tách lô lỗi trong thư mục tạm, không sửa exp10. Đáp án của 18 đơn vị bị cắt vẫn nằm trong mẫu số. Hai phản hồi văn xuôi đi theo nhánh invalid_json của exp10, code vẫn xử lý phần trích được. Chỉ dùng phản hồi đầu tiên. failed/1-0.json là lượt đầu của lô 1, raw/1.json là lần thử lại cũng bị cắt.

| Phương án | Khớp | Ngoài phiếu | Thiếu | Precision | Recall | F1 | Khớp trọn đơn vị |
|---|---:|---:|---:|---:|---:|---:|---:|
| Lượt đầu, cô lập lỗi | 22 | 18 | 47 | 55,0% | 31,9% | 40,4% | 11/50 |
| Code trên 50 đơn vị | 30 | 21 | 39 | 58,8% | 43,5% | 50,0% | 18/50 |
| Dùng code bù 18 đơn vị bị cắt | 32 | 23 | 37 | 58,2% | 46,4% | 51,6% | 18/50 |

Phương án bù lỗi là đối chiếu sau lượt đầu, không gọi thêm API. So với chỉ dùng code, có thêm hai cạnh khớp tại 8-4 và hai cạnh ngoài phiếu. Chưa đủ bằng chứng cho lợi ích ổn định của LLM. Không phát hiện ID dư theo kiểu và tên trong 39 ID của lượt đầu, 47 ID đối chứng hay 50 ID khi bù lỗi. Chưa đo gộp đồng nghĩa. 12 lượt gọi đầu báo 37.810 token, tổng cả lần gọi lại 44.138 theo total_tokens, bộ đếm cache riêng. Không suy ra chi phí tiền.

Các lỗi cần ưu tiên gồm mất cấp điểm ở 4-4, 6-2 và 6-4, coi phần dẫn dài là tên danh mục ở 5-1 và 5-4, nhầm thẩm quyền với quyền ở 6-4. Không có cạnh HAS_SANCTION trên 1-4 và 6-0. Không có cạnh HAS_OBLIGATION ở 10-0 và 10-4 ngay cả khi bù lỗi. Cần tách nhận diện chức năng khỏi các trường cố định của exp09 trước khi chạy diện rộng.

report.json lưu lượt đầu đã cô lập lỗi. control-report.json và fallback-report.json là hai phép đối chiếu. audit.json lưu trạng thái mỗi lô, excluded.json liệt kê các dòng không có đầu ra do lô bị cắt. graph.json chỉ là kết quả thử nghiệm, chưa nhập registry.
