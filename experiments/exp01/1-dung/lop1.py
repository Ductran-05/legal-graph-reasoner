"""Lớp 1: parser cấu trúc văn bản (VanBan, Dieu, Khoan, Diem, HuongDan, Toi).

Chỉ dùng thư viện chuẩn. Đọc experiments/exp01/src/*.txt.
Nguyên văn giữ đúng từng chữ, chỉ bỏ số chú thích [n] và câu chú thích sửa đổi chèn vào dòng.
"""
import os
import re
import unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.normpath(os.path.join(HERE, "..", "src"))

# ---------------------------------------------------------------- phạm vi
# Lấy từ experiments/exp01/pham-vi.md (chốt 2026-12-15).
PHAM_VI = {
    "BLHS": (list(range(8, 20)) + list(range(50, 59)) + [65] + list(range(69, 74))
             + [90, 91, 101, 102, 103]
             + [134, 135, 136, 141, 142, 144, 145, 146]
             + list(range(168, 181))
             + [248, 249, 250, 251, 252, 255, 256, 321, 322]),
    "BLTTHS": [155],
    "NQ04": "ALL",
}

VAN_BAN = {
    "BLHS": {
        "file": "blhs.txt",
        "ten": "Bộ luật Hình sự",
        "so_hieu": "100/2015/QH13",
        "ban_hop_nhat": "135/VBHN-VPQH ngày 05/9/2025",
        "loai": "Bộ luật",
        "hieu_luc": "2018-01-01",
        "ten_ngan": "BLHS",
    },
    "BLTTHS": {
        "file": "blttths.txt",
        "ten": "Bộ luật Tố tụng hình sự",
        "so_hieu": "101/2015/QH13",
        "ban_hop_nhat": "172/2026/VBHN-LQ-VPQH ngày 01/10/2026",
        "loai": "Bộ luật",
        "hieu_luc": "2016-07-01",
        "ten_ngan": "BLTTHS",
    },
    "NQ04": {
        "file": "nq04.txt",
        "ten": "Nghị quyết 04/2025/NQ-HĐTP hướng dẫn áp dụng tình tiết giảm nhẹ, tăng nặng (Điều 51, 52 BLHS)",
        "so_hieu": "04/2025/NQ-HĐTP",
        "loai": "Nghị quyết HĐTP",
        "ngay_ban_hanh": "2025-09-30",
        "hieu_luc": "2025-11-15",
        "ten_ngan": "NQ 04/2025/NQ-HĐTP",
    },
}

FOOT = re.compile(r"\[(\d+)\]")
# Câu chú thích sửa đổi chèn vào dòng (không có số [n]).
INLINE_NOTE = re.compile(
    r"\s*(?:Điều|Khoản|Điểm|Chương|Mục|Cụm từ)[^.;]{0,200}? (?:này )?được (?:sửa đổi, bổ sung|bổ sung|bãi bỏ|thay thế)"
    r"[^\n]*?có hiệu lực kể từ ngày \d{1,2} tháng \d{1,2} năm \d{4}\.?")
DATE_RE = re.compile(r"có hiệu lực kể từ ngày (\d{1,2}) tháng (\d{1,2}) năm (\d{4})")
LAW_RE = re.compile(r"Luật (?:[^,]*? )?số (\d+/\d{4}/QH\d+)")
KHOAN_RE = re.compile(r"^(\d+)\.\s*(.*)$")
DIEM_RE = re.compile(r"^([a-zđ])\)\s*(.*)$")
DIEU_RE = re.compile(r"^Điều (\d+[a-z]?)\.\s*(.*)$")
HEAD_RE = re.compile(r"^(Chương [IVXLC]+|Mục \d+|Phần thứ)")
INLINE_POINT = re.compile(r"; ([a-zđ])\) (?=\S)")

ROMAN = {"I": 1, "V": 5, "X": 10, "L": 50, "C": 100}


def roman(s):
    tot = 0
    for i, ch in enumerate(s):
        v = ROMAN[ch]
        if i + 1 < len(s) and ROMAN[s[i + 1]] > v:
            tot -= v
        else:
            tot += v
    return tot


