# Giao thức exp22 trước khi tính thứ hạng

Lấy các câu unused exp18 có dẫn chiếu BLHS matched giao 43 điều exp17. Bỏ thân câu dưới 3 từ và trùng Dice tập bộ ba từ ≥0,55 với câu cũ hoặc câu trước. Không loại theo điểm tìm kiếm. Rà Codex và DeepSeek tách biệt, không dùng dự đoán. Đích chính là giao các số điều hai bên chọn, loại câu có giao rỗng. Báo thêm từng nguồn, các câu cùng bộ nhãn và tất cả dẫn chiếu matched BLHS.

Chỉ chấm BLHS. Chỉ số chính là Recall@5 trung bình theo câu. Phụ gồm Recall@3/10, MRR@10 và độ phủ trước xếp. So B10, B cùng kích thước union, union trực tiếp exp20. Xếp toàn điều và khoản như exp21A. Thử một lượt exp21B trên union, dùng thứ hạng khoản dự phòng nếu cấu trúc sai. Không thay trọng số hay chọn lại câu theo kết quả. Bootstrap ghép cặp 10000 lần, seed 22. Mẫu mới theo mã câu, không coi là kiểm chứng chuyên gia.
