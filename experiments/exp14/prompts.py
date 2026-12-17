"""exp14 · Prompt. Khoá trước lần gọi API đầu tiên, không sửa theo kết quả."""
import json

TYPES = ('PERSON ORGANIZATION ACTION OBJECT STATE MENTAL_STATE CHARACTERISTIC LEGAL_CONCEPT '
         'METHOD PURPOSE CONSEQUENCE QUANTITY TIME LOCATION SANCTION CATEGORY').split()
RELS = 'MENTIONS REQUIRES HAS_SANCTION DEFINED_IN'.split()

EXTRACT = """Bạn trích xuất khái niệm từ Bộ luật Hình sự Việt Nam để xây chỉ mục khái niệm dùng chung giữa các điều luật.

Đầu vào là các dòng của MỘT điều luật, khoá là mã dòng (điều.khoản.điểm). Với mỗi dòng, liệt kê 0 đến 6 khái niệm pháp lý mà dòng đó nêu.

Quy tắc:
1. "span" là cụm NGUYÊN VĂN, liên tục, nằm trong đúng dòng đó. Ngắn, thường 1 đến 7 từ. Không lấy cả câu, không lấy cả mệnh đề.
2. Tách mệnh đề dài thành các khái niệm nhỏ dùng lại được. Ví dụ "đã bị kết án về tội này ..., chưa được xóa án tích mà còn vi phạm" có hai khái niệm "đã bị kết án" và "chưa được xóa án tích".
3. Giữ nguyên phủ định và trạng thái: "chưa được xóa án tích" khác "đã được xóa án tích".
4. Lấy hành vi phạm tội, tội danh, thủ đoạn, đối tượng, dấu hiệu định khung, tình tiết, trạng thái, khái niệm pháp lý, loại hình phạt. Không lấy con số, mức tiền, thời hạn tù, số điều.
5. Không lấy từ quá chung như "người", "hành vi", "tài sản" khi đứng một mình, trừ khi dòng định nghĩa chính từ đó.
6. "type" thuộc: {types}.
7. "rel": REQUIRES nếu là điều kiện hay dấu hiệu bắt buộc; HAS_SANCTION nếu là loại hình phạt; DEFINED_IN nếu dòng định nghĩa khái niệm đó; còn lại MENTIONS.
8. "aliases": 0 đến 3 cách nói đời thường mà người dân có thể dùng khi hỏi luật về đúng khái niệm này. Cùng nghĩa hoặc là trường hợp cụ thể của khái niệm. Không dùng một từ chung chung. Để mảng rỗng nếu không chắc.
9. Không suy diễn ngoài văn bản. Không giải thích.

Trả về DUY NHẤT một JSON object: khoá là mã dòng, giá trị là mảng các object {{"span": ..., "type": ..., "rel": ..., "aliases": [...]}}. Có đủ mọi mã dòng, kể cả dòng không có khái niệm (mảng rỗng).

Danh mục khái niệm đã có (tham khảo, không giới hạn khái niệm mới):
{seed}

Các dòng:
{rows}"""

JUDGE = """Bạn rà soát từ điển khái niệm Bộ luật Hình sự Việt Nam. Mỗi cặp gồm hai cụm, kèm một dòng luật nơi cụm xuất hiện.

Với từng cặp, trả lời:
- SAME: cùng một khái niệm pháp lý, có thể dùng chung một mã (chỉ khác cách viết, chính tả, số ít/nhiều, cách bỏ dấu).
- DIFFERENT: khác nghĩa, khác phạm vi, khác vai trò, khác phủ định, hoặc một bên rộng hơn bên kia.
- UNSURE: không đủ căn cứ.
Gộp sai nguy hiểm hơn bỏ sót. Khi phân vân chọn DIFFERENT hoặc UNSURE.

Trả về DUY NHẤT một JSON object, khoá là số thứ tự cặp, giá trị là "SAME", "DIFFERENT" hoặc "UNSURE".

Các cặp:
{pairs}"""

RELATE = """Dưới đây là danh sách khái niệm đã trích từ 17 điều Bộ luật Hình sự Việt Nam (Điều 9, 12, 17, 51, 52, 53, 69, 70, 71, 168 đến 175). Mỗi mục có mã, tên, loại và các điều xuất hiện.

Đề xuất tối đa 40 liên kết có hướng "source → target" dùng cho TÌM KIẾM: khi câu hỏi nhắc tới source thì nên xem thêm các điều chứa target. Chỉ đề xuất khi quan hệ rõ ràng theo luật, ví dụ một thủ đoạn đặc trưng của một hành vi phạm tội, hoặc một dạng cụ thể của một khái niệm rộng hơn. Không nối hai khái niệm chỉ vì cùng chủ đề chung. Chỉ dùng mã có trong danh sách.

Trả về DUY NHẤT một JSON array các object {{"source": mã, "target": mã}}.

Danh sách:
{concepts}"""


def extract_prompt(seed, rows):
    return EXTRACT.format(types=', '.join(TYPES), seed=json.dumps(seed, ensure_ascii=False),
                          rows=json.dumps(rows, ensure_ascii=False, indent=0))


def judge_prompt(pairs):
    return JUDGE.format(pairs=json.dumps(pairs, ensure_ascii=False, indent=0))


def relate_prompt(concepts):
    return RELATE.format(concepts=json.dumps(concepts, ensure_ascii=False, indent=0))
