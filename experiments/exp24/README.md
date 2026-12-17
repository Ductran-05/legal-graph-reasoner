# Exp24 · LLM lập phiếu sự kiện, bộ máy exp23 suy luận

Ngày 17–18/12/2026, Claude Code. Câu hỏi nghiên cứu: LLM có đọc câu hỏi và lập phiếu sự kiện đủ đúng để bộ máy suy luận exp23C dùng được không? Chỉ xét hai nhánh khoản 1 Điều 173 và 174 (exp23B). Mọi kết luận pháp lý cần xác nhận.

## Thiết kế

- **Hai tập.** 20 câu tổng hợp do Claude Code viết, mỗi câu cài một bẫy: phủ định, số gần đúng, đúng cận, tài sản của chính mình, hai lần xảy ra, lời văn luật trong câu hỏi, tên tội trong phần hỏi, không có sự việc. 15 câu thật: mọi câu có đáp án dẫn Điều 173 hoặc 174 theo nhãn exp18 (14 core, 1 unused). Câu thật chưa từng dùng để chỉnh prompt lập phiếu.
- **Nhãn** ([gold.json](gold.json)) do Claude Code gán từ lời câu hỏi, không xem đáp án luật sư, khoá trước khi gọi API. Đây là nhãn AI, cần xác nhận. Ô mơ hồ ghi `?` và không chấm. Nhãn nhánh là kết quả mong đợi khi phiếu đúng.
- **Model.** deepseek-v4-1-flash (chính, khai báo trước) và gpt-6-luna, qua proxy TrollLLM. Tối đa 3 lượt mỗi câu. Lượt sau nhận thông báo lỗi và yêu cầu sửa.
- **Chuỗi xử lý.** LLM trả JSON có `quote` → mã tính `start/end` từ quote (quote phải là đoạn nguyên văn) → validate.py exp23 → các lớp chặn tất định → sinh phép gán biến cho từng lần xảy ra → bộ máy exp23C → gộp: TRUE nếu có phép gán TRUE, rồi UNKNOWN, rồi FALSE. Không có sự việc thì UNKNOWN.
- **Quy tắc từ vựng.** Concept chỉ được khẳng định khi trích đoạn chứa thuật ngữ hoặc gợi ý của concept trong lớp 2 (exp12/layer2.json). Ví dụ theft: "trộm cắp", "lấy trộm", "ăn trộm", "ăn cắp", "lén lấy", "đánh cắp". Từ khác như "lấy", "lừa", "trộm" thì ghi UNKNOWN dạng assessment. Chế độ `strict` (chỉ thuật ngữ chính) được tính lại hậu kiểm để đo vai trò của từ gợi ý lớp 2.
- **Lớp chặn tất định** thêm ở exp24, trước khi gọi API:
  - concept khẳng định không được lấy từ vế câu kết thúc bằng "?", hay vế có "Điều N" hoặc chữ "tội" đứng trước trích đoạn;
  - có "khoảng", "hơn", "gần"... ngay trước số tiền thì approximate phải là true.
- **Thay đổi exp23 cho exp24:**
  - bộ máy coi biến chưa gán (không rõ chủ, không rõ vật) là UNKNOWN;
  - validate.py đọc được "13 triệu đồng", "1,3 triệu", "1 tỷ VNĐ".
  - Kiểm thử exp23 sau thay đổi: 148/148, 5/5, 50/50.

## Hai phiên bản

- **v1 (khoá trước, kết quả chính).** [v1/](v1/) giữ lock, mã, phiếu và báo cáo. Chỉ chạy deepseek.
- **v2 (hậu kiểm, sửa sau khi xem lỗi v1).** Ba thay đổi, prompt không đổi:
  1. Chỉ xét lần xảy ra có ghi nhận hành vi (HAS_ACTION/HAS_METHOD). Ở v1, các sự kiện nền như "bị công an bắt", "cứu 5 đứa trẻ" làm nhánh thành UNKNOWN theo nguyên tắc thế giới mở.
  2. Cho phép trích kèm "khoảng/hơn" trước số tiền. Span cắt bỏ từ đó và vẫn là đoạn nguyên văn.
  3. Thông báo lỗi nêu fact sai và cách sửa. Ở v1 thông báo quá cụt, 3 lượt sửa không có tác dụng.

  Vì v2 được chỉnh sau khi thấy lỗi trên chính các câu này, số liệu v2 lạc quan.

## Kết quả

Nhánh: 2 nhánh mỗi câu, bỏ ô `?`. Câu hỏng tính là U. "Khẳng định quá" là máy cho T khi nhãn không phải T, hoặc F khi nhãn là U. "Bỏ ngỏ" là máy cho U khi nhãn là T hoặc F.

| Bản | Model | Tập | Phiếu hợp lệ | Lượt đầu | Nhánh đúng | Khẳng định quá | Bỏ ngỏ | Đảo T/F |
|---|---|---|---|---|---|---|---|---|
| v1 | deepseek | tổng hợp | 18/20 | 18/20 | 40/40 | 0 | 0 | 0 |
| v1 | deepseek | thật | 10/15 | 10/15 | 20/28 | 0 | 8 | 0 |
| v2 | deepseek | tổng hợp | 20/20 | 20/20 | 40/40 | 0 | 0 | 0 |
| v2 | deepseek | thật | 12/15 | 11/15 | 26/28 | 0 | 2 | 0 |
| v2 | luna | tổng hợp | 20/20 | 17/20 | 40/40 | 0 | 0 | 0 |
| v2 | luna | thật | 13/15 | 9/15 | 22/28 | 0 | 6 | 0 |

