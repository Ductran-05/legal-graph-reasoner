"""Dựng dữ liệu subgraph Điều 173 từ văn bản gốc và ghi ra file HTML.

Chạy: python3 -I build.py <thư mục chứa blhs.txt, nq.txt, xlvphc.txt> <template.html> <out.html>
"""
import json
import re
import sys
import unicodedata

SRC, TPL, OUT = sys.argv[1], sys.argv[2], sys.argv[3]


def load(name):
    t = open(f"{SRC}/{name}", encoding="utf-8").read()
    t = unicodedata.normalize("NFC", t)
    return t.replace("\xa0", " ").replace(" ", "\n")


BL, NQ, XL = load("blhs.txt"), load("nq.txt"), load("xlvphc.txt")
FOOTNOTE = re.compile(r"\[\d+\]")


def article(text, n):
    m = re.search(r"\nĐiều %d\." % n, text)
    s = m.start() + 1
    e = re.search(r"\n(Điều \d+\.|Mục \d|Chương [IVXLC]+\b)", text[s + 5:])
    return text[s: s + 5 + e.start()] if e else text[s: s + 4000]


def parse(art):
    lines = [FOOTNOTE.sub("", l).strip() for l in art.split("\n") if l.strip()]
    title, clauses = lines[0], []
    for l in lines[1:]:
        m = re.match(r"^(\d+)\.\s*(.*)", l)
        p = re.match(r"^([a-zđ])\)\s*(.*)", l)
        if m:
            clauses.append({"n": m.group(1), "text": m.group(2), "pts": [], "tail": ""})
        elif p and clauses:
            clauses[-1]["pts"].append({"l": p.group(1), "text": p.group(2)})
        elif clauses:
            c = clauses[-1]
            if c["pts"]:
                c["tail"] += ("\n" if c["tail"] else "") + l
            else:
                c["text"] += "\n" + l
    return title, {c["n"]: c for c in clauses}


def full_clause(c):
    out = c["text"]
    for p in c["pts"]:
        out += f"\n{p['l']}) {p['text']}"
    if c["tail"]:
        out += "\n" + c["tail"]
    return out


nodes, clusters, edges = {}, [], []


def node(nid, typ, label, text="", **kw):
    nodes[nid] = {"id": nid, "type": typ, "label": label, "text": text, **kw}
    return nid


# ---------------------------------------------------------------- metadata
# Vai trò, nhãn ngắn, thuộc tính và biểu thức điều kiện cho từng khoản/điểm.
M = {}


def meta(nid, label, role=None, attrs=None, cond=None, note=None, kind=None):
    M[nid] = {"label": label, "role": role, "attrs": attrs or {}, "cond": cond, "note": note, "kind": kind}


meta("BLHS.173.k1", "k1 · cấu thành cơ bản", "CAU_THANH",
     {"hành vi": "trộm cắp", "đối tượng": "tài sản của người khác",
      "khung": "CTKGG đến 03 năm | tù 06 tháng – 03 năm",
      "loại tội": "ít nghiêm trọng (code suy ra từ Điều 9)"},
     """HOAC:
  - gia_tri IN [2.000.000, 50.000.000)
  - VA:
      - gia_tri < 2.000.000
      - MOT_TRONG: [k1.a, k1.b, k1.c, k1.d, k1.đ]
he_qua:
  CHON_MOT:
    - cai_tao_khong_giam_giu: {max: 3 nam}
    - tu: {min: 6 thang, max: 3 nam}""")
meta("BLHS.173.k1.a", "a) đã bị xử phạt VPHC mà còn vi phạm", "DIEU_KIEN", {},
     """VA:
  - TON_TAI quyet_dinh_xu_phat_vphc:
      hanh_vi: chiem_doat_tai_san
  - KHONG: duoc_coi_la_chua_bi_xu_phat(quyet_dinh, ngay_pham_toi)
      # → gọi XLVPHC.7.k1 (06 tháng / 01 năm)
  - con_vi_pham: true""",
     "Dẫn chiếu sang văn bản khác: thời hạn \"coi như chưa bị xử phạt\" nằm ở Điều 7 Luật XLVPHC, không nằm trong BLHS.")
meta("BLHS.173.k1.b", "b) đã bị kết án, chưa xoá án tích", "DIEU_KIEN", {},
     """VA:
  - TON_TAI ban_an_cu:
      toi IN [173, 168, 169, 170, 171, 172, 174, 175, 290]
      # 173 = "tội này" (dẫn chiếu ngầm về chính nó)
  - KHONG: da_xoa_an_tich(ban_an_cu, ngay_pham_toi)
      # → khái niệm "xoá án tích" → Điều 69, 70, 71
  - con_vi_pham: true""",
     "Một điểm, ba hướng ra ngoài: 8 điều được liệt kê (dẫn chiếu tường minh), \"tội này\" (dẫn chiếu ngầm về 173), và \"xoá án tích\" (khái niệm định nghĩa ở Điều 69–71).")
meta("BLHS.173.k1.c", "c) ảnh hưởng xấu đến ANTT", "DIEU_KIEN", {},
     """dinh_tinh: "gây ảnh hưởng xấu đến an ninh, trật tự, an toàn xã hội"
# code không tự quyết được: cần sự kiện cụ thể + đánh giá""", kind="dinh_tinh")
meta("BLHS.173.k1.d", "d) phương tiện kiếm sống chính", "DIEU_KIEN", {},
     """su_kien: tai_san.la_phuong_tien_kiem_song_chinh(bi_hai)
# cần sự kiện; câu hỏi thường không nêu""", kind="dinh_tinh")
meta("BLHS.173.k1.đ", "đ) di vật, cổ vật", "DIEU_KIEN", {},
     """tai_san.loai IN [di_vat, co_vat]
# khái niệm theo Luật Di sản văn hoá (không có trong bộ nguồn)""")
meta("BLHS.173.k2", "k2 · khung tù 02 – 07 năm", "KHUNG_HP",
     {"hình phạt": "tù", "min": "02 năm", "max": "07 năm", "loại tội": "nghiêm trọng (suy ra)"},
     """MOT_TRONG: [k2.a, k2.b, k2.c, k2.d, k2.đ, k2.e, k2.g]
he_qua: {tu: {min: 2 nam, max: 7 nam}}""")
meta("BLHS.173.k2.a", "a) có tổ chức", "TINH_TIET_DINH_KHUNG", {},
     "co_to_chuc(vu_an)\n# khái niệm: Điều 17 k2; hướng dẫn: NQ 04/2025 Đ4 k1")
