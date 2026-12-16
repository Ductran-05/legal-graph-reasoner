"""Dựng đồ thị nhỏ phủ đủ thiết kế hiện tại (docs/design 02, 03, 04) và ghi ra HTML.

Mục đích: một đồ thị đủ nhỏ để đọc hết, nhưng có MỌI loại node, cạnh, cờ của thiết kế,
cộng luồng truy vấn B1–B6 của 03 và danh sách chỗ thiết kế còn hở lộ ra khi dựng.

Chạy: python3 -I vi-du-thiet-ke-build.py <thư mục chứa blhs.txt, nq.txt> <template.html> <out.html>
Nguyên văn điều luật lấy thẳng từ file nguồn (NFC). Nhãn, vai trò, biểu thức, cách gọi khác là NHÁP.
"""
import json
import re
import sys
import unicodedata

SRC, TPL, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
FOOTNOTE = re.compile(r"\[\d+\]")


def load(name):
    t = open(f"{SRC}/{name}", encoding="utf-8").read()
    t = unicodedata.normalize("NFC", t)
    return t.replace("\xa0", " ").replace(" ", "\n")


BL, NQ = load("blhs.txt"), load("nq.txt")


def article(text, n):
    m = re.search(r"\nĐiều %d\." % n, text)
    s = m.start() + 1
    e = re.search(r"\n(Điều \d+\.|Mục \d|Chương [IVXLC]+\b)", text[s + 5:])
    return text[s: s + 5 + e.start()] if e else text[s: s + 4000]


def parse(art):
    lines = [FOOTNOTE.sub("", l).strip() for l in art.split("\n") if l.strip()]
    title, clauses = lines[0], {}
    cur = None
    for l in lines[1:]:
        m = re.match(r"^(\d+)\.\s*(.*)", l)
        p = re.match(r"^([a-zđ])\)\s*(.*)", l)
        if m:
            cur = {"n": m.group(1), "text": m.group(2), "pts": {}, "tail": ""}
            clauses[cur["n"]] = cur
        elif p and cur:
            cur["pts"][p.group(1)] = p.group(2)
        elif cur:
            if cur["pts"]:
                cur["tail"] += ("\n" if cur["tail"] else "") + l
            else:
                cur["text"] += "\n" + l
    return FOOTNOTE.sub("", title), clauses


def full(c):
    out = c["text"] + "".join(f"\n{k}) {v}" for k, v in c["pts"].items())
    return out + ("\n" + c["tail"] if c["tail"] else "")


A = {n: parse(article(BL, n)) for n in (9, 52, 53, 70, 173, 175)}
NQ4 = parse(article(NQ, 4))


def khoan(d, k, intro_only=False):
    c = A[d][1][k]
    return f"{k}. " + (c["text"] if intro_only else full(c))


def diem(d, k, p):
    return f"{p}) " + A[d][1][k]["pts"][p]


NODES, EDGES = [], []


def N(nid, t, x, y, w, label, **kw):
    NODES.append({"id": nid, "t": t, "x": x, "y": y, "w": w, "label": label, **kw})


def E(s, rel, o, kind, note=""):
    EDGES.append([s, rel, o, kind, note])


# ================================================================ LỚP 1 · cấu trúc
N("VB:BLHS", "VB", 640, 40, 200, "BLHS 2015 (VanBan)", src="Bộ luật hình sự 100/2015/QH13, sửa 2017, 2024, 2025",
  attrs={"loại": "Bộ luật", "hiệu lực": "chưa mô hình hoá (N8)"})
N("VB:NQ04", "VB", 315, 40, 150, "NQ 04/2025 (VanBan)", src="Số: 04/2025/NQ-HĐTP",
  attrs={"loại": "Nghị quyết HĐTP", "ban hành": "30/9/2025", "hiệu lực": "15/11/2025 (ghi trong Điều 6 của NQ)"})