def nfc(s):
    return unicodedata.normalize("NFC", s)


def date_of(text):
    m = DATE_RE.search(text)
    if not m:
        return None
    return "%04d-%02d-%02d" % (int(m.group(3)), int(m.group(2)), int(m.group(1)))


def load_lines(code):
    with open(os.path.join(SRC, VAN_BAN[code]["file"]), encoding="utf-8") as f:
        return nfc(f.read()).split("\n")


def split_footnotes(lines):
    """Tách phần thân và phần chú thích cuối văn bản. Trả về (body, {n: text})."""
    start = None
    for i, l in enumerate(lines):
        if l.startswith("[1] "):
            start = i
            break
    if start is None:
        return lines, {}
    notes = {}
    cur = None
    for l in lines[start:]:
        m = re.match(r"^\[(\d+)\]\s*(.*)$", l)
        if m:
            cur = int(m.group(1))
            if cur in notes:  # trùng số: giữ bản đầu, ghép thêm
                notes[cur] += "\n" + m.group(2)
            else:
                notes[cur] = m.group(2)
        elif cur is not None and l.strip():
            notes[cur] += "\n" + l
    return lines[:start], notes


def sua_doi_item(text, ref=None):
    item = {"ghi_chu": text.strip()}
    if ref is not None:
        item["chu_thich_so"] = ref
    d = date_of(text)
    if d:
        item["hieu_luc"] = d
    m = LAW_RE.search(text)
    if m:
        item["luat"] = m.group(1)
    if "bãi bỏ" in text:
        item["loai"] = "bai_bo"
    elif "thay thế" in text:
        item["loai"] = "thay_the"
    else:
        item["loai"] = "sua_doi_bo_sung"
    return item


def clean(line, notes):
    """Bỏ [n] và câu chú thích chèn vào dòng. Trả về (text, [sua_doi])."""
    sd = []
    for m in FOOT.finditer(line):
        n = int(m.group(1))
        sd.append(sua_doi_item(notes.get(n, ""), n))
    text = FOOT.sub("", line)
    for m in INLINE_NOTE.finditer(text):
        sd.append(sua_doi_item(m.group(0)))
    text = INLINE_NOTE.sub("", text)
    return text.rstrip(), sd


def index_articles(body):
    """{số điều: (dòng bắt đầu, tiêu đề, chương số, chương tên)} cho toàn văn bản."""
    out = {}
    chap = (None, None)
    for i, l in enumerate(body):
        m = re.match(r"^Chương ([IVXLC]+)", l)
        if m:
            title = body[i + 1] if i + 1 < len(body) else ""
            chap = (m.group(1), title.strip())
            continue
        m = DIEU_RE.match(l)
        if m and m.group(1) not in out:
            out[m.group(1)] = (i, m.group(2), chap[0], chap[1])
    return out


def article_lines(body, start):
    seg = [body[start]]
    for l in body[start + 1:]:
        if DIEU_RE.match(l) or HEAD_RE.match(l):
            break
        if l.strip() == "" or l.strip().startswith("Nơi nhận") or l.strip().startswith("TM."):
            # dòng trống / phần ký cuối văn bản
            if l.strip() == "":
                continue
            break
        seg.append(l)
    return seg


def split_inline_points(text):
    """'c) ...; d) ...; đ) ...' trên một dòng → nhiều dòng điểm. Chỉ tách khi sau 'x) ' là chữ hoa."""
    parts = []
    last = 0
    for m in INLINE_POINT.finditer(text):
        nxt = text[m.end():m.end() + 1]
        if nxt and nxt.isupper():
            parts.append(text[last:m.start() + 1])  # giữ dấu ';'
            last = m.start() + 2
    parts.append(text[last:])
    return parts


def vi_tri(code, dieu, khoan=None, diem=None, doan=None):
    s = "%s, Điều %s" % (VAN_BAN[code]["ten_ngan"], dieu)
    if khoan is not None:
        s += ", khoản %s" % khoan
    if doan is not None:
        s += ", đoạn %s" % doan
    if diem is not None:
        s += ", điểm %s" % diem
    return s