meta("BLHS.173.k2.b", "b) có tính chất chuyên nghiệp", "TINH_TIET_DINH_KHUNG", {},
     """VA:
  - so_lan_pham_toi >= 5   # chưa hết thời hiệu / chưa xoá án tích
  - lay_loi_bat_chinh_lam_nguon_thu_nhap
# BLHS không định nghĩa; định nghĩa chỉ có ở NQ 04/2025 Đ4 k2""")
meta("BLHS.173.k2.c", "c) 50 – dưới 200 triệu", "TINH_TIET_DINH_KHUNG", {},
     "gia_tri IN [50.000.000, 200.000.000)")
meta("BLHS.173.k2.d", "d) thủ đoạn xảo quyệt, nguy hiểm", "TINH_TIET_DINH_KHUNG", {},
     "dinh_tinh: \"thủ đoạn xảo quyệt, nguy hiểm\"", kind="dinh_tinh")
meta("BLHS.173.k2.đ", "đ) hành hung để tẩu thoát", "TINH_TIET_DINH_KHUNG", {},
     "su_kien: hanh_hung AND muc_dich == tau_thoat")
meta("BLHS.173.k2.e", "e) bảo vật quốc gia", "TINH_TIET_DINH_KHUNG", {},
     "tai_san.loai == bao_vat_quoc_gia\n# khái niệm theo Luật Di sản văn hoá")
meta("BLHS.173.k2.g", "g) tái phạm nguy hiểm", "TINH_TIET_DINH_KHUNG", {},
     "tai_pham_nguy_hiem(nguoi, ngay_pham_toi)\n# → gọi BLHS.53.k2")
meta("BLHS.173.k3", "k3 · khung tù 07 – 15 năm", "KHUNG_HP",
     {"hình phạt": "tù", "min": "07 năm", "max": "15 năm", "loại tội": "rất nghiêm trọng (suy ra)"},
     """HOAC:
  - gia_tri IN [200.000.000, 500.000.000)   # điểm a
  - loi_dung_thien_tai_dich_benh            # điểm b
he_qua: {tu: {min: 7 nam, max: 15 nam}}""")
meta("BLHS.173.k4", "k4 · khung tù 12 – 20 năm", "KHUNG_HP",
     {"hình phạt": "tù", "min": "12 năm", "max": "20 năm", "loại tội": "đặc biệt nghiêm trọng (suy ra)"},
     """HOAC:
  - gia_tri >= 500.000.000                  # điểm a
  - loi_dung_chien_tranh_khan_cap           # điểm b
he_qua: {tu: {min: 12 nam, max: 20 nam}}""")
meta("BLHS.173.k5", "k5 · phạt tiền bổ sung", "HP_BO_SUNG",
     {"loại": "phạt tiền", "mức": "5 – 50 triệu", "tính chất": "tuỳ nghi (\"có thể\")"})

meta("BLHS.9.k1", "k1 · 4 loại theo mức cao nhất của khung", "DINH_NGHIA", {},
     """loai_toi(khung) =
  max <= 3 nam tu (hoặc tiền, CTKGG)   → it_nghiem_trong
  3 nam < max <= 7 nam                 → nghiem_trong
  7 nam < max <= 15 nam                → rat_nghiem_trong
  max > 15 nam | chung_than | tu_hinh  → dac_biet_nghiem_trong""")
meta("BLHS.9.k1.a", "a) ít nghiêm trọng (≤ 03 năm)", "DINH_NGHIA")
meta("BLHS.9.k1.b", "b) nghiêm trọng (03 – 07 năm)", "DINH_NGHIA")
meta("BLHS.9.k1.c", "c) rất nghiêm trọng (07 – 15 năm)", "DINH_NGHIA")
meta("BLHS.9.k1.d", "d) đặc biệt nghiêm trọng (> 15 năm…)", "DINH_NGHIA")
meta("BLHS.12.k1", "k1 · đủ 16 tuổi: mọi tội", "DIEU_KIEN_AP_DUNG", {}, "tuoi >= 16")
meta("BLHS.12.k2", "k2 · 14 – 16 tuổi: chỉ tội RNT/ĐBNT liệt kê", "DIEU_KIEN_AP_DUNG", {},
     """VA:
  - 14 <= tuoi < 16
  - dieu IN [123, 134, …, 168, 169, 170, 171, 173, …, 290, …, 304]
  - loai_toi IN [rat_nghiem_trong, dac_biet_nghiem_trong]
# với Điều 173: chỉ khoản 3 và khoản 4""",
     "Dẫn chiếu ngược: Điều 173 không nhắc gì tới Điều 12, nhưng Điều 12 lại liệt kê 173. Muốn thấy cạnh này phải đi chiều vào (incoming).")
meta("BLHS.17.k2", "k2 · phạm tội có tổ chức", "DINH_NGHIA", {},
     "co_to_chuc = dong_pham AND cau_ket_chat_che")
meta("BLHS.51.k1", "k1 · danh sách tình tiết giảm nhẹ", "TINH_TIET", {"chiều": "giảm"})
meta("BLHS.51.k1.i", "i) lần đầu và ít nghiêm trọng", "TINH_TIET", {"chiều": "giảm"},
     "VA: [pham_toi_lan_dau, loai_toi == it_nghiem_trong]")
meta("BLHS.51.k1.s", "s) thành khẩn khai báo, ăn năn", "TINH_TIET", {"chiều": "giảm"},
     "dinh_tinh: thanh_khan_khai_bao OR an_nan_hoi_cai", kind="dinh_tinh")
meta("BLHS.51.k3", "k3 · đã là dấu hiệu định tội/khung thì không tính", "LOAI_TRU")
meta("BLHS.52.k1", "k1 · danh sách tình tiết tăng nặng", "TINH_TIET", {"chiều": "tăng"})
meta("BLHS.52.k1.a", "a) có tổ chức", "TINH_TIET", {"chiều": "tăng"}, "co_to_chuc(vu_an)")
meta("BLHS.52.k1.b", "b) có tính chất chuyên nghiệp", "TINH_TIET", {"chiều": "tăng"},
     "chuyen_nghiep(nguoi)  # định nghĩa: NQ 04/2025 Đ4 k2")
meta("BLHS.52.k1.h", "h) tái phạm / tái phạm nguy hiểm", "TINH_TIET", {"chiều": "tăng"},
     "HOAC: [tai_pham(), tai_pham_nguy_hiem()]  # → Điều 53")
meta("BLHS.52.k2", "k2 · đã là dấu hiệu định tội/khung thì không tính", "LOAI_TRU", {},
     """VOI_MOI t IN tinh_tiet_tang_nang(52.k1):
  NEU t DA_DUNG_LAM dau_hieu_dinh_toi HOAC dau_hieu_dinh_khung
  THI loai t""")