N("TOI:173", "TOI", 1060, 40, 190, "Tội trộm cắp tài sản", aliases=["trộm", "ăn trộm", "ăn cắp"])
N("TOI:175", "TOI", 1290, 40, 290, "Tội lạm dụng tín nhiệm chiếm đoạt tài sản", aliases=["lạm dụng tín nhiệm", "quỵt", "mượn rồi không trả"])

for n, x, w in [(9, 30, 100), (52, 190, 100), (53, 480, 100), (70, 640, 100), (173, 900, 110), (175, 1290, 110)]:
    flags = ["ap_dung_chung"] if n in (9, 52, 53) else []
    N(f"D{n}", "DIEU", x, 105, w, f"Điều {n}", text=A[n][0], src=f"BLHS, Điều {n}", flags=flags)
    E(f"D{n}", "THUOC", "VB:BLHS", "cau_truc")

nq_k8 = NQ4[1]["8"]
N("HD:NQ04.4.8", "HD", 315, 105, 150, "NQ04 Đ4 k8 (HuongDan)", text="8. " + full(nq_k8),
  src="NQ 04/2025/NQ-HĐTP, Điều 4, khoản 8")
E("HD:NQ04.4.8", "THUOC", "VB:NQ04", "cau_truc")

R = "y"  # hàng khoản/điểm
KY = 185
N("9.k1.a", "K", 30, KY, 115, "9 k1 a", text=diem(9, "1", "a"), src="BLHS, Điều 9, khoản 1, điểm a",
  role=["DINH_NGHIA"],
  cond="max_khung ≤ 3 năm tù | phạt tiền | CTKGG\n  → KN:tội ít nghiêm trọng")
N("52.k1.h", "K", 165, KY, 115, "52 k1 h", text=diem(52, "1", "h"), src="BLHS, Điều 52, khoản 1, điểm h",
  role=["TINH_TIET"],
  cond="HOAC: [KN:tái phạm, KN:tái phạm nguy hiểm]\nhe_qua: tình tiết tăng nặng\n# bị 52.k2 chặn nếu đã là dấu hiệu định tội")
N("52.k2", "K", 300, KY, 95, "52 k2", text=khoan(52, "2"), src="BLHS, Điều 52, khoản 2",
  role=["LOAI_TRU"],
  cond="LOAI_TRU → 52.k1.*\nKHI tinh_tiet ∈ da_dung_lam_dau_hieu\n        (định tội | định khung)\n# sổ \"đã dùng\" ghi lúc chạy,\n# không phải cạnh tĩnh", box=[720, 270])
N("53.k1", "K", 480, KY, 110, "53 k1", text=khoan(53, "1"), src="BLHS, Điều 53, khoản 1",
  role=["DINH_NGHIA"],
  cond="VA:\n  - SK:đã bị kết án\n  - TT:chưa xoá án tích   # goi 70.k2\n  - HOAC:\n    - toi_moi.loi = TC:lỗi cố ý\n    - VA: [toi_moi.loi = vô ý,\n           toi_moi.loai ∈ {RNT, ĐBNT}]\nhe_qua: KN:tái phạm = đúng", box=[405, 305])
N("70.k2", "K", 640, KY, 100, "70 k2", text=khoan(70, "2"), src="BLHS, Điều 70, khoản 2 (điểm a–d)",
  role=["DIEU_KIEN_AP_DUNG"],
  cond="# hàm chua_xoa_an_tich(SK:đã bị kết án)\nthoi_han = THEO hinh_phat:\n  a: cảnh cáo|tiền|CTKGG|treo → 1 năm\n  b: tù ≤ 5 năm             → 2 năm\n  c: tù (5, 15] năm         → 3 năm\n  d: tù > 15 năm, chung thân… → 5 năm\nda_xoa = VA:\n  - xong_HP_chinh + thoi_han\n      ≤ ngay_pham_toi_moi\n  - xong_HP_bo_sung          # hay chưa rõ\nTT:chưa xoá án tích = KHONG da_xoa", box=[20, 375])
