"""Dựng do-thi.json từ src/*.txt + lop2.py + lop3.py, rồi kiểm tra.

Chạy:  python3 dung.py           (dựng + kiểm, in thống kê)
       python3 dung.py --thong-ke (in bảng thống kê cho BAO-CAO.md)
"""
import json
import os
import re
import sys
import unicodedata
from collections import Counter, defaultdict

import lop1
import lop2
import lop3
from bt import leaves

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "do-thi.json")
SCHEMA = json.load(open(os.path.join(HERE, "schema.json"), encoding="utf-8"))

TOI_GOI_KHAC = {
    "134": ["đánh người gây thương tích", "cố ý gây thương tích", "đánh nhau gây thương tích"],
    "168": ["cướp", "ăn cướp", "cướp tài sản"], "169": ["bắt cóc tống tiền", "bắt cóc đòi tiền chuộc"],
    "170": ["tống tiền", "cưỡng đoạt"], "171": ["cướp giật", "giật đồ"], "172": ["công nhiên chiếm đoạt"],
    "173": ["trộm cắp", "ăn trộm", "trộm"], "174": ["lừa đảo", "lừa đảo chiếm đoạt"], "175": ["lạm dụng tín nhiệm", "mượn không trả", "vay không trả"],
    "176": ["chiếm giữ trái phép", "nhặt được không trả"], "177": ["sử dụng trái phép tài sản"], "178": ["hủy hoại tài sản", "đập phá tài sản"],
    "141": ["hiếp dâm"], "142": ["hiếp dâm trẻ em"], "144": ["cưỡng dâm"], "145": ["quan hệ tình dục với trẻ vị thành niên", "giao cấu với người dưới 16 tuổi"],
    "146": ["dâm ô", "dâm ô trẻ em"], "248": ["sản xuất ma túy"], "249": ["tàng trữ ma túy"], "250": ["vận chuyển ma túy"],
    "251": ["mua bán ma túy", "buôn ma túy"], "252": ["chiếm đoạt ma túy"], "255": ["tổ chức sử dụng ma túy"], "256": ["chứa chấp sử dụng ma túy"],
    "321": ["đánh bạc", "cờ bạc", "cá độ"], "322": ["tổ chức đánh bạc", "gá bạc", "mở sòng bạc"],
}

HUONG_DAN_TAY = [  # NQ04 Điều 5: hướng dẫn không ghi số điểm trong câu đầu
    ("NQ04.5.k3", "BLHS.52.k1.g"), ("NQ04.5.k3", "BLHS.52.k1.h"), ("NQ04.5.k3", "BLHS.52.k1.b"),
    ("NQ04.5.k4", "BLHS.51.k1.s"), ("NQ04.5.k4", "BLHS.51.k1.r"), ("NQ04.5.k5", "BLHS.53.k2.a"),
    ("NQ04.5.k2", "BLHS.52.k2"),
]


class Graph:
    def __init__(self):
        self.nodes = {}
        self.edges = []
        self.loi = []
        self.canh_bao = []

    def add(self, n):
        self.nodes[n["id"]] = n
        return n

    def edge(self, s, r, d, **kw):
        e = {"tu": s, "quan_he": r, "den": d}
        e.update(kw)
        self.edges.append(e)
        return e


def full_text(n):
    parts = [n.get("nguyen_van", "")] + n.get("doan_tiep", [])
    return "\n".join(p for p in parts if p)


def walk_entities(expr, neg=False, out=None):
    """(entity, phu_dinh, vai, dạng lá) từ biểu thức (không đi qua goi)."""
    if out is None:
        out = []
    if not isinstance(expr, dict):
        return out
    for k in ("VA", "HOAC", "MOT_TRONG"):
        if k in expr:
            for x in expr[k]:
                walk_entities(x, neg, out)
            return out
    if "KHONG" in expr:
        walk_entities(expr["KHONG"], not neg, out)
        return out
    if "co" in expr:
        out.append((expr["co"], neg, expr.get("vai"), "co"))
    if "ton_tai" in expr:
        out.append((expr["ton_tai"], neg, None, "ton_tai"))
        for x in expr["ma"]:
            walk_entities(x, neg, out)
    if expr.get("ham") == "chua_xoa_an_tich":
        out.append(("TT:chua_xoa_an_tich", neg, None, "ham"))
    for key in ("so", "thuoc", "la", "bang"):
        v = expr.get(key)
        if isinstance(v, str) and ":" in v and not v.startswith("@"):
            out.append((v.split(".")[0], neg, None, key))
    return out