- **Tập tổng hợp:**
  - Ở v2, cả hai model đúng mọi ô (18/18 câu một sự việc cho theft, take, deceit, value, approx, owner) và mọi nhánh.
  - Mọi bẫy đều qua: phủ định, số gần đúng, cận 2.000.000 và 50.000.000, tài sản của chính mình, hai lần xảy ra, lời văn luật trong câu hỏi, tên tội trong phần hỏi, không có sự việc.
  - Ở v1, hai câu hỏng (s07, s20) vì model trích "khoảng 3 triệu đồng" trong khi hợp đồng chỉ nhận con số.
- **Tập thật:**
  - **Không có lần nào khẳng định quá hay đảo T/F, ở cả hai bản và cả hai model.** Mọi sai lệch đều theo hướng bỏ ngỏ (U).
  - Câu 138 ("trộm cắp số tiền 13 triệu đồng của cô giáo") cho nhánh 173 TRUE ở cả hai model, kèm truy vết.
- **Vai trò từ gợi ý lớp 2:** khi bỏ từ gợi ý (chế độ strict), 3 kết quả nhánh trên tập tổng hợp đổi từ khẳng định sang bỏ ngỏ, giống nhau ở cả hai model: s13 "ăn cắp", s14 "giả mạo", s16 "đánh cắp". Tập thật không đổi.
- **Chi phí:** deepseek khoảng 41 nghìn token tổng, luna khoảng 135 nghìn token. Luna cần nhiều lượt sửa hơn.

Bảng từng câu ở [report.md](report.md), số liệu đầy đủ ở report.json.

## Phân tích lỗi trên câu thật

| Loại | Câu | Mô tả |
|---|---|---|
| Hợp đồng dữ liệu quá hẹp | 6503, 6703 | Sở hữu doanh nghiệp (công ty là PERSON nên không làm OBJECT được). Vay thế chấp sổ đỏ, giả chữ ký, nhiều người cùng sở hữu. 6 loại mệnh đề không diễn đạt được. |
| Model không theo quy tắc từ vựng | 12167 (deepseek) | Coi "trộm dồ" là trộm cắp. Khi sửa, model lấy "trộm cắp" từ câu hỏi pháp lý, và lớp chặn bắt được. |
| Tách sự việc mơ hồ | 12861, 6390 (luna), 6396 (luna) | Sự việc phụ (làm giả căn cước) được ghi nhận gian dối nhưng không có giá trị. Hoặc giá trị ghi ở sự việc khác với vật. Máy cho U thay vì F. Không nguy hiểm nhưng làm mất kết luận. |
| Không có sự việc | 11950, 11902, 11896 | Câu hỏi chung về pháp luật. Cả hai model trả no_event hoặc phiếu không đủ, và máy cho U như mong đợi. Cho thấy suy luận ký hiệu chỉ phục vụ được phần câu hỏi có kể sự việc. |
| Đếm lần xảy ra | 9 câu có nhãn | deepseek 2/9, luna 5/9. Model tách thêm sự kiện nền (bị bắt, hoàn trả, mua hàng). Không ảnh hưởng nhánh sau sửa đổi v2. |

## Kết luận

1. Với câu kể sự việc rõ, chuỗi "LLM lập phiếu → kiểm tra tất định → bộ máy logic" cho kết quả nhánh đúng và kiểm chứng được. Kết quả không phụ thuộc model: deepseek và luna cho cùng kết quả trên tập tổng hợp.
2. Thiết kế an toàn hoạt động như ý định: không có kết luận sai, chỉ có bỏ ngỏ. Các lớp chặn tất định (trích đoạn nguyên văn, từ vựng, câu hỏi pháp lý, số gần đúng) bắt được lỗi mà LLM mắc.
3. Giới hạn chính nằm ở hợp đồng dữ liệu, chưa phải ở LLM. Câu thật cần nhiều loại tình tiết hơn: tổ chức, nhiều lần, thế chấp, đồng sở hữu, và cần quy ước tách sự việc rõ ràng.
4. Câu tổng hợp do chính người làm thực nghiệm viết nên dễ hơn câu thật. Tập thật chỉ có 15 câu, nhãn AI. Cần người có chuyên môn luật xác nhận trước khi dùng số liệu.

## Tái lập

Dùng môi trường Python của exp23 (cần thêm requests, xem requirements.txt). Từ thư mục này:

    ../exp23/.venv/bin/python run.py lock
    ../exp23/.venv/bin/python run.py extract deepseek-v4-1-flash
    ../exp23/.venv/bin/python run.py extract gpt-6-luna
    ../exp23/.venv/bin/python run.py score

raw/ (cache phản hồi API) và sheets-*.json chứa nguyên văn câu hỏi thật nên chỉ lưu cục bộ (.gitignore). Có cache thì chấm lại không gọi API. Cache kiểm theo SHA-256 của yêu cầu. Câu hỏi thật lấy từ exp18/questions.json (cục bộ).