N("173.k1", "K", 800, KY, 115, "173 k1", text=khoan(173, "1", intro_only=True),
  src="BLHS, Điều 173, khoản 1 (phần mở đầu)", role=["CAU_THANH", "KHUNG_HP"],
  attrs={"khung": "CTKGG đến 03 năm | tù 06 tháng – 03 năm", "loại tội (SUY_RA)": "ít nghiêm trọng"},
  cond="HOAC:\n  - gia_tri ∈ [2.000.000, 50.000.000)\n  - VA:\n    - gia_tri < 2.000.000\n    - MOT_TRONG: [diem a, b, c, d, đ]\nhe_qua: {CTKGG ≤ 3 năm | tù 6th–3 năm,\n         tinh_chat: bat_buoc}\nSUY_RA: KN:tội ít nghiêm trọng (9.k1.a)", box=[1305, 280])
N("173.k1.b", "K", 935, KY, 115, "173 k1 b", text=diem(173, "1", "b"), src="BLHS, Điều 173, khoản 1, điểm b",
  role=["DIEU_KIEN"],
  cond="VA:\n  - SK:đã bị kết án {\n      toi ∈ DAN_CHIEU(173.k1.b)\n            ∪ {173} }\n  - TT:chưa xoá án tích   # goi 70.k2\nghi_dau_hieu: dinh_toi += [\n  SK:đã bị kết án,\n  TT:chưa xoá án tích]", box=[1000, 295])
N("173.k1.d", "K", 1070, KY, 115, "173 k1 d", text=diem(173, "1", "d"), src="BLHS, Điều 173, khoản 1, điểm d",
  role=["DIEU_KIEN"], flags=["dinh_tinh"],
  cond="DT:phương tiện kiếm sống chính\n  kind: dinh_tinh   # LLM đánh giá kèm lý do, hoặc hỏi lại")
N("175.k1", "K", 1290, KY, 115, "175 k1", text=khoan(175, "1"), src="BLHS, Điều 175, khoản 1",
  role=["CAU_THANH", "KHUNG_HP"],
  cond="HOAC:\n  - gia_tri ∈ [4.000.000, 50.000.000)\n  - VA:\n    - gia_tri < 4.000.000\n    - MOT_TRONG:\n      - [SK:đã bị xử phạt VPHC, con_vi_pham]\n      - [SK:đã bị kết án, TT:chưa xoá án tích]\n      - [DT:phương tiện kiếm sống chính]")

for k, d in [("9.k1.a", "D9"), ("52.k1.h", "D52"), ("52.k2", "D52"), ("53.k1", "D53"), ("70.k2", "D70"),
             ("173.k1", "D173"), ("175.k1", "D175")]:
    E(k, "THUOC", d, "cau_truc", "lược node khoản 1 cho gọn" if k in ("9.k1.a", "52.k1.h") else "")
E("173.k1.b", "THUOC", "173.k1", "cau_truc")
E("173.k1.d", "THUOC", "173.k1", "cau_truc")
E("D173", "LA_TOI", "TOI:173", "cau_truc")
E("D175", "LA_TOI", "TOI:175", "cau_truc")
E("D173", "CO_KHUNG", "173.k1", "cau_truc", "khung 1 trong 4 khung của Điều 173")
E("173.k1.b", "DAN_CHIEU", "D175", "dan_chieu", "điểm b liệt kê \"…172, 174, 175 và 290\" (còn 168–172, 290: không vẽ)")
E("175.k1", "DAN_CHIEU", "D173", "dan_chieu", "khoản 1 Điều 175 liệt kê \"…172, 173, 174…\"")
E("HD:NQ04.4.8", "HUONG_DAN", "52.k1.h", "huong_dan", "\"quy định tại điểm h khoản 1 Điều 52\"")