meta("BLHS.53.k1", "k1 · tái phạm", "DINH_NGHIA", {},
     """VA:
  - TON_TAI ban_an_cu: KHONG da_xoa_an_tich(ban_an_cu, ngay_moi)
  - HOAC:
      - toi_moi.loi == co_y
      - VA: [toi_moi.loi == vo_y,
             toi_moi.loai IN [rat_nghiem_trong, dac_biet_nghiem_trong]]""")
meta("BLHS.53.k2", "k2 · tái phạm nguy hiểm", "DINH_NGHIA", {}, "HOAC: [53.k2.a, 53.k2.b]")
meta("BLHS.53.k2.a", "a) án cũ RNT/ĐBNT cố ý + tội mới RNT/ĐBNT cố ý", "DINH_NGHIA", {},
     """VA:
  - ban_an_cu.loai IN [rat_nghiem_trong, dac_biet_nghiem_trong]
  - ban_an_cu.loi == co_y
  - KHONG da_xoa_an_tich(ban_an_cu, ngay_moi)
  - toi_moi.loai IN [rat_nghiem_trong, dac_biet_nghiem_trong]
  - toi_moi.loi == co_y""")
meta("BLHS.53.k2.b", "b) đã tái phạm + lại phạm tội cố ý", "DINH_NGHIA", {},
     "VA: [da_tung_tai_pham, KHONG da_xoa_an_tich(...), toi_moi.loi == co_y]")
meta("BLHS.65.k1", "k1 · điều kiện hưởng án treo", "DIEU_KIEN_AP_DUNG",
     {"tính chất": "tuỳ nghi (Tòa quyết)"},
     """VA:
  - muc_phat_tu <= 3 nam            # code kiểm được
  - nhan_than, tinh_tiet_giam_nhe   # định tính
  - khong_can_bat_chap_hanh         # định tính
he_qua: {an_treo: true, thu_thach: 1–5 nam}""", kind="dinh_tinh")
meta("BLHS.69.k1", "k1 · xoá theo Điều 70–73; coi như chưa bị kết án", "DINH_NGHIA")
meta("BLHS.69.k2", "k2 · ai không bị coi là có án tích", "DINH_NGHIA", {},
     """KHONG co_an_tich NEU HOAC:
  - VA: [loi == vo_y, loai_toi IN [it_nghiem_trong, nghiem_trong]]
  - duoc_mien_hinh_phat""")
meta("BLHS.70.k1", "k1 · phạm vi: tội ngoài Chương XIII, XXVI", "DIEU_KIEN_AP_DUNG", {},
     """VA:
  - ban_an.chuong NOT IN [XIII, XXVI]   # 173 thuộc Chương XVI
  - HOAC: [chap_hanh_xong_hp_chinh, het_thu_thach_an_treo, het_thoi_hieu_tha]""")
meta("BLHS.70.k2", "k2 · thời hạn tự động xoá án tích", "DIEU_KIEN_AP_DUNG", {},
     """da_xoa_an_tich(ban_an, ngay) =
  VA:
    - chap_hanh_xong(hp_bo_sung, quyet_dinh_khac)
    - KHONG pham_toi_moi TRONG [moc, moc + thoi_han)
    - ngay >= moc + thoi_han
  moc      = ngay chap hanh xong hp chinh | het thu thach an treo
  thoi_han = BANG(k2.a … k2.d) theo hp chinh""")
meta("BLHS.70.k2.a", "a) 01 năm: cảnh cáo, tiền, CTKGG, án treo", "DIEU_KIEN_AP_DUNG")
meta("BLHS.70.k2.b", "b) 02 năm: tù đến 05 năm", "DIEU_KIEN_AP_DUNG")
meta("BLHS.70.k2.c", "c) 03 năm: tù 05 – 15 năm", "DIEU_KIEN_AP_DUNG")
meta("BLHS.70.k2.d", "d) 05 năm: tù > 15 năm, chung thân…", "DIEU_KIEN_AP_DUNG")
meta("BLHS.71.k1", "k1 · Chương XIII, XXVI: Tòa quyết định", "DIEU_KIEN_AP_DUNG", {},
     """VA:
  - ban_an.chuong IN [XIII, XXVI]
  - co_quyet_dinh_cua_toa   # code không tự tính được, phải hỏi""")

# ---------------------------------------------------------------- BLHS articles
SPECS = {
    173: {"1": "all", "2": "all", "3": [], "4": [], "5": []},
    9: {"1": "all"},
    12: {"1": [], "2": []},
    17: {"2": []},
    51: {"1": ["i", "s"], "3": []},
    52: {"1": ["a", "b", "h"], "2": []},
    53: {"1": [], "2": "all"},
    65: {"1": []},
    69: {"1": [], "2": []},
    70: {"1": [], "2": "all"},
    71: {"1": []},
}
CHUNG = {9, 12, 51, 52, 65}
HEAD_LABEL = {
    173: "Điều 173 · Tội trộm cắp tài sản", 9: "Điều 9 · Phân loại tội phạm",
    12: "Điều 12 · Tuổi chịu TNHS", 17: "Điều 17 · Đồng phạm",
    51: "Điều 51 · Tình tiết giảm nhẹ", 52: "Điều 52 · Tình tiết tăng nặng",
    53: "Điều 53 · Tái phạm, tái phạm nguy hiểm", 65: "Điều 65 · Án treo",
    69: "Điều 69 · Xoá án tích", 70: "Điều 70 · Đương nhiên xoá án tích",
    71: "Điều 71 · Xoá án tích theo QĐ của Tòa",
}
POS = {  # cột, y
    12: (20, 50), 65: (20, 160),
    173: (310, 50),
    69: (880, 50), 70: (880, 160), 71: (880, 374), 53: (880, 458), 17: (880, 620), 9: (880, 704),
    51: (1170, 50), 52: (1170, 212),
}