REL_OF = {"HV": "co_hanh_vi", "DT": "doi_tuong", "SK": "yeu_cau", "TT": "yeu_cau", "TC": "yeu_cau", "KN": "dung_khai_niem"}


def find_evidence(g, nid, ent, extra_nodes=()):
    e = lop2.ENT[ent]
    for cand in [nid] + list(extra_nodes):
        n = g.nodes.get(cand)
        if not n:
            continue
        txt = full_text(n) if n["loai"] != "Dieu" else n.get("tieu_de", "")
        low = txt.lower()
        for m in e["mau"]:
            i = low.find(m.lower())
            if i >= 0:
                return txt[i:i + len(m)], cand
    return None, None


def build():
    g = Graph()
    arts, chap_index, missing = lop1.parse_all()
    # ---------------------------------------------------------- VanBan
    for code, vb in lop1.VAN_BAN.items():
        g.add({"id": code, "loai": "VanBan", "ten": vb["ten"], "so_hieu": vb["so_hieu"], "loai_van_ban": vb["loai"],
               "hieu_luc": vb["hieu_luc"], "ban_hop_nhat": vb.get("ban_hop_nhat"), "vi_tri": vb["ten_ngan"],
               "nguon": "experiments/exp01/src/" + vb["file"]})
    # ---------------------------------------------------------- Dieu / Khoan / Diem
    for a in arts:
        code = a["van_ban"]
        did = a["id"]
        is_toi = code == "BLHS" and a["tieu_de"].startswith("Tội ")
        d = g.add({"id": did, "loai": "Dieu", "van_ban": code, "so": a["so"], "tieu_de": a["tieu_de"],
                   "chuong": a["chuong"], "ten_chuong": a["ten_chuong"], "vi_tri": a["vi_tri"], "toan_van": a["toan_van"],
                   "dan_nhap": a["dan_nhap"], "sua_doi": a["sua_doi"], "ap_dung_chung": did in lop3.AP_DUNG_CHUNG,
                   "la_dieu_toi": is_toi, "khoan": [k["id"] for k in a["khoan"]]})
        if is_toi:
            loi = lop3.LOI_TOI.get(a["so"], ("co_y", "suy_ra"))
            d["loi"] = {"gia_tri": loi[0], "can_cu": loi[1]}
            if a["so"] in lop3.BT_TAY or did in lop3.BT_TAY:
                d["bieu_thuc"] = {"dieu_kien": lop3.BT_TAY[did], "nguon": "tay",
                                  "mo_ta": "cấu thành cơ bản ('phạm tội này'): hành vi + đối tượng + chủ thể, không gồm ngưỡng"}
            tid = "Toi:" + did
            g.add({"id": tid, "loai": "Toi", "ten": a["tieu_de"], "goi_khac": TOI_GOI_KHAC.get(a["so"], []), "vi_tri": a["vi_tri"]})
            g.edge(did, "LA_TOI", tid)
        elif did in lop3.BT_TAY:
            d["bieu_thuc"] = {"dieu_kien": lop3.BT_TAY[did], "nguon": "tay"}
        g.edge(did, "THUOC", code)
        for k in a["khoan"]:
            ktype = "HuongDan" if code == "NQ04" else "Khoan"
            kn = g.add({"id": k["id"], "loai": ktype, "dieu": did, "so": k["so"], "vi_tri": k["vi_tri"],
                        "nguyen_van": k["nguyen_van"], "doan_tiep": k["doan_tiep"], "vi_du": k["vi_du"],
                        "sua_doi": k["sua_doi"], "diem": [p["id"] for p in k["diem"]]})
            if k.get("khong_danh_so"):
                kn["khong_danh_so"] = True
                kn["doan"] = k["doan"]
            g.edge(k["id"], "THUOC", did)
            for p in k["diem"]:
                pn = g.add({"id": p["id"], "loai": "Diem", "dieu": did, "khoan": k["id"], "ky_hieu": p["ky_hieu"],
                            "vi_tri": p["vi_tri"], "nguyen_van": p["nguyen_van"], "sua_doi": p["sua_doi"]})
                if p.get("bai_bo"):
                    pn["bai_bo"] = True
                g.edge(p["id"], "THUOC", k["id"])
            # vai trò + biểu thức
            if is_toi:
                kn["vai_tro"] = lop3.vai_tro_dieu_toi(a, k)
                if "chuẩn bị" in k["nguyen_van"].split("thì bị")[0]:
                    kn["chuan_bi"] = True
                bt, src = lop3.bt_khoan_dieu_toi(a, k)
                hq = None
                if "KHUNG_HP" in kn["vai_tro"]:
                    opts = lop3.parse_penalty(k["nguyen_van"])
                    if opts:
                        m = lop3.muc_cao_nhat_nam(opts)
                        hq = {"loai": "khung_hinh_phat", "lua_chon": opts, "tinh_chat": "bat_buoc",
                              "muc_cao_nhat_nam": m, "hang_loai_toi": lop3.hang_tu_muc(m)}
                        if k["doan_tiep"]:
                            hq["ghi_chu"] = " ".join(k["doan_tiep"])
                elif "HP_BO_SUNG" in kn["vai_tro"]:
                    hq = {"loai": "hinh_phat_bo_sung", "lua_chon": lop3.parse_bo_sung(k["nguyen_van"]), "tinh_chat": "tuy_nghi"}
                if bt is not None or hq is not None:
                    kn["bieu_thuc"] = {"dieu_kien": bt, "he_qua": hq, "nguon": src}
                for p in k["diem"]:
                    pn = g.nodes[p["id"]]
                    pn["vai_tro"] = lop3.vai_tro_dieu_toi(a, k, p)
                    if p.get("bai_bo"):
                        continue
                    bt, src = lop3.bt_diem_tu_dong(p, a, k)
                    if bt is not None:
                        pn["bieu_thuc"] = {"dieu_kien": bt, "he_qua": None, "nguon": src}
            else:
                kn["vai_tro"] = lop3.vai_tro_chung(k["id"])
                for unit in [k] + k["diem"]:
                    un = g.nodes[unit["id"]]
                    if unit is not k:
                        un["vai_tro"] = lop3.vai_tro_chung(unit["id"])
                    if unit["id"] in lop3.BT_TAY or unit["id"] in lop3.HQ:
                        un["bieu_thuc"] = {"dieu_kien": lop3.BT_TAY.get(unit["id"]), "he_qua": lop3.HQ.get(unit["id"]), "nguon": "tay"}
    # ---------------------------------------------------------- điều không có trong bộ nguồn (bãi bỏ)
    for (code, n), note in missing.items():
        did = "%s.%s" % (code, n)
        g.add({"id": did, "loai": "Dieu", "van_ban": code, "so": n, "tieu_de": None, "vi_tri": lop1.vi_tri(code, n),
               "khong_co_trong_bo_nguon": True, "ly_do": note if isinstance(note, str) else "không tìm thấy",
               "ap_dung_chung": False, "khoan": []})
        g.edge(did, "THUOC", code)
    # ---------------------------------------------------------- hiệu lực (H9)
    for nid, n in g.nodes.items():
        if n["loai"] in ("Dieu", "Khoan", "Diem", "HuongDan") and not n.get("khong_co_trong_bo_nguon"):
            dates = []
            cur = n
            while cur is not None:
                for s in cur.get("sua_doi", []) or []:
                    if s.get("hieu_luc"):
                        dates.append(s["hieu_luc"])
                parent = cur.get("khoan") if cur["loai"] == "Diem" else cur.get("dieu") if cur["loai"] in ("Khoan", "HuongDan") else None
                cur = g.nodes.get(parent) if isinstance(parent, str) else None
            vb = n["id"].split(".")[0]
            n["hieu_luc_tu"] = max(dates + [lop1.VAN_BAN[vb]["hieu_luc"]])
    # ---------------------------------------------------------- DAN_CHIEU / HUONG_DAN
    def ensure_target(r):
        if r["van_ban"] is None:
            return None
        tid = lop1.ref_id(r)
        if tid in g.nodes:
            return tid
        did = "%s.%s" % (r["van_ban"], r["dieu"])
        if did in g.nodes:
            # khoản/điểm không có (ví dụ khoản 1 của điều đoạn) → về điều
            return did
        info = chap_index.get(r["dieu"]) if r["van_ban"] == "BLHS" else None
        g.add({"id": did, "loai": "Dieu", "van_ban": r["van_ban"], "so": r["dieu"], "vi_tri": lop1.vi_tri(r["van_ban"], r["dieu"]),
               "tieu_de": info["tieu_de"] if info else None, "chuong": info["chuong"] if info else None,
               "ngoai_pham_vi": True, "ap_dung_chung": False, "khoan": []})
        return did

    for nid, n in list(g.nodes.items()):
        if n["loai"] not in ("Khoan", "Diem", "HuongDan", "Dieu"):
            continue
        if n.get("khong_co_trong_bo_nguon") or n.get("ngoai_pham_vi"):
            continue
        code = nid.split(".")[0]
        if n["loai"] == "Dieu":
            texts = [n.get("tieu_de") or ""]
            dieu_so, khoan_so = n["so"], None
        else:
            texts = [n["nguyen_van"]] + n.get("doan_tiep", [])
            d = g.nodes[n["dieu"]]
            dieu_so = d["so"]
            khoan_so = g.nodes[n["khoan"]]["so"] if n["loai"] == "Diem" else n["so"]
        seen = set()
        for t in texts:
            for r in lop1.refs(t, code, dieu_so, khoan_so):
                if r["van_ban"] is None:
                    n.setdefault("dan_chieu_ngoai", []).append(r["cum"])
                    continue
                tid = ensure_target(r)
                if not tid or tid == nid or tid in seen:
                    continue
                if n["loai"] == "Dieu" and tid == nid:
                    continue
                seen.add(tid)
                g.edge(nid, "DAN_CHIEU", tid, cum=r["cum"], chi_tiet=lop1.ref_id(r), ngoai_pham_vi=bool(g.nodes[tid].get("ngoai_pham_vi")))
                if code == "NQ04" and r["van_ban"] == "BLHS" and r["dieu"] in ("51", "52", "53", "54") and n["loai"] in ("HuongDan", "Dieu"):
                    g.edge(nid, "HUONG_DAN", tid)
        for m in re.finditer(r"Chương ([IVXLC]+)", " ".join(texts)):
            n.setdefault("dan_chieu_chuong", []).append(lop1.roman(m.group(1)))
    for s, d in HUONG_DAN_TAY:
        g.edge(s, "HUONG_DAN", d, nguon="tay")
    # ---------------------------------------------------------- CO_KHUNG, SUY_RA
    for nid, n in g.nodes.items():
        if n["loai"] == "Khoan" and "KHUNG_HP" in n.get("vai_tro", []):
            g.edge(n["dieu"], "CO_KHUNG", nid)
            hq = (n.get("bieu_thuc") or {}).get("he_qua")
            if hq and hq.get("hang_loai_toi"):
                kn, theo = lop3.HANG_KN[hq["hang_loai_toi"]]
                g.edge(nid, "SUY_RA", kn, theo=theo, muc_cao_nhat_nam=hq["muc_cao_nhat_nam"])
    # ---------------------------------------------------------- LOAI_TRU
    for s, d, loai, gc in lop3.LOAI_TRU:
        for x in (s, d):
            if x not in g.nodes:
                ensure_target({"van_ban": x.split(".")[0], "dieu": x.split(".")[1], "khoan": None, "diem": None})
        g.edge(s, "LOAI_TRU", d, loai=loai, ghi_chu=gc)
    # ---------------------------------------------------------- lớp 2: thực thể + triplet
    for e in lop2.THUC_THE:
        n = {"id": e["id"], "loai": "ThucThe", "loai_thuc_the": e["loai"], "ten": e["ten"], "goi_khac": e["goi_khac"],
             "mau": e["mau"], "nguon": e["nguon"], "suy_ra_duoc": e["suy_ra_duoc"], "dinh_tinh": bool(e.get("dinh_tinh"))}
        for k in ("thuoc_tinh", "dinh_nghia", "dinh_nghia_tuoi", "ham", "hang"):
            if k in e:
                n[k] = e[k]
        if e["id"] in lop2.SUY_RA_THEO_NODE:
            n["suy_ra_theo"] = lop2.SUY_RA_THEO_NODE[e["id"]]
            n["suy_ra_duoc"] = True
        g.add(n)
    for s, r, d, cc in lop2.QUAN_HE:
        kw = {"can_cu": cc} if cc else {}
        if d not in g.nodes:
            g.loi.append("quan hệ %s %s → %s: đích không tồn tại" % (s, r, d))
            continue
        g.edge(s, r, d, **kw)
    n_trip = 0
    for nid, n in list(g.nodes.items()):
        bt = n.get("bieu_thuc")
        if not bt or not bt.get("dieu_kien"):
            continue
        target = nid
        extra = []
        if n["loai"] == "Dieu":
            # cấu thành cơ bản gắn vào khoản CAU_THANH (H6)
            ks = [k for k in n["khoan"] if "CAU_THANH" in g.nodes[k].get("vai_tro", [])]
            if not ks:
                ks = [n["khoan"][0]]
            target = ks[0]
            extra = list(g.nodes[target].get("diem", [])) + [nid]
        else:
            if n["loai"] in ("Khoan", "HuongDan"):
                extra = list(n.get("diem", []))
            extra.append(n.get("khoan") or n.get("dieu"))
            extra.append(n.get("dieu"))
        seen = set()
        for ent, neg, vai, dang in walk_entities(bt["dieu_kien"]):
            if ent not in lop2.ENT:
                g.loi.append("%s: thực thể %s không có trong từ vựng" % (nid, ent))
                continue
            typ = ent.split(":")[0]
            rel = REL_OF.get(typ)
            if typ == "CT":
                rel = "chu_the_la" if vai == "nguoi_pham_toi" else "nan_nhan_la"
            key = (target, rel, ent)
            if key in seen:
                continue
            seen.add(key)
            ev, where = find_evidence(g, target, ent, extra)
            if ev is None:
                g.loi.append("%s: không tìm thấy bằng chứng chữ cho %s" % (target, ent))
            kw = {"bang_chung": ev, "bang_chung_tai": where, "lop": 2}
            if neg:
                kw["phu_dinh"] = True
            if n["loai"] == "Dieu":
                kw["tu_cau_thanh_co_ban"] = nid
            g.edge(target, rel, ent, **kw)
            n_trip += 1
    return g