# ================================================================ LỚP 2 · ngữ nghĩa
L2 = 305
N("KN:tội ít nghiêm trọng", "KN", 30, L2, 160, "tội ít nghiêm trọng")
N("KN:tái phạm", "KN", 210, L2, 100, "tái phạm", aliases=["tái phạm"])
N("TC:lỗi cố ý", "TC", 330, L2, 95, "lỗi cố ý", aliases=["cố tình", "cố ý"])
N("SK:đã bị kết án", "SK", 450, L2, 130, "đã bị kết án", aliases=["từng bị kết án", "có tiền án", "từng đi tù"],
  slots=["toi", "hinh_phat", "ngay_chap_hanh_xong"])
N("TT:chưa xoá án tích", "TT", 610, L2, 150, "chưa xoá án tích", aliases=["còn án tích", "chưa được xoá án tích"],
  derived=True)
N("HV:trộm cắp", "HV", 800, L2, 110, "trộm cắp", aliases=["lấy trộm", "ăn trộm", "ăn cắp", "móc túi"])
N("DT:tài sản của người khác", "DT", 935, L2, 180, "tài sản của người khác")
N("DT:phương tiện kiếm sống chính", "DT", 1140, L2, 210, "phương tiện kiếm sống chính",
  aliases=["kế sinh nhai", "công cụ kiếm sống", "máy duy nhất để làm việc"])
N("HV:lạm dụng tín nhiệm", "HV", 1390, L2, 160, "lạm dụng tín nhiệm")
N("HV:chiếm đoạt tài sản", "HV", 1040, 400, 170, "chiếm đoạt tài sản")
N("CT:người bị hại", "CT", 1300, 400, 125, "người bị hại", aliases=["nạn nhân"])

E("173.k1", "co_hanh_vi", "HV:trộm cắp", "triplet")
E("173.k1", "doi_tuong", "DT:tài sản của người khác", "triplet")
E("173.k1.b", "yeu_cau", "SK:đã bị kết án", "triplet")
E("173.k1.b", "yeu_cau", "TT:chưa xoá án tích", "triplet")
E("173.k1.d", "doi_tuong", "DT:phương tiện kiếm sống chính", "triplet")
E("175.k1", "co_hanh_vi", "HV:lạm dụng tín nhiệm", "triplet", "chữ \"lạm dụng tín nhiệm\" là tên tội, không có trong khoản 1 (xem chỗ hở H5)")
E("175.k1", "doi_tuong", "DT:tài sản của người khác", "triplet")
E("175.k1", "yeu_cau", "SK:đã bị kết án", "triplet")
E("175.k1", "yeu_cau", "TT:chưa xoá án tích", "triplet")
E("175.k1", "doi_tuong", "DT:phương tiện kiếm sống chính", "triplet")
E("53.k1", "yeu_cau", "SK:đã bị kết án", "triplet")
E("53.k1", "yeu_cau", "TT:chưa xoá án tích", "triplet")
E("53.k1", "yeu_cau", "TC:lỗi cố ý", "triplet")
E("52.k1.h", "dung_khai_niem", "KN:tái phạm", "khai_niem")
E("KN:tái phạm", "dinh_nghia_tai", "53.k1", "khai_niem")
E("TT:chưa xoá án tích", "dinh_nghia_tai", "70.k2", "khai_niem")
E("KN:tội ít nghiêm trọng", "dinh_nghia_tai", "9.k1.a", "khai_niem")
E("HV:trộm cắp", "la_dang_cua", "HV:chiếm đoạt tài sản", "triplet")
E("HV:lạm dụng tín nhiệm", "la_dang_cua", "HV:chiếm đoạt tài sản", "triplet")
E("TT:chưa xoá án tích", "la_trang_thai_cua", "SK:đã bị kết án", "triplet")
E("DT:phương tiện kiếm sống chính", "thuoc_ve", "CT:người bị hại", "triplet")