for n, spec in SPECS.items():
    art = article(BL, n)
    title, cl = parse(art)
    did = f"BLHS.{n}"
    extra = {"chuong": "XVI · Các tội xâm phạm sở hữu"} if n == 173 else {}
    node(did, "Dieu", HEAD_LABEL[n], title + "\n\n" + "\n".join(
        f"{k}. " + full_clause(c) for k, c in cl.items()),
        loc=f"BLHS, Điều {n}", chung=n in CHUNG, attrs=extra)
    rows = []
    for k, pts in spec.items():
        c = cl[k]
        kid = f"{did}.k{k}"
        m = M.get(kid, {"label": f"k{k}"})
        node(kid, "Khoan", m["label"], f"{k}. " + full_clause(c), loc=f"BLHS, Điều {n} khoản {k}",
             role=m.get("role"), attrs=m.get("attrs", {}), cond=m.get("cond"), note=m.get("note"), kind=m.get("kind"))
        rows.append({"id": kid, "ind": 0})
        want = [p["l"] for p in c["pts"]] if pts == "all" else pts
        for p in c["pts"]:
            if p["l"] not in want:
                continue
            pid = f"{kid}.{p['l']}"
            m = M.get(pid, {"label": f"{p['l']}) {p['text'][:40]}"})
            lead = c["text"].split("\n")[0]
            node(pid, "Diem", m["label"], f"{p['l']}) {p['text']}\n\n— thuộc khoản {k}: {lead}",
                 loc=f"BLHS, Điều {n} khoản {k} điểm {p['l']}",
                 role=m.get("role"), attrs=m.get("attrs", {}), cond=m.get("cond"), note=m.get("note"), kind=m.get("kind"))
            rows.append({"id": pid, "ind": 1})
    x, y = POS[n]
    clusters.append({"id": f"c{n}", "header": did, "rows": rows, "x": x, "y": y, "w": 270 if n == 173 else 260})

# Các điều chỉ được dẫn chiếu tới (không mở khoản)
stub_rows = []
for n in [168, 169, 170, 171, 172, 174, 175, 290]:
    title, _ = parse(article(BL, n))
    lab = re.sub(r"^Điều \d+\.\s*", "", title)
    node(f"BLHS.{n}", "Dieu", f"Điều {n} · {lab}", article(BL, n).strip()[:1200] + "…",
         loc=f"BLHS, Điều {n}", stub=True)
    stub_rows.append({"id": f"BLHS.{n}", "ind": 0})
clusters.append({"id": "cstub", "header": None, "title": "Các điều chỉ được dẫn chiếu (chưa mở khoản)",
                 "rows": stub_rows, "x": 20, "y": 244, "w": 260})

# Tội danh và văn bản
node("TOI:trộm cắp tài sản", "Toi", "Tội: trộm cắp tài sản",
     "Node tội danh. Câu hỏi đời thường (\"lấy trộm\", \"chôm\", \"móc túi\"…) đi vào đồ thị qua node này.",
     loc="suy ra từ tiêu đề Điều 173")
clusters.append({"id": "ctoi", "header": "TOI:trộm cắp tài sản", "rows": [], "x": 310, "y": 6, "w": 200})
node("VB:BLHS", "VanBan", "Văn bản: BLHS 100/2015/QH13",
     "Bộ luật Hình sự 2015, bản trong bộ nguồn (đã sửa đổi, bổ sung). Mọi node Dieu ở trên đều THUOC văn bản này.",
     loc="NGUỒN VĂN BẢN PHÁP LUẬT HÌNH SỰ/1. Bộ luật hình sự 2015.doc")
clusters.append({"id": "cvb", "header": "VB:BLHS", "rows": [], "x": 310, "y": 580, "w": 270})

# Nghị quyết 04/2025
nq4_t, nq4 = parse(article(NQ, 4))
nq5_t, nq5 = parse(article(NQ, 5))
node("VB:NQ04", "VanBan", "NQ 04/2025/NQ-HĐTP (hướng dẫn Đ51, Đ52)",
     "Nghị quyết 04/2025/NQ-HĐTP của Hội đồng Thẩm phán TANDTC, thông qua 30/9/2025, hiệu lực từ 15/11/2025. Hướng dẫn áp dụng tình tiết giảm nhẹ, tăng nặng tại Điều 51, 52 BLHS.",
     loc="NGUỒN VĂN BẢN PHÁP LUẬT HÌNH SỰ/7. Nghị quyết 04 …doc", attrs={"hiệu lực": "15/11/2025"})
nq_rows = []
for art_no, cl, k, label in [(4, nq4, "1", "Đ4 k1 · \"có tổ chức\""),
                             (4, nq4, "2", "Đ4 k2 · \"chuyên nghiệp\" = từ 05 lần"),
                             (4, nq4, "8", "Đ4 k8 · tái phạm = Điều 53 (+ ví dụ)"),
                             (5, nq5, "2", "Đ5 k2 · vừa định khung vừa tăng nặng")]:
    nid = f"NQ04.{art_no}.k{k}"
    node(nid, "HuongDan", label, f"{k}. " + full_clause(cl[k]), loc=f"NQ 04/2025, Điều {art_no} khoản {k}")
    nq_rows.append({"id": nid, "ind": 0})
clusters.append({"id": "cnq", "header": "VB:NQ04", "rows": nq_rows, "x": 1170, "y": 400, "w": 260})

# Luật XLVPHC (có trong bộ nguồn nhưng ngoài phạm vi giai đoạn 1)
xl_t, xl = parse(article(XL, 7))
node("VB:XLVPHC", "VanBan", "Luật XLVPHC 2012 (ngoài phạm vi GĐ1)",
     "Luật Xử lý vi phạm hành chính 2012. Có trong bộ nguồn nhưng giai đoạn 1 chỉ làm BLHS (câu hỏi mở M7).",
     loc="NGUỒN VĂN BẢN PHÁP LUẬT HÌNH SỰ/4. Luật xử lý vi phạm hành chính 2012.doc", external=True)
node("XLVPHC.7.k1", "Khoan", "Đ7 k1 · thời hạn coi như chưa bị xử phạt",
     xl_t + "\n" + "1. " + full_clause(xl["1"]), loc="Luật XLVPHC 2012, Điều 7 khoản 1", role="DINH_NGHIA",
     cond="""duoc_coi_la_chua_bi_xu_phat(qd, ngay) =
  KHONG tai_pham TRONG thoi_han KE_TU chap_hanh_xong(qd)
  thoi_han = 06 thang (cảnh cáo) | 01 nam (hình thức khác)""")
clusters.append({"id": "cxl", "header": "VB:XLVPHC", "rows": [{"id": "XLVPHC.7.k1", "ind": 0}],
                 "x": 1170, "y": 562, "w": 260})
node("VB:DISAN", "VanBan", "Luật Di sản văn hoá (KHÔNG có trong bộ nguồn)",
     "\"Di vật, cổ vật\" và \"bảo vật quốc gia\" được định nghĩa ở Luật Di sản văn hoá. Văn bản này không có trong bộ nguồn, nên cạnh DINH_NGHIA_TAI trỏ vào một node rỗng: hệ thống phải biết là mình KHÔNG biết.",
     loc="(không có)", external=True, missing=True)
clusters.append({"id": "cds", "header": "VB:DISAN", "rows": [], "x": 1170, "y": 652, "w": 260})