# ====================================================================== kiểm tra
def _strip_src(code):
    lines = lop1.load_lines(code)
    body, notes = lop1.split_footnotes(lines)
    out = []
    for l in body:
        t, _ = lop1.clean(l, notes)
        out.append(t)
    return "\n".join(out)


def kiem(g):
    errs = list(g.loi)
    warn = []
    srcs = {c: _strip_src(c) for c in lop1.VAN_BAN}
    # 1. đủ điều
    for code, scope in lop1.PHAM_VI.items():
        if scope == "ALL":
            continue
        for n in scope:
            did = "%s.%s" % (code, n)
            if did not in g.nodes:
                errs.append("thiếu điều %s" % did)
            elif g.nodes[did].get("khong_co_trong_bo_nguon"):
                warn.append("%s không có trong bộ nguồn: %s" % (did, g.nodes[did].get("ly_do", "")[:120]))
            elif not g.nodes[did]["khoan"]:
                errs.append("điều rỗng %s" % did)
    # 2. nguyên văn
    for nid, n in g.nodes.items():
        if n["loai"] in ("Khoan", "Diem", "HuongDan"):
            code = nid.split(".")[0]
            for t in [n["nguyen_van"]] + n.get("doan_tiep", []) + n.get("vi_du", []):
                if not t.strip():
                    errs.append("%s: nguyên văn rỗng" % nid)
                if t not in srcs[code]:
                    errs.append("%s: nguyên văn không khớp nguồn: %s" % (nid, t[:60]))
                if re.search(r"\[\d+\]", t):
                    errs.append("%s: còn số chú thích" % nid)
                if unicodedata.normalize("NFC", t) != t:
                    errs.append("%s: chưa NFC" % nid)
    # 3. cạnh theo schema
    types = {}
    for nid, n in g.nodes.items():
        types[nid] = n["loai_thuc_the"] if n["loai"] == "ThucThe" else n["loai"]
    allowed = {}
    for sec in ("canh_lop1", "quan_he_lop2", "canh_lop3"):
        for r, spec in SCHEMA[sec].items():
            allowed[r] = spec
    for e in g.edges:
        r = e["quan_he"]
        if r not in allowed:
            errs.append("quan hệ ngoài danh sách đóng: %s" % r)
            continue
        if e["tu"] not in types or e["den"] not in types:
            errs.append("cạnh treo: %s %s %s" % (e["tu"], r, e["den"]))
            continue
        spec = allowed[r]
        if types[e["tu"]] not in spec["tu"]:
            errs.append("miền sai: %s(%s) -%s->" % (e["tu"], types[e["tu"]], r))
        den_ok = spec["den"]
        if r == "SUY_RA":
            den_ok = ["ThucThe", "KN"]
        if types[e["den"]] not in den_ok:
            errs.append("đích sai: -%s-> %s(%s)" % (r, e["den"], types[e["den"]]))
    # 4. biểu thức: goi, thực thể, biến
    bien = set(SCHEMA["bien_so"])
    for nid, n in g.nodes.items():
        bt = n.get("bieu_thuc")
        if not bt or not bt.get("dieu_kien"):
            continue
        for lf in leaves(bt["dieu_kien"]):
            if "goi" in lf and lf["goi"] not in g.nodes:
                errs.append("%s: goi tới node không có %s" % (nid, lf["goi"]))
            for key in ("co", "ton_tai"):
                if key in lf and lf[key] not in lop2.ENT:
                    errs.append("%s: thực thể lạ %s" % (nid, lf[key]))
            for key in ("so", "dem", "bang", "thuoc", "la", "la_dang"):
                v = lf.get(key)
                if not isinstance(v, str) or v.startswith("@"):
                    continue
                if ":" in v:
                    ent, _, attr = v.partition(".")
                    if ent not in lop2.ENT:
                        errs.append("%s: thực thể lạ %s" % (nid, ent))
                    elif attr and attr not in (lop2.ENT[ent].get("thuoc_tinh") or {}):
                        errs.append("%s: thuộc tính %s không khai báo cho %s" % (nid, attr, ent))
                elif v.split(".")[0] not in bien:
                    errs.append("%s: biến số ngoài danh sách %s" % (nid, v))
            for kk in ("tu", "duoi", "den", "tren"):
                if kk in lf and "nguon_so" not in lf:
                    warn.append("%s: ngưỡng không có nguon_so" % nid)
    return errs, warn