def parse_article(code, num, lines, notes, chuong):
    head, sd_head = clean(lines[0], notes)
    m = DIEU_RE.match(head)
    title = m.group(2).strip()
    did = "%s.%s" % (code, num)
    dieu = {
        "id": did, "loai": "Dieu", "van_ban": code, "so": num, "tieu_de": title,
        "chuong": chuong[0], "ten_chuong": chuong[1],
        "vi_tri": vi_tri(code, num), "sua_doi": sd_head, "dan_nhap": [],
    }
    units = []  # khoản/đoạn
    cur_k = None
    cur_d = None
    para_no = 0
    raw = []
    for l in lines[1:]:
        t, sd = clean(l, notes)
        if not t.strip():
            continue
        for piece in split_inline_points(t):
            raw.append((piece, sd))
            sd = []
    full = [head]
    for t, sd in raw:
        full.append(t)
        mk = KHOAN_RE.match(t)
        md = DIEM_RE.match(t)
        if mk and not md:
            cur_k = {
                "id": "%s.k%s" % (did, mk.group(1)), "loai": "Khoan", "so": int(mk.group(1)),
                "nguyen_van": mk.group(2).strip(), "sua_doi": sd, "doan_tiep": [], "vi_du": [],
                "diem": [], "vi_tri": vi_tri(code, num, mk.group(1)),
            }
            units.append(cur_k)
            cur_d = None
        elif md and cur_k is not None:
            cur_d = {
                "id": "%s.%s" % (cur_k["id"], md.group(1)), "loai": "Diem", "ky_hieu": md.group(1),
                "nguyen_van": md.group(2).strip(), "sua_doi": sd,
                "vi_tri": vi_tri(code, num, cur_k["so"], md.group(1)),
            }
            if "(được bãi bỏ)" in md.group(2):
                cur_d["bai_bo"] = True
            cur_k["diem"].append(cur_d)
        else:
            text = t.strip()
            if cur_k is None:
                # đoạn không đánh số trước mọi khoản
                dieu["dan_nhap"].append({"text": text, "sua_doi": sd})
            else:
                if text.startswith("Ví dụ"):
                    cur_k["vi_du"].append(text)
                else:
                    cur_k["doan_tiep"].append(text)
                cur_k["sua_doi"].extend(sd)
    if not units:
        # Điều không đánh số khoản: mỗi đoạn thành một node đoạn (id .pN)
        for i, p in enumerate(dieu["dan_nhap"], 1):
            units.append({
                "id": "%s.p%d" % (did, i), "loai": "Khoan", "so": 0, "doan": i,
                "khong_danh_so": True, "nguyen_van": p["text"], "sua_doi": p["sua_doi"],
                "doan_tiep": [], "vi_du": [], "diem": [], "vi_tri": vi_tri(code, num, doan=i),
            })
        dieu["dan_nhap"] = []
    else:
        dieu["dan_nhap"] = [p["text"] for p in dieu["dan_nhap"]]
    dieu["toan_van"] = "\n".join(full)
    dieu["khoan"] = units
    return dieu


def parse_all():
    """Trả về (danh sách Dieu đã parse, chỉ mục chương mọi điều BLHS, ghi chú bãi bỏ)."""
    result = []
    chap_index = {}
    missing = {}
    for code, scope in PHAM_VI.items():
        lines = load_lines(code)
        body, notes = split_footnotes(lines)
        idx = index_articles(body)
        if code == "BLHS":
            for k, v in idx.items():
                chap_index[k] = {"tieu_de": FOOT.sub("", v[1]).strip(), "chuong": v[2],
                                 "chuong_so": roman(v[2]) if v[2] else None}
        nums = list(idx.keys()) if scope == "ALL" else [str(n) for n in scope]
        for n in nums:
            if n not in idx:
                missing[(code, n)] = notes
                continue
            start, _t, ch, chname = idx[n]
            seg = article_lines(body, start)
            result.append(parse_article(code, n, seg, notes, (ch, chname)))
        if code == "BLHS":
            # chú thích về Chương XII (bãi bỏ) để ghi lý do thiếu điều
            for k, v in notes.items():
                if v.startswith("Chương này được bãi bỏ") and "59/2024/QH15" in v:
                    for key in list(missing):
                        if key[0] == "BLHS":
                            missing[key] = v
    return result, chap_index, missing