# ---------------------------------------------------------------- khái niệm
KN = [
    ("vi phạm hành chính", ["bị phạt hành chính", "bị công an phạt", "bị lập biên bản"], 90),
    ("án tích", ["tiền án", "có án", "từng bị kết án", "từng đi tù", "mới ra tù"], 142),
    ("xoá án tích", ["được xoá án", "hết án tích", "coi như chưa bị kết án"], 194),
    ("di vật, cổ vật", ["đồ cổ"], 246),
    ("có tổ chức", ["băng nhóm", "có phân công", "có người cầm đầu"], 298),
    ("tính chất chuyên nghiệp", ["trộm nhiều lần", "sống bằng nghề trộm", "lấy tiền trộm làm nguồn sống"], 350),
    ("bảo vật quốc gia", [], 402),
    ("tái phạm nguy hiểm", [], 454),
    ("tái phạm", ["phạm tội lại khi còn án tích"], 506),
    ("loại tội phạm", ["ít nghiêm trọng", "nghiêm trọng", "rất nghiêm trọng", "đặc biệt nghiêm trọng"], 558),
]
for name, alias, y in KN:
    kid = f"KN:{name}"
    node(kid, "KhaiNiem", name,
         "Mục trong từ điển khái niệm.\n\nCách gọi khác (để khớp câu hỏi đời thường): " +
         (", ".join(alias) if alias else "(chưa có)"), loc="từ điển khái niệm (design/02)", alias=alias)
    clusters.append({"id": f"ckn{y}", "header": kid, "rows": [], "x": 640, "y": y, "w": 200})


# ---------------------------------------------------------------- cạnh
def e(s, p, o, note=""):
    assert s in nodes, s
    assert o in nodes, o
    edges.append({"s": s, "p": p, "o": o, "note": note})


# THUOC: sinh từ cấu trúc lồng nhau
for c in clusters:
    parent_k = None
    for r in c["rows"]:
        if c["header"] is None:
            e(r["id"], "THUOC", "VB:BLHS")
            continue
        if r["ind"] == 0:
            e(r["id"], "THUOC", c["header"])
            parent_k = r["id"]
        else:
            e(r["id"], "THUOC", parent_k)
    if c["header"] and nodes[c["header"]]["type"] == "Dieu":
        e(c["header"], "THUOC", "VB:BLHS")

e("BLHS.173", "LA_TOI", "TOI:trộm cắp tài sản")
for k in "1234":
    e("BLHS.173", "CO_KHUNG", f"BLHS.173.k{k}")

for n in [168, 169, 170, 171, 172, 174, 175, 290]:
    e("BLHS.173.k1.b", "DAN_CHIEU", f"BLHS.{n}", "liệt kê tường minh trong điểm b")
e("BLHS.173.k1.b", "DAN_CHIEU", "BLHS.173", "\"tội này\": dẫn chiếu ngầm về chính Điều 173")
for n in [168, 169, 170, 171, 173, 290]:
    e("BLHS.12.k2", "DAN_CHIEU", f"BLHS.{n}", "danh sách tội mà người 14–16 tuổi phải chịu TNHS")
e("BLHS.175", "DAN_CHIEU", "BLHS.173", "khoản 1 Điều 175 liệt kê 173")
e("BLHS.69.k1", "DAN_CHIEU", "BLHS.70", "\"các điều từ Điều 70 đến Điều 73\"")
e("BLHS.69.k1", "DAN_CHIEU", "BLHS.71", "\"các điều từ Điều 70 đến Điều 73\" (72, 73 ngoài subgraph)")
e("NQ04.4.k8", "DAN_CHIEU", "BLHS.53", "\"là những trường hợp phạm tội quy định tại Điều 53\"")

U = "DUNG_KHAI_NIEM"
e("BLHS.173.k1.a", U, "KN:vi phạm hành chính")
e("BLHS.173.k1.b", U, "KN:án tích")
e("BLHS.173.k1.b", U, "KN:xoá án tích")
e("BLHS.173.k1.đ", U, "KN:di vật, cổ vật")
e("BLHS.173.k2.a", U, "KN:có tổ chức")
e("BLHS.173.k2.b", U, "KN:tính chất chuyên nghiệp")
e("BLHS.173.k2.e", U, "KN:bảo vật quốc gia")
e("BLHS.173.k2.g", U, "KN:tái phạm nguy hiểm")
e("BLHS.53.k1", U, "KN:xoá án tích")
e("BLHS.53.k1", U, "KN:loại tội phạm", "\"rất nghiêm trọng, đặc biệt nghiêm trọng\"")
e("BLHS.53.k2.a", U, "KN:loại tội phạm")
e("BLHS.53.k2.b", U, "KN:tái phạm")
e("BLHS.12.k2", U, "KN:loại tội phạm")
e("BLHS.52.k1.a", U, "KN:có tổ chức")
e("BLHS.52.k1.b", U, "KN:tính chất chuyên nghiệp")
e("BLHS.52.k1.h", U, "KN:tái phạm")
e("BLHS.52.k1.h", U, "KN:tái phạm nguy hiểm")
e("BLHS.69.k2", U, "KN:loại tội phạm")
e("BLHS.51.k1.i", U, "KN:loại tội phạm")

D = "DINH_NGHIA_TAI"
e("KN:án tích", D, "BLHS.69.k2", "ai có / không có án tích")
e("KN:xoá án tích", D, "BLHS.69.k1")
e("KN:xoá án tích", D, "BLHS.70.k2")
e("KN:xoá án tích", D, "BLHS.71.k1")
e("KN:vi phạm hành chính", D, "XLVPHC.7.k1", "sang văn bản khác")
e("KN:di vật, cổ vật", D, "VB:DISAN", "văn bản không có trong bộ nguồn")
e("KN:bảo vật quốc gia", D, "VB:DISAN", "văn bản không có trong bộ nguồn")
e("KN:có tổ chức", D, "BLHS.17.k2")
e("KN:tính chất chuyên nghiệp", D, "NQ04.4.k2", "BLHS không định nghĩa; chỉ NQ 04/2025 định nghĩa")
e("KN:tái phạm", D, "BLHS.53.k1")
e("KN:tái phạm nguy hiểm", D, "BLHS.53.k2")
e("KN:loại tội phạm", D, "BLHS.9.k1")

H = "HUONG_DAN"
e("NQ04.4.k1", H, "BLHS.52.k1.a")
e("NQ04.4.k2", H, "BLHS.52.k1.b")
e("NQ04.4.k8", H, "BLHS.52.k1.h")
e("NQ04.5.k2", H, "BLHS.52.k2")

