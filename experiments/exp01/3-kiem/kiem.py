"""Bước 3: kiểm trích dẫn trong câu trả lời so với VĂN BẢN GỐC (src/), không so với đồ thị.

Chạy: python3 -I kiem.py <thư mục exp01>
Đọc 2-truy-van/tra-loi.json:
  [{"ma": "Q01", "khang_dinh": [{"noi_dung": "...", "loai": "phap_ly|su_kien|nhan_dinh",
                                 "trich_dan": [{"vi_tri": "BLHS, Điều 70, khoản 2, điểm b", "nguyen_van": "..."}]}]}]
Với mỗi trích dẫn: tách văn bản + số điều từ vi_tri, lấy toàn văn điều đó trong src, kiểm nguyen_van có nằm trong đó không
(chuẩn hoá NFC, gộp khoảng trắng, bỏ số chú thích [n], bỏ "…" ở đầu/cuối và tách theo "…" ở giữa).
Khẳng định pháp lý không có trích dẫn hợp lệ ⇒ "không căn cứ" (xem như bịa).
"""
import json
import re
import sys
import unicodedata

D = sys.argv[1]
SRC = {"BLHS": "blhs.txt", "BLTTHS": "blttths.txt", "NQ04": "nq04.txt"}


def norm(s):
    s = unicodedata.normalize("NFC", s)
    s = re.sub(r"\[\d+\]", "", s)
    s = s.replace(" ", " ").replace("\xa0", " ")
    s = re.sub(r"[“”‘’\"']", "\"", s)
    return re.sub(r"\s+", " ", s).strip().lower()


TEXT = {k: unicodedata.normalize("NFC", open(f"{D}/src/{v}", encoding="utf-8").read()) for k, v in SRC.items()}


def article(doc, n):
    t = "\n" + TEXT[doc]
    ms = list(re.finditer(r"\nĐiều %s\.\s" % n, t))
    if not ms:
        return None
    # BLHS có thể có "Điều n." ở phần luật sửa đổi cuối file: lấy lần xuất hiện đầu (nội dung hợp nhất)
    s = ms[0].start() + 1
    e = re.search(r"\n(Điều \d+\.|Mục \d|Chương [IVXLC]+\b)", t[s + 5:])
    return t[s: s + 5 + e.start()] if e else t[s: s + 6000]


def doc_of(vt):
    v = norm(vt)
    if "tố tụng" in v or "bltths" in v:
        return "BLTTHS"
    if "nq" in v or "nghị quyết" in v or "04/2025" in v:
        return "NQ04"
    if "blhs" in v or "hình sự" in v:
        return "BLHS"
    return None


def check(c):
    vt, nv = c.get("vi_tri", ""), c.get("nguyen_van", "")
    d = doc_of(vt)
    m = re.search(r"điều\s+(\d+)", vt, re.I)
    if not d or not m:
        return False, "không đọc được vị trí"
    art = article(d, m.group(1))
    if art is None:
        return False, f"không có Điều {m.group(1)} trong {d}"
    A = norm(art)
    parts = [p for p in re.split(r"…|\.\.\.", nv) if len(norm(p)) > 3]
    if not parts:
        return False, "trích dẫn rỗng"
    miss = [p for p in parts if norm(p) not in A]
    if miss:
        return False, "không khớp nguyên văn: " + norm(miss[0])[:80]
    # siết tới khoản / điểm nếu vị trí có ghi
    seg = art
    mk = re.search(r"khoản\s+(\d+)", vt, re.I)
    if mk:
        lines = re.sub(r"\[\d+\]", "", seg).split("\n")
        start = next((i for i, l in enumerate(lines) if re.match(r"^%s\.\s*" % mk.group(1), l.strip())), None)
        if start is None:
            return False, f"không có khoản {mk.group(1)} trong Điều {m.group(1)}"
        end = next((i for i in range(start + 1, len(lines)) if re.match(r"^\d+\.\s", lines[i].strip())), len(lines))
        seg = "\n".join(lines[start:end])
        mp = re.search(r"điểm\s+([a-zđ])\b", vt, re.I)
        if mp:
            pl = seg.split("\n")
            ps = next((i for i, l in enumerate(pl) if l.strip().startswith(mp.group(1).lower() + ")")), None)
            if ps is None:
                return False, f"không có điểm {mp.group(1)} trong khoản {mk.group(1)}"
            pe = next((i for i in range(ps + 1, len(pl)) if re.match(r"^[a-zđ]\)\s", pl[i].strip())), len(pl))
            seg = "\n".join(pl[ps:pe])
        if any(norm(p) not in norm(seg) for p in parts):
            return False, "đúng điều nhưng SAI khoản/điểm ghi trong vị trí"
    return True, ""


ans = json.load(open(f"{D}/2-truy-van/tra-loi.json", encoding="utf-8"))
rep, tong = [], {"trich_dan": 0, "trich_dung": 0, "kd_phap_ly": 0, "kd_khong_can_cu": 0}
for q in ans:
    lines = [f"## {q['ma']}"]
    for k in q.get("khang_dinh", []):
        oks = []
        for c in k.get("trich_dan", []):
            ok, why = check(c)
            tong["trich_dan"] += 1
            tong["trich_dung"] += ok
            oks.append(ok)
            if not ok:
                lines.append(f"- ✗ trích sai · {c.get('vi_tri')} · {why}")
        if k.get("loai", "phap_ly") == "phap_ly":
            tong["kd_phap_ly"] += 1
            if not any(oks):
                tong["kd_khong_can_cu"] += 1
                lines.append(f"- ⚠ khẳng định pháp lý KHÔNG CĂN CỨ: {k['noi_dung'][:160]}")
    if len(lines) == 1:
        lines.append("- mọi trích dẫn khớp nguyên văn; mọi khẳng định pháp lý có căn cứ")
    rep.append("\n".join(lines))
head = (f"# Kiểm trích dẫn exp01\n\nTrích dẫn khớp nguyên văn gốc: {tong['trich_dung']}/{tong['trich_dan']}. "
        f"Khẳng định pháp lý không căn cứ: {tong['kd_khong_can_cu']}/{tong['kd_phap_ly']}.\n")
open(f"{D}/3-kiem/ket-qua-kiem.md", "w", encoding="utf-8").write(head + "\n" + "\n\n".join(rep) + "\n")
print(head)