def thong_ke(g):
    c = Counter(n["loai"] for n in g.nodes.values())
    rows = []
    groups = [("BLHS phần chung (8–19)", lambda d: d.startswith("BLHS.") and 8 <= int(re.sub("[a-z]", "", d.split(".")[1])) <= 19),
              ("BLHS phần chung (50–73)", lambda d: d.startswith("BLHS.") and 50 <= int(re.sub("[a-z]", "", d.split(".")[1])) <= 103),
              ("BLHS Chương XIV (134–146)", lambda d: d.startswith("BLHS.") and 134 <= int(re.sub("[a-z]", "", d.split(".")[1])) <= 146),
              ("BLHS Chương XVI (168–180)", lambda d: d.startswith("BLHS.") and 168 <= int(re.sub("[a-z]", "", d.split(".")[1])) <= 180),
              ("BLHS ma túy (248–256)", lambda d: d.startswith("BLHS.") and 248 <= int(re.sub("[a-z]", "", d.split(".")[1])) <= 256),
              ("BLHS đánh bạc (321–322)", lambda d: d.startswith("BLHS.") and 321 <= int(re.sub("[a-z]", "", d.split(".")[1])) <= 322),
              ("BLTTHS 155", lambda d: d.startswith("BLTTHS.")),
              ("NQ04", lambda d: d.startswith("NQ04."))]
    ROLE_COND = {"CAU_THANH", "KHUNG_HP", "DIEU_KIEN", "TINH_TIET_DINH_KHUNG", "TINH_TIET", "DIEU_KIEN_AP_DUNG", "LOAI_TRU", "HP_BO_SUNG"}
    for name, f in groups:
        units = [n for n in g.nodes.values() if n["loai"] in ("Khoan", "Diem", "HuongDan") and f(n["dieu"]) and not n.get("bai_bo")]
        dieus = [n for n in g.nodes.values() if n["loai"] == "Dieu" and f(n["id"]) and not n.get("ngoai_pham_vi")]
        with_bt = [n for n in units if n.get("bieu_thuc") and (n["bieu_thuc"].get("dieu_kien") or n["bieu_thuc"].get("he_qua"))]
        cond = [n for n in units if ROLE_COND & set(n.get("vai_tro", []))]
        cond_bt = [n for n in cond if n.get("bieu_thuc") and n["bieu_thuc"].get("dieu_kien")]
        rows.append((name, len(dieus), sum(1 for n in units if n["loai"] != "Diem"), sum(1 for n in units if n["loai"] == "Diem"),
                     len(with_bt), len(cond), len(cond_bt)))
    rel = Counter(e["quan_he"] for e in g.edges)
    return c, rows, rel