L = "LOAI_TRU"
e("BLHS.52.k2", L, "BLHS.52.k1", "tình tiết đã là dấu hiệu định tội/định khung thì không tính tăng nặng")
e("BLHS.51.k3", L, "BLHS.51.k1", "tình tiết đã là dấu hiệu định tội/định khung thì không tính giảm nhẹ")
e("BLHS.71.k1", L, "BLHS.70.k1", "hai phạm vi không giao nhau: Chương XIII, XXVI → Điều 71; còn lại → Điều 70")

for k, p in [("1", "a"), ("2", "b"), ("3", "c"), ("4", "d")]:
    e(f"BLHS.173.k{k}", "SUY_RA", f"BLHS.9.k1.{p}", "code tính từ mức cao nhất của khung; lưu sẵn được")

PREDS = {
    "THUOC": {"color": "#9ca3af", "how": "parser (cấu trúc điều/khoản/điểm)", "on": False,
              "desc": "Phân cấp. Đã thể hiện bằng cách lồng khung nên mặc định ẩn."},
    "LA_TOI": {"color": "#a16207", "how": "parser (tiêu đề \"Tội …\")", "on": True, "desc": "Điều mô tả tội."},
    "CO_KHUNG": {"color": "#2563eb", "how": "parser + quy tắc (khoản có \"bị phạt\")", "on": True,
                 "desc": "Tội → các khung hình phạt."},
    "DAN_CHIEU": {"color": "#ea580c", "how": "regex số điều (tường minh)", "on": True,
                  "desc": "Văn bản ghi thẳng số điều."},
    "DUNG_KHAI_NIEM": {"color": "#16a34a", "how": "từ điển khái niệm + LLM đề xuất, người duyệt", "on": True,
                       "desc": "Khoản dùng một thuật ngữ được định nghĩa nơi khác."},
    "DINH_NGHIA_TAI": {"color": "#7c3aed", "how": "người duyệt (trong từ điển)", "on": True,
                       "desc": "Khái niệm → nơi định nghĩa."},
    "HUONG_DAN": {"color": "#0891b2", "how": "regex \"quy định tại điểm … khoản … Điều …\"", "on": True,
                  "desc": "Văn bản hướng dẫn → khoản/điểm nó hướng dẫn."},
    "LOAI_TRU": {"color": "#dc2626", "how": "người duyệt", "on": True,
                 "desc": "ĐỀ XUẤT MỚI: quy định này chặn/loại quy định kia."},
    "SUY_RA": {"color": "#db2777", "how": "code tính", "on": True,
               "desc": "ĐỀ XUẤT MỚI: quan hệ do code tính ra (ví dụ loại tội từ mức cao nhất của khung)."},
}

# ---------------------------------------------------------------- kịch bản
FACTS = """nguoi:
  tuoi: 25
hanh_vi_moi:
  loai: trom_cap            # "lấy trộm"
  ngay: 2024-10-10
  tai_san: dien_thoai
  gia_tri: 1.500.000
  loi: co_y
  dong_pham: khong
ban_an_cu:
  toi: BLHS.173             # trộm cắp tài sản
  khoan: 1
  hinh_phat_chinh: tu 1 nam
  ngay_chap_hanh_xong: 2023-03-15
  hp_bo_sung: khong
  quyet_dinh_khac: da_xong  # đã nộp án phí
chua_biet:
  - thanh_khan_khai_bao
  - boi_thuong
  - anh_huong_ANTT"""

QUESTION = ("Tháng 5/2022 anh A (25 tuổi) bị Tòa xử 01 năm tù về tội trộm cắp tài sản theo khoản 1 "
            "Điều 173. A chấp hành xong án tù ngày 15/3/2023, không có hình phạt bổ sung, đã nộp án phí. "
            "Ngày 10/10/2024 A lấy trộm một chiếc điện thoại trị giá 1.500.000 đồng. "
            "A có phạm tội không? Bị xử theo khung nào? Có bị coi là tái phạm không?")


def st(**kw):
    return kw