# ================================================================ LỚP 3 · logic (cạnh)
E("52.k2", "LOAI_TRU", "52.k1.h", "loai_tru", "chặn khi tình tiết đã là dấu hiệu định tội/định khung (theo ca)")
E("173.k1", "SUY_RA", "KN:tội ít nghiêm trọng", "suy_ra", "code tính: max khung 3 năm ⇒ Điều 9 k1 a")
E("173.k1.b", "goi", "70.k2", "goi", "hỏi chua_xoa_an_tich")
E("53.k1", "goi", "70.k2", "goi", "hỏi chua_xoa_an_tich")

# ================================================================ luồng truy vấn (03)
QUESTION = ("Anh B từng bị kết án 2 năm tù về tội lạm dụng tín nhiệm chiếm đoạt tài sản, ra tù được 1 năm. "
            "Nay B lấy trộm chiếc điện thoại 1,8 triệu của một người chạy xe ôm công nghệ (máy duy nhất để nhận cuốc). "
            "B có phạm tội không? Có phải tái phạm không?")
STEPS = [
    {"k": "B1", "who": "LLM + code", "title": "Câu hỏi → phiếu sự kiện",
     "html": "<p>LLM điền phiếu bằng <b>đúng tên node lớp 2</b>. Song song, code khớp <i>cách gọi khác</i> "
             "(\"lấy trộm\" → <i>trộm cắp</i>, \"từng bị kết án\" → <i>đã bị kết án</i>).</p>"
             "<pre>HV:trộm cắp\nDT:tài sản của người khác\nDT:phương tiện kiếm sống chính   (cần xác nhận)\n"
             "SK:đã bị kết án {toi: 175, hinh_phat: tù 2 năm,\n                 xong: 1 năm trước}\nTC:lỗi cố ý\ngia_tri = 1.800.000</pre>"
             "<div class='box'><b>Không điền</b> <i>chưa xoá án tích</i>: đó là node suy ra, code tính ở B4.</div>",
     "s": {"HV:trộm cắp": "in", "DT:tài sản của người khác": "in", "DT:phương tiện kiếm sống chính": "in",
           "SK:đã bị kết án": "in", "TC:lỗi cố ý": "in"}},
    {"k": "B2", "who": "đồ thị", "title": "Đi ngược từ lớp 2 lên khoản/điểm",
     "html": "<p>Từ các node đã khớp, theo cạnh triplet đi <b>ngược</b> lên lớp 1.</p>"
             "<table><tr><td>173 k1</td><td>trộm cắp, tài sản</td><td>giữ</td></tr>"
             "<tr><td>173 k1 b</td><td>đã bị kết án</td><td>giữ</td></tr>"
             "<tr><td>173 k1 d</td><td>phương tiện kiếm sống</td><td>giữ</td></tr>"
             "<tr><td>53 k1</td><td>đã bị kết án, cố ý</td><td>giữ (chung)</td></tr>"
             "<tr><td>175 k1</td><td>3 node khớp, nhiều nhất</td><td><b>loại</b></td></tr></table>"
             "<div class='box warn'>175 k1 khớp nhiều node nhất nhưng hành vi chính là <i>lạm dụng tín nhiệm</i>, "
             "không khớp <i>trộm cắp</i> ⇒ loại khỏi định tội. Đây là lý do cần luật lọc \"hành vi chính\".</div>",
     "s": {"HV:trộm cắp": "in", "DT:tài sản của người khác": "in", "DT:phương tiện kiếm sống chính": "in",
           "SK:đã bị kết án": "in", "TC:lỗi cố ý": "in",
           "173.k1": "hit", "173.k1.b": "hit", "173.k1.d": "hit", "53.k1": "hit", "175.k1": "drop"}},
    {"k": "B3", "who": "đồ thị", "title": "Mở rộng: dẫn chiếu, định nghĩa, khung, quy định chung",
     "html": "<ul><li><b>DAN_CHIEU</b> 173 k1 b → Điều 175: tội cũ của B có nằm trong danh sách không.</li>"
             "<li><b>dinh_nghia_tai</b> <i>chưa xoá án tích</i> → 70 k2.</li>"
             "<li><b>CO_KHUNG</b> Điều 173 → 173 k1.</li>"
             "<li><b>ap_dung_chung</b>: thêm Điều 9, 52, 53 dù câu hỏi không nhắc. Từ đó 52 k1 h, 52 k2, 9 k1 a.</li>"
             "<li><b>HUONG_DAN</b>: NQ 04 Đ4 k8 gắn vào 52 k1 h.</li></ul>",
     "s": {"173.k1": "hit", "173.k1.b": "hit", "173.k1.d": "hit", "53.k1": "hit", "175.k1": "drop",
           "D175": "hit", "TT:chưa xoá án tích": "hit", "70.k2": "hit", "D173": "hit", "D9": "hit", "D52": "hit",
           "D53": "hit", "52.k1.h": "hit", "52.k2": "hit", "9.k1.a": "hit", "HD:NQ04.4.8": "hit",
           "KN:tái phạm": "hit", "KN:tội ít nghiêm trọng": "hit"}},
    {"k": "B4", "who": "code", "title": "Chạy biểu thức lớp 3: đúng / sai / chưa rõ",
     "html": "<pre>70 k2:   tù 2 năm ≤ 5 → điểm b → thời hạn 2 năm\n"
             "         ra tù 1 năm < 2 năm ⇒ chưa xoá án tích = ĐÚNG\n"
             "         (HP bổ sung: chưa rõ, nhưng VA(sai, ?) = sai\n"
             "          ⇒ không đổi kết quả: logic 3 giá trị)\n"
             "173 k1 b: tội cũ 175 ∈ DAN_CHIEU ✓  chưa xoá ✓ ⇒ ĐÚNG\n"
             "173 k1 d: dinh_tinh ⇒ CHƯA RÕ (LLM nhận định)\n"
             "173 k1:  1,8tr ∈ [2tr, 50tr)? sai\n"
             "         < 2tr VÀ MOT_TRONG(b đúng) ⇒ ĐÚNG\n"
             "9 k1 a:  SUY_RA max 3 năm ⇒ ít nghiêm trọng\n"
             "53 k1:   kết án ✓ chưa xoá ✓ cố ý ✓ ⇒ TÁI PHẠM\n"
             "52 k1 h: tái phạm ⇒ tăng nặng?\n"
             "52 k2:   án tích đã ghi làm dấu hiệu định tội\n"
             "         (173 k1 b) ⇒ CHẶN 52 k1 h</pre>"
             "<div class='box warn'>Kết luận \"tái phạm không được tính tăng nặng\" là tự suy ra: <b>cần xác nhận</b> (N12).</div>",
     "s": {"70.k2": "T", "TT:chưa xoá án tích": "T", "173.k1.b": "T", "173.k1.d": "U", "173.k1": "T",
           "9.k1.a": "T", "KN:tội ít nghiêm trọng": "T", "53.k1": "T", "KN:tái phạm": "T", "52.k1.h": "F",
           "52.k2": "T", "175.k1": "drop"}},
    {"k": "B5", "who": "LLM", "title": "Viết câu trả lời từ chuỗi lập luận",
     "html": "<div class='box'><b>Có.</b> B phạm tội trộm cắp tài sản theo điểm b khoản 1 Điều 173 BLHS: "
             "tài sản 1,8 triệu (dưới 2 triệu) nhưng B đã bị kết án về tội tại Điều 175 và chưa được xoá án tích "
             "(Điều 70 khoản 2 điểm b: tù đến 05 năm thì cần 02 năm; B mới ra tù 1 năm). "
             "Khung: cải tạo không giam giữ đến 03 năm hoặc tù 06 tháng đến 03 năm; tội ít nghiêm trọng (Điều 9).<br><br>"
             "<b>Có tái phạm</b> theo khoản 1 Điều 53. Nhưng vì án tích đã là dấu hiệu định tội, tái phạm không được "
             "coi là tình tiết tăng nặng (khoản 2 Điều 52). <i>Cần xác nhận.</i><br><br>"
             "Điểm d (phương tiện kiếm sống chính) là <b>chưa rõ</b>; không làm đổi kết quả.</div>"
             "<p>LLM chỉ viết lại. Không tự cộng ngày, không tự so ngưỡng.</p>",
     "s": {"173.k1.b": "T", "173.k1": "T", "70.k2": "T", "53.k1": "T", "52.k2": "T", "9.k1.a": "T", "173.k1.d": "U"}},
    {"k": "B6", "who": "code", "title": "Kiểm tra câu trả lời",
     "html": "<ul><li>Mỗi trích dẫn (173 k1 b, 70 k2 b, 53 k1, 52 k2, 9 k1 a) có trong đồ thị và khớp nguyên văn (NFC).</li>"
             "<li>Mỗi con số (1,8tr &lt; 2tr; 1 năm &lt; 2 năm; max 3 năm) khớp với bước tính ở B4.</li>"
             "<li>Mỗi kết luận có một nút ĐÚNG/CHƯA RÕ tương ứng trong chuỗi lập luận.</li>"
             "<li>Không trích 175 k1 làm căn cứ định tội (đã loại ở B2).</li></ul>",
     "s": {"173.k1.b": "T", "173.k1": "T", "70.k2": "T", "53.k1": "T", "52.k2": "T", "9.k1.a": "T", "173.k1.d": "U",
           "175.k1": "drop"}},
]