def main():
    g = build()
    errs, warn = kiem(g)
    data = {"schema_phien_ban": SCHEMA["phien_ban"], "ngay_dung": "2026-12-15",
            "nguon": ["experiments/exp01/src/blhs.txt", "experiments/exp01/src/blttths.txt", "experiments/exp01/src/nq04.txt"],
            "nodes": list(g.nodes.values()), "edges": g.edges}
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
    c, rows, rel = thong_ke(g)
    print("node:", dict(c))
    print("cạnh:", dict(rel))
    print("%-28s %5s %6s %5s %7s %8s %10s" % ("nhóm", "điều", "khoản", "điểm", "có_BT", "cần_ĐK", "ĐK_có_BT"))
    for r in rows:
        print("%-28s %5d %6d %5d %7d %8d %10d" % r)
    for w in warn:
        print("CẢNH BÁO:", w)
    for e in errs:
        print("LỖI:", e)
    print("lỗi: %d, cảnh báo: %d → %s" % (len(errs), len(warn), OUT))
    if "--thong-ke" in sys.argv:
        uncovered = [n["id"] for n in g.nodes.values() if n["loai"] in ("Khoan", "Diem", "HuongDan") and not n.get("bai_bo")
                     and {"CAU_THANH", "KHUNG_HP", "DIEU_KIEN", "TINH_TIET_DINH_KHUNG", "TINH_TIET", "DIEU_KIEN_AP_DUNG"} & set(n.get("vai_tro", []))
                     and not (n.get("bieu_thuc") and n["bieu_thuc"].get("dieu_kien"))]
        print("Chưa có biểu thức điều kiện (%d):" % len(uncovered), " ".join(uncovered))
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main())