STEPS = [
    st(t="0 · Câu hỏi → sự kiện (LLM)",
       who="LLM",
       body="LLM chỉ làm một việc: đọc câu hỏi và điền <b>bảng sự kiện</b> theo khuôn có sẵn. "
            "Nó chưa kết luận gì. Những gì câu hỏi không nói thì ghi vào <code>chua_biet</code>, không được đoán.",
       facts=True, focus=[], edges=[], status={}),
    st(t="1 · Tìm tội danh",
       who="đồ thị",
       body="\"lấy trộm\" khớp cách gọi của node tội → cạnh <code>LA_TOI</code> dẫn về <b>Điều 173</b>.",
       focus=["TOI:trộm cắp tài sản", "BLHS.173"],
       edges=[["BLHS.173", "LA_TOI", "TOI:trộm cắp tài sản"]],
       status={"TOI:trộm cắp tài sản": "ok", "BLHS.173": "ok"}),
    st(t="2 · Khoản 1, nhánh thứ nhất",
       who="code",
       body="<code>CO_KHUNG</code> cho ra 4 khung; bắt đầu từ khoản 1.<br>"
            "Nhánh 1: 1.500.000 ∈ [2.000.000; 50.000.000)? → <b>sai</b>.<br>"
            "Nhánh 2: dưới 2.000.000 <b>và</b> thuộc một trong các điểm a–đ → phải xét từng điểm.",
       focus=["BLHS.173", "BLHS.173.k1"],
       edges=[["BLHS.173", "CO_KHUNG", "BLHS.173.k1"]],
       status={"BLHS.173.k1": "unk"}),
    st(t="3 · Lọc các điểm a–đ",
       who="code",
       body="a) không có quyết định xử phạt VPHC trong sự kiện → <b>sai</b>.<br>"
            "c), d) là điều kiện định tính, câu hỏi không nêu → <b>chưa biết</b> (không đoán).<br>"
            "đ) điện thoại không phải di vật, cổ vật → <b>sai</b>.<br>"
            "b) có bản án cũ → <b>đang xét</b>.",
       focus=["BLHS.173.k1", "BLHS.173.k1.a", "BLHS.173.k1.b", "BLHS.173.k1.c", "BLHS.173.k1.d", "BLHS.173.k1.đ"],
       edges=[],
       status={"BLHS.173.k1.a": "no", "BLHS.173.k1.c": "unk", "BLHS.173.k1.d": "unk",
               "BLHS.173.k1.đ": "no", "BLHS.173.k1.b": "unk"}),
    st(t="4 · Điểm b, vế 1: tội cũ có trong danh sách?",
       who="đồ thị + code",
       body="Điểm b dẫn chiếu tường minh 8 điều <b>và</b> \"tội này\" (dẫn chiếu ngầm về 173). "
            "Bản án cũ là Điều 173 → khớp cạnh <code>DAN_CHIEU</code> tự trỏ về 173 → <b>đúng</b>.",
       focus=["BLHS.173.k1.b", "BLHS.173", "BLHS.168", "BLHS.169", "BLHS.170", "BLHS.171", "BLHS.172",
              "BLHS.174", "BLHS.175", "BLHS.290"],
       edges=[["BLHS.173.k1.b", "DAN_CHIEU", f"BLHS.{n}"] for n in [173, 168, 169, 170, 171, 172, 174, 175, 290]],
       status={}),
    st(t="5 · Điểm b, vế 2: \"chưa được xoá án tích\" → sang Điều 69",
       who="đồ thị",
       body="Văn bản không ghi số điều nào. Đồ thị đi theo <b>khái niệm</b>: "
            "<code>DUNG_KHAI_NIEM</code> → \"án tích\", \"xoá án tích\" → <code>DINH_NGHIA_TAI</code> → Điều 69.<br>"
            "69 k2: án cũ do <b>cố ý</b> → A <b>có</b> án tích.<br>"
            "69 k1: xoá án tích theo Điều 70–73 → cạnh <code>DAN_CHIEU</code> sang 70 và 71.",
       focus=["BLHS.173.k1.b", "KN:án tích", "KN:xoá án tích", "BLHS.69.k1", "BLHS.69.k2", "BLHS.70", "BLHS.71"],
       edges=[["BLHS.173.k1.b", "DUNG_KHAI_NIEM", "KN:án tích"], ["BLHS.173.k1.b", "DUNG_KHAI_NIEM", "KN:xoá án tích"],
              ["KN:án tích", "DINH_NGHIA_TAI", "BLHS.69.k2"], ["KN:xoá án tích", "DINH_NGHIA_TAI", "BLHS.69.k1"],
              ["BLHS.69.k1", "DAN_CHIEU", "BLHS.70"], ["BLHS.69.k1", "DAN_CHIEU", "BLHS.71"]],
       status={"BLHS.69.k2": "ok", "KN:án tích": "ok"}),
    st(t="6 · Điều 70 hay Điều 71?",
       who="code",
       body="Điều 173 thuộc <b>Chương XVI</b>, không phải Chương XIII hay XXVI → "
            "70 k1 <b>đúng</b>, 71 k1 <b>loại</b> (cạnh <code>LOAI_TRU</code>). "
            "Tức là án tích của A <b>tự động</b> xoá khi đủ thời hạn, không cần Tòa quyết định.",
       focus=["BLHS.70.k1", "BLHS.71.k1"],
       edges=[["BLHS.71.k1", "LOAI_TRU", "BLHS.70.k1"]],
       status={"BLHS.70.k1": "ok", "BLHS.71.k1": "no"}),
    st(t="7 · Tính thời hạn xoá án tích",
       who="code",
       body="70 k2 điểm b: tù <b>01 năm</b> (≤ 05 năm) → thời hạn <b>02 năm</b>.<br>"
            "Mốc: 15/03/2023 + 2 năm = <b>15/03/2025</b>.<br>"
            "Hành vi mới 10/10/2024 &lt; 15/03/2025 → A <b>chưa được xoá án tích</b>.<br>"
            "⇒ điểm b <b>đúng</b> ⇒ khoản 1 <b>đúng</b>: A phạm tội trộm cắp tài sản dù chỉ lấy 1,5 triệu.",
       focus=["KN:xoá án tích", "BLHS.70.k2", "BLHS.70.k2.b", "BLHS.173.k1.b", "BLHS.173.k1"],
       edges=[["KN:xoá án tích", "DINH_NGHIA_TAI", "BLHS.70.k2"]],
       status={"BLHS.70.k2": "ok", "BLHS.70.k2.b": "ok",
               "BLHS.173.k1.b": "ok", "BLHS.173.k1": "ok"}),
    st(t="8 · Phần chung: loại tội và tuổi",
       who="code",
       body="Những điều này <b>không có cạnh nào</b> từ Điều 173 đi tới; chúng là \"áp dụng chung\", bộ quy tắc luôn xét.<br>"
            "Loại tội: khoản 1 có mức cao nhất 03 năm → <code>SUY_RA</code> → <b>ít nghiêm trọng</b> (9 k1 a).<br>"
            "Tuổi: 25 ≥ 16 → 12 k1 <b>đúng</b>, không cần xét 12 k2.",
       focus=["BLHS.173.k1", "BLHS.9.k1.a", "BLHS.12.k1", "BLHS.12.k2"],
       edges=[["BLHS.173.k1", "SUY_RA", "BLHS.9.k1.a"]],
       status={"BLHS.9.k1.a": "ok", "BLHS.12.k1": "ok", "BLHS.12.k2": "no"}),
    st(t="9 · Có rơi vào khung nặng hơn không?",
       who="đồ thị + code",
       body="k2 c, k3, k4: giá trị 1,5 triệu → <b>sai</b>. k2 a: làm một mình → <b>sai</b>.<br>"
            "k2 b \"chuyên nghiệp\": BLHS không định nghĩa; đi theo khái niệm tới <b>NQ 04/2025 Đ4 k2</b>: cần từ 05 lần → <b>sai</b>.<br>"
            "k2 g \"tái phạm nguy hiểm\" → Điều 53 k2:<br>"
            "&nbsp;· a) án cũ ở 173 k1 → <code>SUY_RA</code> ít nghiêm trọng, không phải RNT/ĐBNT → <b>sai</b>;<br>"
            "&nbsp;· b) A chưa từng tái phạm trước đó → <b>sai</b>.<br>"
            "⇒ Khung áp dụng: <b>khoản 1</b>.",
       focus=["BLHS.173.k2", "BLHS.173.k2.a", "BLHS.173.k2.b", "BLHS.173.k2.c", "BLHS.173.k2.g",
              "BLHS.173.k3", "BLHS.173.k4", "KN:tính chất chuyên nghiệp", "NQ04.4.k2",
              "KN:tái phạm nguy hiểm", "BLHS.53.k2", "BLHS.53.k2.a", "BLHS.53.k2.b", "KN:loại tội phạm", "BLHS.9.k1.a"],
       edges=[["BLHS.173.k2.b", "DUNG_KHAI_NIEM", "KN:tính chất chuyên nghiệp"],
              ["KN:tính chất chuyên nghiệp", "DINH_NGHIA_TAI", "NQ04.4.k2"],
              ["BLHS.173.k2.g", "DUNG_KHAI_NIEM", "KN:tái phạm nguy hiểm"],
              ["KN:tái phạm nguy hiểm", "DINH_NGHIA_TAI", "BLHS.53.k2"],
              ["BLHS.53.k2.a", "DUNG_KHAI_NIEM", "KN:loại tội phạm"],
              ["BLHS.173.k1", "SUY_RA", "BLHS.9.k1.a"]],
       status={"BLHS.173.k2": "no", "BLHS.173.k2.a": "no", "BLHS.173.k2.b": "no", "BLHS.173.k2.c": "no",
               "BLHS.173.k2.g": "no", "BLHS.53.k2": "no", "BLHS.53.k2.a": "no", "BLHS.53.k2.b": "no",
               "BLHS.173.k3": "no", "BLHS.173.k4": "no"}),
    st(t="10 · Tái phạm: có, nhưng KHÔNG được tính tăng nặng",
       who="code (cần luật sư xác nhận)",
       body="53 k1: đã bị kết án, chưa xoá án tích, lại phạm tội <b>cố ý</b> → về khái niệm, A <b>là tái phạm</b>.<br>"
            "Bình thường 52 k1 h sẽ tính đây là tình tiết tăng nặng. Nhưng 52 k2 (<code>LOAI_TRU</code>) chặn lại: "
            "chính việc \"đã bị kết án, chưa được xoá án tích\" <b>đã được dùng làm dấu hiệu định tội</b> ở 173 k1 b, "
            "nên không được tính thêm lần nữa.<br>"
            "<span class='cmp'>So sánh với ví dụ trong <b>NQ 04/2025 Đ4 k8</b>: trộm xe máy <b>20 triệu</b>. "
            "Ở đó tội được định bằng <i>giá trị</i>, không cần tới án tích, nên tái phạm <b>vẫn</b> là tăng nặng.</span><br>"
            "<i>Kết luận này suy từ câu chữ 52 k2; nên được luật sư xác nhận trước khi đưa vào bộ quy tắc.</i>",
       focus=["BLHS.53.k1", "KN:tái phạm", "BLHS.52.k1.h", "BLHS.52.k2", "BLHS.52.k1", "NQ04.4.k8", "BLHS.173.k1.b"],
       edges=[["KN:tái phạm", "DINH_NGHIA_TAI", "BLHS.53.k1"], ["BLHS.52.k1.h", "DUNG_KHAI_NIEM", "KN:tái phạm"],
              ["BLHS.52.k2", "LOAI_TRU", "BLHS.52.k1"], ["NQ04.4.k8", "HUONG_DAN", "BLHS.52.k1.h"],
              ["NQ04.4.k8", "DAN_CHIEU", "BLHS.53"]],
       status={"BLHS.53.k1": "ok", "KN:tái phạm": "ok", "BLHS.52.k2": "ok", "BLHS.52.k1.h": "no"}),
    st(t="11 · Giảm nhẹ và án treo: chỗ code phải dừng lại",
       who="code → báo thiếu",
       body="51 k1 i \"lần đầu\": A đã có án tích → <b>sai</b>.<br>"
            "51 k1 s \"thành khẩn khai báo\": nằm trong <code>chua_biet</code> → <b>hỏi lại</b>, không đoán.<br>"
            "65 k1 án treo: điều kiện tính được (mức tù ≤ 03 năm) <b>có thể</b> thoả, nhưng phần nhân thân là định tính và do Tòa quyết. "
            "Bộ nguồn chưa có văn bản hướng dẫn án treo → hệ thống phải <b>nói rõ là thiếu nguồn</b>.",
       focus=["BLHS.51.k1.i", "BLHS.51.k1.s", "BLHS.65.k1"],
       edges=[["BLHS.51.k1.i", "DUNG_KHAI_NIEM", "KN:loại tội phạm"]],
       status={"BLHS.51.k1.i": "no", "BLHS.51.k1.s": "unk", "BLHS.65.k1": "unk"}),
    st(t="12 · Câu trả lời (LLM viết từ kết quả của code)",
       who="LLM",
       body="<div class='answer'><b>Kết luận.</b> A phạm <b>tội trộm cắp tài sản</b> theo <b>điểm b khoản 1 Điều 173 BLHS</b>, "
            "khung phạt cải tạo không giam giữ đến 03 năm hoặc phạt tù từ 06 tháng đến 03 năm; có thể bị phạt tiền bổ sung 5–50 triệu (k5).<br><br>"
            "<b>Vì sao.</b> Tài sản dưới 2 triệu nhưng A đã bị kết án về chính tội này và <b>chưa được xoá án tích</b>: "
            "án 01 năm tù chỉ được xoá tự động sau 02 năm kể từ 15/3/2023 (Điều 70 k2 b), tức 15/3/2025, mà A phạm tội mới ngày 10/10/2024.<br><br>"
            "<b>Tái phạm.</b> Về khái niệm A là tái phạm (Điều 53 k1), nhưng không bị tính thêm là tình tiết tăng nặng (Điều 52 k2), vì án tích đã là dấu hiệu định tội. "
            "Không phải tái phạm nguy hiểm, vì án cũ là tội ít nghiêm trọng.<br><br>"
            "<b>Còn thiếu.</b> Có thành khẩn khai báo, bồi thường không (giảm nhẹ, Điều 51)? Án treo (Điều 65) do Tòa cân nhắc; bộ nguồn chưa có văn bản hướng dẫn.</div>"
            "<div class='who3'><b>Ai làm gì:</b> đồ thị tìm ra 14 node liên quan qua 4 loại cạnh; code tính 9 điều kiện và 1 phép cộng ngày; "
            "LLM chỉ đọc câu hỏi (bước 0) và viết đoạn này (bước 12).</div>",
       focus=["BLHS.173.k1", "BLHS.173.k1.b", "BLHS.70.k2.b", "BLHS.53.k1", "BLHS.52.k2", "BLHS.173.k5", "BLHS.51.k1.s", "BLHS.65.k1"],
       edges=[], status={"BLHS.173.k5": "ok"}),
]

for s in STEPS:
    for x in s["focus"] + list(s["status"]):
        assert x in nodes, x
    for a, p, b in s["edges"]:
        assert any(ed["s"] == a and ed["p"] == p and ed["o"] == b for ed in edges), (a, p, b)

DATA = {"nodes": nodes, "clusters": clusters, "edges": edges, "preds": PREDS,
        "steps": STEPS, "facts": FACTS, "question": QUESTION}
html = open(TPL, encoding="utf-8").read().replace("/*__DATA__*/null", json.dumps(DATA, ensure_ascii=False))
open(OUT, "w", encoding="utf-8").write(html)
print(f"nodes={len(nodes)} edges={len(edges)} clusters={len(clusters)} steps={len(STEPS)} -> {OUT}")