# ================================================================ chỗ thiết kế còn hở (lộ ra khi dựng)
GAPS = [
    {"k": "H1", "q": "N3", "title": "Một khoản có nhiều vai trò",
     "text": "173 k1 vừa là cấu thành (CAU_THANH) vừa là khung (KHUNG_HP). Thiết kế ghi \"vai trò\" số ít. "
             "Ví dụ này dùng danh sách. Cần chốt: một giá trị hay danh sách.",
     "nodes": ["173.k1", "175.k1"]},
    {"k": "H2", "q": "N4, N5", "title": "Biểu thức của khoản trỏ vào điểm hay vào node lớp 2?",
     "text": "02 viết biểu thức 175 k1 trỏ thẳng vào node lớp 2. Nhưng 173 k1 có điểm riêng (a–đ), mỗi điểm đã có biểu thức. "
             "Ví dụ này cho 173 k1 gọi <code>diem a, b, c, d, đ</code> (lớp 1), còn 175 k1 thì không (điểm của nó là hành vi). "
             "Hai cách cùng tồn tại là chưa nhất quán.",
     "nodes": ["173.k1", "173.k1.b", "173.k1.d", "175.k1"]},
    {"k": "H3", "q": "N2, N5", "title": "Node dùng chung nhưng ràng buộc khác nhau",
     "text": "<i>đã bị kết án</i> ở 173 k1 b chỉ tính 9 tội cụ thể; ở 53 k1 thì mọi tội. Ràng buộc phải nằm trong biểu thức "
             "(<code>{toi ∈ DAN_CHIEU(...)}</code>), tức biểu thức đọc cạnh lớp 1 và thuộc tính của sự kiện. "
             "Ngôn ngữ biểu thức ở 04 chưa có cú pháp cho thuộc tính (<code>toi</code>, <code>hinh_phat</code>).",
     "nodes": ["SK:đã bị kết án", "173.k1.b", "53.k1", "D175"]},
    {"k": "H4", "q": "N2", "title": "Sự kiện nhập và sự kiện suy ra chưa được phân biệt",
     "text": "<i>chưa xoá án tích</i> không do LLM điền mà code tính qua 70 k2 (03 có nói). Nhưng lớp 2 chưa đánh dấu node nào LLM "
             "được điền, node nào chỉ code suy ra. Ví dụ này thêm cờ <code>derived</code> cho TT; KN (<i>tái phạm</i>, "
             "<i>ít nghiêm trọng</i>) cũng là kết quả suy ra.",
     "nodes": ["TT:chưa xoá án tích", "70.k2", "KN:tái phạm", "KN:tội ít nghiêm trọng"]},
    {"k": "H5", "q": "N1, N2", "title": "Ranh giới hành vi (HV) và tội (Toi) chưa rõ",
     "text": "02 ghi (175 k1) → <i>lạm dụng tín nhiệm</i>. Nhưng chữ đó là tên tội. Hành vi trong khoản là "
             "\"vay, mượn, thuê… rồi dùng thủ đoạn gian dối hoặc bỏ trốn để chiếm đoạt\". Cần chốt HV lấy từ chữ trong khoản hay từ tên tội.",
     "nodes": ["HV:lạm dụng tín nhiệm", "TOI:175", "175.k1"]},
    {"k": "H6", "q": "N1", "title": "\"Hành vi chính\" để lọc ở B2 chưa được định nghĩa",
     "text": "Đi ngược từ node chung kéo theo nhiễu: 175 k1 khớp nhiều node hơn 173 k1. B2 lọc bằng \"hành vi chính phải khớp\". "
             "Đề xuất: hành vi chính = cạnh <code>co_hanh_vi</code> từ khoản có vai trò CAU_THANH. Chưa ghi trong thiết kế.",
     "nodes": ["175.k1", "173.k1", "HV:trộm cắp", "HV:lạm dụng tín nhiệm"]},
    {"k": "H7", "q": "N4, N12", "title": "LOAI_TRU không phải cạnh tĩnh",
     "text": "52 k2 chặn 52 k1 h <b>tuỳ ca</b>: chỉ khi sự kiện đã dùng làm dấu hiệu định tội/định khung. Cạnh trong đồ thị chỉ trỏ tới quy tắc; "
             "quyết định cần một sổ \"đã dùng\" ghi lúc chạy (173 k1 b ghi vào). 04 có nhắc, 02 vẽ như cạnh thường.",
     "nodes": ["52.k2", "52.k1.h", "173.k1.b"]},
    {"k": "H8", "q": "N4", "title": "SUY_RA lưu sẵn hay tính lúc hỏi?",
     "text": "173 k1 → <i>ít nghiêm trọng</i> không đổi theo câu hỏi, lưu sẵn được. <i>tái phạm</i> thì theo từng ca, chỉ tính lúc chạy. "
             "Cần tách hai loại.",
     "nodes": ["173.k1", "KN:tội ít nghiêm trọng", "KN:tái phạm", "53.k1"]},
    {"k": "H9", "q": "N8", "title": "Chưa có ngày hiệu lực",
     "text": "70 k2 tính thời hạn từ ngày chấp hành xong tới ngày phạm tội mới. NQ 04/2025 chỉ có hiệu lực từ 15/11/2025. "
             "Node chưa có thuộc tính hiệu lực, nên chưa biết áp quy định nào cho hành vi ở ngày nào.",
     "nodes": ["70.k2", "HD:NQ04.4.8", "VB:NQ04", "VB:BLHS"]},
]

# kiểm tra: mọi cạnh trỏ tới node có thật; mọi nguyên văn không rỗng
ids = {n["id"] for n in NODES}
for e in EDGES:
    assert e[0] in ids and e[2] in ids, e
for st in STEPS:
    assert set(st["s"]) <= ids, set(st["s"]) - ids
for g in GAPS:
    assert set(g["nodes"]) <= ids, set(g["nodes"]) - ids
for n in NODES:
    if n["t"] in ("K", "HD"):
        assert n.get("text", "").strip(), n["id"]

data = {"nodes": NODES, "edges": EDGES, "steps": STEPS, "gaps": GAPS, "question": QUESTION}
html = open(TPL, encoding="utf-8").read().replace("/*__DATA__*/null", json.dumps(data, ensure_ascii=False))
open(OUT, "w", encoding="utf-8").write(html)
print(f"{len(NODES)} node, {len(EDGES)} cạnh → {OUT}")