if __name__ == "__main__":
    arts, ci, miss = parse_all()
    for a in arts:
        print(a["id"], len(a["khoan"]), sum(len(k["diem"]) for k in a["khoan"]), a["tieu_de"][:60])
    print("thiếu:", [(k, (v if isinstance(v, str) else "")[:80]) for k, v in miss.items()])


# ---------------------------------------------------------------- dẫn chiếu
LETTERS = ["a", "b", "c", "d", "đ", "e", "g", "h", "i", "k", "l", "m", "n", "o", "p", "q",
           "r", "s", "t", "u", "v", "x", "y"]
_SEP = r"(?:,| và| hoặc)"
REF_RE = re.compile(
    r"(?P<diem>(?:các )?điểm (?:từ điểm (?P<d1>[a-zđ]) đến điểm (?P<d2>[a-zđ])|[a-zđ](?!\w)(?:" + _SEP +
    r" (?:điểm )?[a-zđ](?!\w))*) )?"
    r"(?P<khoan>(?:các )?khoản \d+(?:" + _SEP + r" (?:khoản )?\d+)* )?"
    r"(?P<dieu>các điều từ Điều (?P<r1>\d+) đến Điều (?P<r2>\d+)"
    r"|các điều \d+[a-z]?(?:" + _SEP + r" \d+[a-z]?)*"
    r"|Điều \d+[a-z]?|Điều này|khoản này)")


def _letters(s):
    return re.findall(r"(?<!\w)([a-zđ])(?!\w)", s.replace("điểm", " "))


def refs(text, code, dieu, khoan=None):
    """Tìm dẫn chiếu số điều/khoản/điểm trong một đoạn. Trả về list dict:
    {van_ban, dieu, khoan, diem, cum}. van_ban=None nghĩa là văn bản ngoài bộ nguồn."""
    out = []
    for m in REF_RE.finditer(text):
        dpart = m.group("dieu")
        # văn bản đích: cụm chỉ văn bản đầu tiên phía sau, trong cùng mệnh đề
        tail = re.split(r"[.;:”“\"(]", text[m.end():], maxsplit=1)[0]
        vb = code
        mm = re.search(r"Bộ luật Hình sự|Bộ luật này|Nghị quyết này|Pháp lệnh|Luật [A-ZĐ]|Luật số|Nghị định|Thông tư", tail)
        if mm:
            w = mm.group(0)
            if w == "Bộ luật Hình sự":
                vb = "BLHS"
            elif w == "Nghị quyết này":
                vb = "NQ04"
            elif w == "Bộ luật này":
                vb = code
            else:
                vb = None
        if dpart == "Điều này":
            dieus = [dieu]
            vb = code
        elif dpart == "khoản này":
            dieus = [dieu]
            vb = code
        elif m.group("r1"):
            dieus = [str(i) for i in range(int(m.group("r1")), int(m.group("r2")) + 1)]
        else:
            dieus = re.findall(r"\d+[a-z]?", dpart)
        if dpart == "khoản này":
            khoans = [khoan] if khoan is not None else [None]
        elif m.group("khoan"):
            khoans = [int(x) for x in re.findall(r"\d+", m.group("khoan"))]
        else:
            khoans = [None]
        diems = [None]
        if m.group("diem"):
            if m.group("d1"):
                i1, i2 = LETTERS.index(m.group("d1")), LETTERS.index(m.group("d2"))
                diems = LETTERS[i1:i2 + 1]
            else:
                diems = _letters(m.group("diem"))
        for d in dieus:
            for k in khoans:
                for p in diems:
                    out.append({"van_ban": vb, "dieu": d, "khoan": k, "diem": p,
                                "cum": m.group(0)})
    return out


def ref_id(r):
    s = "%s.%s" % (r["van_ban"], r["dieu"])
    if r["khoan"] is not None:
        s += ".k%s" % r["khoan"]
        if r["diem"] is not None:
            s += ".%s" % r["diem"]
    return s
