#!/usr/bin/env python3
"""Bộ chạy biểu thức ba giá trị (đúng / sai / chưa rõ) trên do-thi.json.

Ví dụ:
  python3 chay.py --su-kien vi-du/trom-xe-om.json --toi BLHS.173
  python3 chay.py --su-kien f.json --node BLHS.53.k1
  python3 chay.py --su-kien f.json --node BLHS.70.k2 --ban-ghi 0      (chạy trên bản ghi SK:da_bi_ket_an thứ 0)
  python3 chay.py --su-kien f.json --toi BLHS.173 --json            (in JSON)
  python3 chay.py --su-kien f.json --tong-hop                       (Điều 55: tổng hợp hình phạt)
  python3 chay.py --su-kien f.json --chua-dat BLHS.173.k2           (Điều 57 k3: mức tối đa khi chưa đạt)
Chi tiết định dạng file sự kiện: HUONG-DAN.md.
"""
import argparse
import datetime
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DUNG, SAI, CHUA_RO = "dung", "sai", "chua_ro"
TEN_GT = {DUNG: "ĐÚNG", SAI: "SAI", CHUA_RO: "CHƯA RÕ"}
ROMAN = {"I": 1, "V": 5, "X": 10, "L": 50, "C": 100}


def roman(s):
    if not s:
        return None
    tot = 0
    for i, ch in enumerate(s):
        v = ROMAN[ch]
        tot += -v if i + 1 < len(s) and ROMAN[s[i + 1]] > v else v
    return tot


def AND(vals):
    vals = list(vals)
    if any(v == SAI for v in vals):
        return SAI
    if all(v == DUNG for v in vals):
        return DUNG
    return CHUA_RO


def OR(vals):
    vals = list(vals)
    if any(v == DUNG for v in vals):
        return DUNG
    if vals and all(v == SAI for v in vals):
        return SAI
    if not vals:
        return SAI
    return CHUA_RO


def NOT(v):
    return {DUNG: SAI, SAI: DUNG}.get(v, CHUA_RO)


def parse_date(s):
    return datetime.date(*[int(x) for x in s.split("-")])


def add_months(d, m):
    y, mo = divmod(d.month - 1 + m, 12)
    day = min(d.day, [31, 29 if (d.year + y) % 4 == 0 else 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31][mo])
    return datetime.date(d.year + y, mo + 1, day)


def full_years(born, at):
    return at.year - born.year - ((at.month, at.day) < (born.month, born.day))


# ====================================================================== đồ thị
class DoThi:
    def __init__(self, path=None):
        path = path or os.path.join(HERE, "do-thi.json")
        data = json.load(open(path, encoding="utf-8"))
        self.nodes = {n["id"]: n for n in data["nodes"]}
        self.edges = data["edges"]
        self.out = {}
        self.inc = {}
        for e in self.edges:
            self.out.setdefault(e["tu"], []).append(e)
            self.inc.setdefault(e["den"], []).append(e)
        # hậu duệ theo la_dang_cua / la_loai_cua (để khớp "dạng của")
        self.con = {}
        for e in self.edges:
            if e["quan_he"] in ("la_dang_cua", "la_loai_cua"):
                self.con.setdefault(e["den"], []).append(e["tu"])

    def hau_due(self, ent):
        out, st = [], [ent]
        while st:
            x = st.pop()
            for c in self.con.get(x, []):
                if c not in out:
                    out.append(c)
                    st.append(c)
        return out

    def khung(self, dieu):
        ks = [e["den"] for e in self.out.get(dieu, []) if e["quan_he"] == "CO_KHUNG"]
        return [k for k in ks if not self.nodes[k].get("chuan_bi")]

    def hang_cua_khoan(self, kid):
        n = self.nodes.get(kid)
        hq = ((n or {}).get("bieu_thuc") or {}).get("he_qua") or {}
        return hq.get("hang_loai_toi"), hq.get("muc_cao_nhat_nam")


# ====================================================================== bộ chạy
class BoChay:
    def __init__(self, g, facts):
        self.g = g
        self.f = facts
        self.sk = facts.get("su_kien", {})
        self.sl = facts.get("so_lieu", {})
        self.dg = facts.get("danh_gia", {})
        self.ngay = parse_date(facts["ngay_pham_toi"]) if facts.get("ngay_pham_toi") else None
        self.toi = facts.get("toi_dang_xet")
        self.khoan = facts.get("khoan_dang_xet")
        self.da_dung = {}          # sổ "đã dùng": thực thể → node đã dùng làm dấu hiệu định tội/định khung
        self.ghi = None            # khi khác None: ghi thực thể dùng ở lá đúng
        self.stack = []
        self.canh_bao = []
        for k in self.sk:
            n = self.g.nodes.get(k)
            if n is None:
                self.canh_bao.append("Phiếu có thực thể không có trong từ vựng: %s (bỏ qua)" % k)
            elif n.get("nguon") == "derived":
                self.canh_bao.append("%s là thực thể code tự tính (derived); giá trị trong phiếu chỉ dùng khi code không tự tính được" % k)

    # ------------------------------------------------------------ biến số
    def bien(self, name, inst=None):
        """Trả (giá trị, nguồn) hoặc (None, lý do)."""
        if name.startswith("@"):
            if inst is None:
                return None, "không có bản ghi"
            path = name[1:].split(".")
            if path[0] == "hang_loai_toi" and "hang_loai_toi" not in inst:
                return self.hang_ban_ghi(inst)
            if path[0] == "chuong" and "chuong" not in inst:
                return self.chuong_ban_ghi(inst)
            if path[0] == "mien_hinh_phat" and "mien_hinh_phat" not in inst and inst.get("hinh_phat"):
                return False, "bản ghi có hình phạt đã tuyên → không miễn hình phạt"
            v = inst
            for p in path:
                if not isinstance(v, dict) or p not in v:
                    return None, "bản ghi thiếu '%s'" % name[1:]
                v = v[p]
            return v, "bản ghi"
        if ":" in name:
            ent, _, attr = name.partition(".")
            v = self.sk.get(ent)
            if isinstance(v, list):
                v = v[0] if v else None
            if isinstance(v, dict) and attr in v:
                return v[attr], "phiếu"
            return None, "phiếu thiếu %s" % name
        path = name.split(".")
        if path[0] in self.sl:
            v = self.sl[path[0]]
            for p in path[1:]:
                if not isinstance(v, dict) or p not in v:
                    return None, "phiếu thiếu %s" % name
                v = v[p]
            return v, "phiếu"
        if name == "tuoi" and self.f.get("ngay_sinh") and self.ngay:
            return full_years(parse_date(self.f["ngay_sinh"]), self.ngay), "tính từ ngày sinh"
        if name == "tuoi_bi_hai" and self.f.get("ngay_sinh_bi_hai") and self.ngay:
            return full_years(parse_date(self.f["ngay_sinh_bi_hai"]), self.ngay), "tính từ ngày sinh"
        if name == "toi_dang_xet":
            return (self.toi, "ngữ cảnh") if self.toi else (None, "chưa có tội đang xét")
        if name == "khoan_dang_xet":
            return (self.khoan, "ngữ cảnh") if self.khoan else (None, "chưa có khoản đang xét")
        if name in ("hang_loai_toi", "muc_cao_nhat_khung_nam"):
            if self.khoan:
                h, m = self.g.hang_cua_khoan(self.khoan)
                if h:
                    return (h if name == "hang_loai_toi" else m), "suy ra từ khung %s theo Điều 9" % self.khoan
            return None, "chưa xác định khung đang xét"
        return None, "phiếu thiếu %s" % name

    def hang_ban_ghi(self, inst):
        if inst.get("khoan"):
            h, _ = self.g.hang_cua_khoan(self._id(inst["khoan"]))
            if h:
                return h, "suy ra từ %s theo Điều 9" % inst["khoan"]
        if inst.get("loai_toi"):
            m = {"it_nghiem_trong": 1, "nghiem_trong": 2, "rat_nghiem_trong": 3, "dac_biet_nghiem_trong": 4}
            if inst["loai_toi"] in m:
                return m[inst["loai_toi"]], "bản ghi"
        return None, "bản ghi thiếu loại tội (hang_loai_toi / khoan)"

    def chuong_ban_ghi(self, inst):
        toi = inst.get("toi")
        toi = toi[0] if isinstance(toi, list) and toi else toi
        if not toi:
            return None, "bản ghi thiếu 'toi'"
        n = self.g.nodes.get(self._id(toi))
        if n and n.get("chuong"):
            return roman(n["chuong"]), "chương của %s" % toi
        return None, "không biết chương của %s" % toi

    @staticmethod
    def _id(x):
        x = str(x)
        return x if "." in x else "BLHS." + x

    # ------------------------------------------------------------ thực thể
    def co(self, ent, vai=None, depth=0, trace=None):
        """Giá trị của thực thể. Trả (giá trị, ghi chú)."""
        n = self.g.nodes.get(ent, {})
        if ent in self.dg:
            d = self.dg[ent]
            v = d.get("gia_tri") if isinstance(d, dict) else d
            return self._bool(v), "định tính, LLM đánh giá: %s" % (d.get("ly_do", "") if isinstance(d, dict) else "")
        if ent in self.sk and not (n.get("nguon") == "derived"):
            v = self.sk[ent]
            if isinstance(v, dict) and vai and v.get("vai") and vai not in (v["vai"] if isinstance(v["vai"], list) else [v["vai"]]):
                return SAI, "phiếu có %s nhưng với vai %s" % (ent, v.get("vai"))
            if isinstance(v, dict) and vai == "nguoi_pham_toi" and ent.startswith("CT:") and "vai" not in v:
                return CHUA_RO, "phiếu có %s nhưng không ghi vai (người phạm tội hay bị hại)" % ent
            return self._bool(v), "phiếu"
        # tuổi
        if n.get("dinh_nghia_tuoi"):
            var = "tuoi" if vai == "nguoi_pham_toi" else "tuoi_bi_hai"
            t, src = self.bien(var)
            if t is not None:
                dn = n["dinh_nghia_tuoi"]
                ok = (t >= dn.get("tu", -1)) and (t < dn.get("duoi", 1e9))
                return (DUNG if ok else SAI), "%s = %s (%s)" % (var, t, src)
        # suy ra theo định nghĩa / node
        if n.get("dinh_nghia"):
            v, _ = self.eval(n["dinh_nghia"], None, depth + 1, trace)
            if v != CHUA_RO:
                return v, "suy ra theo định nghĩa"
        if n.get("suy_ra_theo"):
            v = self.eval_node(n["suy_ra_theo"], None, depth + 1, trace)
            if v != CHUA_RO or n.get("nguon") == "derived":
                return v, "suy ra theo %s" % n["suy_ra_theo"]
        if ent in ("TC:loi_co_y", "TC:loi_vo_y") and self.toi:
            loi = (self.g.nodes.get(self.toi) or {}).get("loi")
            if loi:
                ok = (loi["gia_tri"] == "co_y") == (ent == "TC:loi_co_y")
                return (DUNG if ok else SAI), "lỗi của tội %s (%s)" % (self.toi, "theo chữ luật" if loi["can_cu"] == "van_ban" else "suy ra, cần xác nhận")
        # hậu duệ (dạng của / loại của)
        for c in self.g.hau_due(ent):
            if c in self.sk and self._bool(self.sk[c]) == DUNG:
                return DUNG, "qua %s (là dạng/loại của %s)" % (c, ent)
            cn = self.g.nodes.get(c, {})
            if cn.get("dinh_nghia_tuoi"):
                v, note = self.co(c, vai, depth + 1, trace)
                if v == DUNG:
                    return DUNG, "qua %s: %s" % (c, note)
        if ent in self.sk:  # derived nhưng code không tính được → dùng phiếu
            return self._bool(self.sk[ent]), "phiếu (code không tự tính được)"
        if n.get("dinh_tinh"):
            return CHUA_RO, "định tính: cần LLM đánh giá kèm lý do (ghi vào 'danh_gia')"
        return CHUA_RO, "phiếu không ghi"

    @staticmethod
    def _bool(v):
        if v is None:
            return CHUA_RO
        if isinstance(v, bool):
            return DUNG if v else SAI
        if isinstance(v, list):
            return DUNG if v else SAI
        if isinstance(v, dict):
            if "co" in v:
                return BoChay._bool(v["co"])
            return DUNG
        if isinstance(v, str):
            return {"dung": DUNG, "sai": SAI, "chua_ro": CHUA_RO, "true": DUNG, "false": SAI}.get(v.lower(), CHUA_RO)
        return DUNG if v else SAI

    def ban_ghi(self, ent):
        v = self.sk.get(ent)
        if v is None:
            return None
        if isinstance(v, list):
            return v
        if isinstance(v, dict):
            return [] if v.get("co") is False else [v]
        if v is True:
            return [{}]
        return []

    # ------------------------------------------------------------ biểu thức
    def eval(self, e, inst=None, depth=0, trace=None):
        """Trả (giá trị, mô tả ngắn)."""
        if trace is None:
            trace = []
        for k, comb in (("VA", AND), ("HOAC", OR), ("MOT_TRONG", OR)):
            if k in e:
                if self.ghi is None:
                    vals = [self.eval(x, inst, depth, trace)[0] for x in e[k]]
                    return comb(vals), k
                # khi ghi sổ đã dùng: chỉ giữ thực thể của nhánh thực sự làm biểu thức ĐÚNG
                goc, vals, phan = self.ghi, [], []
                for x in e[k]:
                    self.ghi = set()
                    vals.append(self.eval(x, inst, depth, trace)[0])
                    phan.append(self.ghi)
                self.ghi = goc
                v = comb(vals)
                if v == DUNG:
                    for vv, pp in zip(vals, phan):
                        if vv == DUNG:
                            goc |= pp
                return v, k
        if "KHONG" in e:
            goc = self.ghi
            if goc is not None:
                self.ghi = set()   # thực thể trong nhánh phủ định không tính là đã dùng
            v, _ = self.eval(e["KHONG"], inst, depth, trace)
            self.ghi = goc
            return NOT(v), "KHONG"
        kind = e.get("kind")
        if "co" in e:
            v, note = self.co(e["co"], e.get("vai"), depth, trace)
            ent = self.g.nodes.get(e["co"], {})
            if kind == "dinh_tinh" or ent.get("dinh_tinh"):
                note = "[định tính] " + note
            self._step(trace, depth, None, "có %s%s" % (e["co"], " (vai %s)" % e["vai"] if e.get("vai") else ""), v, note)
            if v == DUNG and self.ghi is not None:
                self.ghi.add(e["co"])
            return v, note
        if "so" in e:
            x, src = self.bien(e["so"], inst)
            desc = "%s %s" % (e["so"], self._khoang(e))
            if x is None:
                self._step(trace, depth, None, desc, CHUA_RO, src)
                return CHUA_RO, src
            v = DUNG if self._in(x, e) else SAI
            self._step(trace, depth, None, desc, v, "giá trị = %s (%s)" % (self._fmtn(x), src))
            return v, ""
        if "dem" in e:
            x, src = self.bien(e["dem"], inst)
            desc = "ít nhất %d phần tử của %s %s" % (e["it_nhat"], e["dem"], self._khoang(e))
            if x is None:
                self._step(trace, depth, None, desc, CHUA_RO, src)
                return CHUA_RO, src
            xs = x if isinstance(x, list) else [x]
            cnt = sum(1 for y in xs if self._in(y, e))
            v = DUNG if cnt >= e["it_nhat"] else SAI
            self._step(trace, depth, None, desc, v, "giá trị = %s, đếm được %d" % (xs, cnt))
            return v, ""
        if "bang" in e:
            x, src = self.bien(e["bang"], inst)
            desc = "%s = %s" % (e["bang"], e["gia_tri"])
            if x is None:
                self._step(trace, depth, None, desc, CHUA_RO, src)
                return CHUA_RO, src
            v = DUNG if x == e["gia_tri"] else SAI
            self._step(trace, depth, None, desc, v, "giá trị = %s" % x)
            return v, ""
        if "thuoc" in e:
            x, src = self.bien(e["thuoc"], inst)
            lst = e["trong"]
            short = lst if len(lst) <= 6 else lst[:6] + ["…(%d)" % len(lst)]
            desc = "%s thuộc %s" % (e["thuoc"], short)
            if x is None:
                self._step(trace, depth, None, desc, CHUA_RO, src)
                return CHUA_RO, src
            xs = x if isinstance(x, list) else [x]
            norm = [self._id(y) if isinstance(y, (str, int)) and str(y).replace("a", "").isdigit() else y for y in xs]
            v = DUNG if any(y in lst for y in norm) else SAI
            self._step(trace, depth, None, desc, v, "giá trị = %s" % xs)
            return v, ""
        if "la" in e:
            x, src = self.bien(e["la"], inst)
            v = self._bool(x) if x is not None else CHUA_RO
            self._step(trace, depth, None, "%s là đúng" % e["la"], v, src if x is None else "giá trị = %s" % x)
            return v, ""
        if "la_dang" in e:
            x, src = self.bien(e["la_dang"], inst)
            desc = "%s là (dạng của) %s" % (e["la_dang"], e["cua"])
            if x is None:
                self._step(trace, depth, None, desc, CHUA_RO, src)
                return CHUA_RO, src
            ok = x == e["cua"] or x in self.g.hau_due(e["cua"])
            self._step(trace, depth, None, desc, DUNG if ok else SAI, "giá trị = %s" % x)
            return (DUNG if ok else SAI), ""
        if "ton_tai" in e:
            recs = self.ban_ghi(e["ton_tai"])
            desc = "có bản ghi %s thoả điều kiện" % e["ton_tai"]
            if recs is None:
                self._step(trace, depth, None, desc, CHUA_RO, "phiếu không ghi %s" % e["ton_tai"])
                return CHUA_RO, ""
            self._step(trace, depth, None, desc, None, "%d bản ghi" % len(recs))
            vals = []
            goc = self.ghi
            if goc is not None:
                self.ghi = set()
            for i, r in enumerate(recs):
                self._step(trace, depth + 1, None, "bản ghi #%d %s" % (i, json.dumps(r, ensure_ascii=False)[:160]), None, "")
                vals.append(self.eval({"VA": e["ma"]}, r, depth + 2, trace)[0])
            v = OR(vals)
            if goc is not None:
                if v == DUNG:
                    goc |= self.ghi
                self.ghi = goc
            self._step(trace, depth, None, "⇒ " + desc, v, "")
            if v == DUNG and self.ghi is not None:
                self.ghi.add(e["ton_tai"])
            return v, ""
        if "goi" in e:
            return self.eval_node(e["goi"], inst, depth, trace), ""
        if "ham" in e:
            v, note = self.ham(e, inst, depth, trace)
            self._step(trace, depth, e.get("theo"), "hàm %s" % e["ham"], v, note)
            if v == DUNG and self.ghi is not None and e["ham"] == "chua_xoa_an_tich":
                self.ghi.add("TT:chua_xoa_an_tich")
            return v, note
        if "dem_dung" in e:
            vals = [self.eval_node(x, inst, depth + 1, trace) for x in e["dem_dung"]]
            d = sum(1 for v in vals if v == DUNG)
            u = sum(1 for v in vals if v == CHUA_RO)
            v = DUNG if d >= e["it_nhat"] else (SAI if d + u < e["it_nhat"] else CHUA_RO)
            self._step(trace, depth, None, "ít nhất %d node đúng trong %d node" % (e["it_nhat"], len(vals)), v, "đúng %d, chưa rõ %d" % (d, u))
            return v, ""
        raise ValueError("Biểu thức lạ: %s" % e)

    @staticmethod
    def _fmtn(x):
        if isinstance(x, (int, float)) and abs(x) >= 10000:
            return "{:,}".format(x).replace(",", ".")
        return str(x)

    def _khoang(self, e):
        p = []
        if "tu" in e:
            p.append("≥ %s" % self._fmtn(e["tu"]))
        if "tren" in e:
            p.append("> %s" % self._fmtn(e["tren"]))
        if "duoi" in e:
            p.append("< %s" % self._fmtn(e["duoi"]))
        if "den" in e:
            p.append("≤ %s" % self._fmtn(e["den"]))
        s = " và ".join(p)
        if e.get("nguon_so"):
            s += " («%s»)" % e["nguon_so"]
        return s

    @staticmethod
    def _in(x, e):
        try:
            x = float(x)
        except (TypeError, ValueError):
            return False
        if "tu" in e and x < e["tu"]:
            return False
        if "tren" in e and x <= e["tren"]:
            return False
        if "duoi" in e and x >= e["duoi"]:
            return False
        if "den" in e and x > e["den"]:
            return False
        return True

    def _step(self, trace, depth, node, cond, val, note):
        trace.append({"sau": depth, "node": node, "vi_tri": (self.g.nodes.get(node) or {}).get("vi_tri") if node else None,
                      "dieu_kien": cond, "ket_qua": val, "ghi_chu": note})

    # ------------------------------------------------------------ node
    def eval_node(self, nid, inst=None, depth=0, trace=None):
        if trace is None:
            trace = []
        n = self.g.nodes.get(nid)
        if n is None:
            self._step(trace, depth, None, "gọi %s" % nid, CHUA_RO, "ngoài đồ thị")
            return CHUA_RO
        if n.get("ngoai_pham_vi") or n.get("khong_co_trong_bo_nguon"):
            self._step(trace, depth, nid, "gọi %s" % nid, CHUA_RO, "ngoài đồ thị (không có nguyên văn trong phạm vi)")
            return CHUA_RO
        key = (nid, id(inst))
        if key in self.stack:
            self._step(trace, depth, nid, "gọi %s" % nid, CHUA_RO, "chặn gọi vòng: %s" % " → ".join(k[0] for k in self.stack))
            return CHUA_RO
        bt = n.get("bieu_thuc") or {}
        dk = bt.get("dieu_kien")
        if not dk:
            self._step(trace, depth, nid, "node không có biểu thức điều kiện", CHUA_RO, "")
            return CHUA_RO
        self.stack.append(key)
        self._step(trace, depth, nid, self._title(n), None, "")
        v, _ = self.eval(dk, inst, depth + 1, trace)
        self.stack.pop()
        note = ""
        # LOAI_TRU: không dùng trùng (51 k3, 52 k2)
        if v == DUNG:
            parent = n["khoan"] if n["loai"] == "Diem" else nid
            edges = self.g.inc.get(nid, []) + (self.g.inc.get(parent, []) if parent != nid else [])
            for e in edges:
                if e["quan_he"] == "LOAI_TRU" and e.get("loai") == "khong_dung_trung":
                    ents = self._entities(dk)
                    trung = [x for x in ents if x in self.da_dung]
                    if trung:
                        v = SAI
                        note = "LOẠI TRỪ theo %s: %s đã dùng làm dấu hiệu định tội/định khung (%s)" % (
                            e["tu"], ", ".join(trung), ", ".join(sorted({self.da_dung[x] for x in trung})))
                        if any("NQ04.5.k2.a" in self.da_dung[x] for x in trung):
                            note += "; cần xác nhận (ví dụ tại NQ04.4.k2 vẫn áp dụng điểm b khoản 1 Điều 52 khi tổng trị giá 500 triệu)"
                        break
                    thanh_phan = self._thanh_phan(ents)
                    if thanh_phan:
                        note = "cần xác nhận: thành phần %s đã dùng ở %s (xem %s)" % (
                            ", ".join(thanh_phan), ", ".join(sorted({self.da_dung[x] for x in thanh_phan})), e["tu"])
        if self.ngay and n.get("hieu_luc_tu") and not nid.startswith("NQ04") and self.ngay < parse_date(n["hieu_luc_tu"]):
            note += " | CẢNH BÁO: quy định có hiệu lực từ %s, sau ngày phạm tội; có thể phải áp dụng bản cũ (ngoài đồ thị)" % n["hieu_luc_tu"]
        self._step(trace, depth, nid, "⇒ " + nid, v, note.strip(" |"))
        return v

    def _entities(self, e, out=None):
        out = [] if out is None else out
        if isinstance(e, dict):
            for k in ("VA", "HOAC", "MOT_TRONG"):
                if k in e:
                    for x in e[k]:
                        self._entities(x, out)
            if "KHONG" in e:
                self._entities(e["KHONG"], out)
            if "co" in e:
                out.append(e["co"])
            if "ton_tai" in e:
                out.append(e["ton_tai"])
            if "goi" in e and e["goi"] in self.g.nodes:
                bt = (self.g.nodes[e["goi"]].get("bieu_thuc") or {}).get("dieu_kien")
                if bt and len(out) < 50:
                    self._entities(bt, out)
        return out

    def _thanh_phan(self, ents):
        """Thực thể đã dùng là thành phần định nghĩa của thực thể trong node (vd đã bị kết án ⊂ tái phạm)."""
        res = []
        for x in ents:
            node = (self.g.nodes.get(x) or {}).get("suy_ra_theo")
            if node:
                bt = (self.g.nodes[node].get("bieu_thuc") or {}).get("dieu_kien")
                for y in self._entities(bt or {}):
                    if y in self.da_dung and y not in res:
                        res.append(y)
        return res

    def _title(self, n):
        t = n.get("nguyen_van") or n.get("tieu_de") or ""
        return "%s — %s" % (n.get("vi_tri", n["id"]), t[:110] + ("…" if len(t) > 110 else ""))

    # ------------------------------------------------------------ hàm
    def ham(self, e, inst, depth, trace):
        name = e["ham"]
        if name == "chua_xoa_an_tich":
            return self.chua_xoa_an_tich(inst, depth + 1, trace)
        if name == "khung_duy_nhat_hoac_nhe_nhat":
            if not self.khoan:
                return CHUA_RO, "chưa xác định khung đang xét"
            d = self.g.nodes[self.khoan]["dieu"]
            ks = self.g.khung(d)
            ms = sorted((self.g.hang_cua_khoan(k)[1] or 0, k) for k in ks)
            ok = len(ks) == 1 or (ms and ms[0][1] == self.khoan)
            return (DUNG if ok else SAI), "khung của %s: %s" % (d, [k for _, k in ms])
        if name in ("tong_hop_cung_loai", "tong_hop_ctkgg_va_tu", "nang_nhat_la"):
            hps = self.sl.get("hinh_phat_cac_toi")
            if not hps:
                return CHUA_RO, "phiếu thiếu so_lieu.hinh_phat_cac_toi"
            loai = {h["loai"] for h in hps}
            if name == "tong_hop_cung_loai":
                return (DUNG if len(loai) == 1 and loai <= {"tu", "cai_tao_khong_giam_giu"} else SAI), "loại: %s" % sorted(loai)
            if name == "tong_hop_ctkgg_va_tu":
                return (DUNG if loai == {"tu", "cai_tao_khong_giam_giu"} else SAI), "loại: %s" % sorted(loai)
            return (DUNG if e.get("loai") in loai else SAI), "loại: %s" % sorted(loai)
        if name == "hieu_giam_nhe_tang_nang":
            d51 = ["BLHS.51.k1." + x for x in "a b c d đ e g h i k l m n o p q r s t u v x".split()]
            d52 = ["BLHS.52.k1." + x for x in "a b c d đ e g h i k l m n o p".split()]
            t = []
            g1 = [self.eval_node(x, None, depth + 2, t) for x in d51]
            g2 = [self.eval_node(x, None, depth + 2, t) for x in d52 + ["BLHS.51.k2"]]
            gn_d, gn_u = g1.count(DUNG), g1.count(CHUA_RO)
            k2 = g2[-1]
            tn_d, tn_u = g2[:-1].count(DUNG), g2[:-1].count(CHUA_RO)
            tong_gn_min = gn_d + (1 if k2 == DUNG else 0)
            tong_gn_max = gn_d + gn_u + (1 if k2 != SAI else 0)
            if gn_d >= 2 and tong_gn_min - (tn_d + tn_u) >= 2:
                v = DUNG
            elif gn_d + gn_u < 2 or tong_gn_max - tn_d < 2:
                v = SAI
            else:
                v = CHUA_RO
            return v, "giảm nhẹ k1: đúng %d/chưa rõ %d; giảm nhẹ k2: %s; tăng nặng: đúng %d/chưa rõ %d" % (gn_d, gn_u, TEN_GT[k2], tn_d, tn_u)
        return CHUA_RO, "hàm chưa cài: %s" % name

    def chua_xoa_an_tich(self, inst, depth, trace):
        """TT:chua_xoa_an_tich cho một bản ghi SK:da_bi_ket_an (Điều 69 k2, 70, 71, 73)."""
        if inst is None:
            recs = self.ban_ghi("SK:da_bi_ket_an")
            if recs is None:
                return CHUA_RO, "phiếu không ghi SK:da_bi_ket_an"
            vals = [self.chua_xoa_an_tich(r, depth, trace)[0] for r in recs]
            return OR(vals), "trên %d bản ghi" % len(recs)
        if "da_duoc_xoa_an_tich" in inst:
            return NOT(self._bool(inst["da_duoc_xoa_an_tich"])), "bản ghi ghi rõ da_duoc_xoa_an_tich"
        # Điều 69 k2: không bị coi là có án tích
        if self.eval_node("BLHS.69.k2", inst, depth, trace) == DUNG:
            return SAI, "không bị coi là có án tích (Điều 69 k2)"
        chuong, _ = self.chuong_ban_ghi(inst)
        dieu = "BLHS.71" if chuong in (13, 26) else "BLHS.70"
        if chuong is None:
            dieu = "BLHS.70"
        han = None
        for x in "abcd":
            if self.eval_node("%s.k2.%s" % (dieu, x), inst, depth, trace) == DUNG:
                han = self.g.nodes["%s.k2.%s" % (dieu, x)]["bieu_thuc"]["he_qua"]["nam"]
                han_node = "%s.k2.%s" % (dieu, x)
                break
        if han is None:
            return CHUA_RO, "không xác định được thời hạn (%s k2): thiếu hình phạt đã tuyên (Điều 73 k1)" % dieu
        # mốc bắt đầu tính
        start = None
        if inst.get("ngay_chap_hanh_xong"):
            start = parse_date(inst["ngay_chap_hanh_xong"])
        elif inst.get("ngay_het_thoi_hieu_thi_hanh"):
            start = parse_date(inst["ngay_het_thoi_hieu_thi_hanh"])
        if start is not None:
            het = add_months(start, han * 12)
            if inst.get("ngay_xong_hp_bo_sung") and han_node[-1] in "abc":
                bs = parse_date(inst["ngay_xong_hp_bo_sung"])
                if bs > het:
                    het = bs  # Điều 70 k2 đoạn cuối
            if self.ngay is None:
                return CHUA_RO, "thiếu ngay_pham_toi để so với ngày hết thời hạn %s" % het
            elapsed_ok = self.ngay >= het
            moc = "hết thời hạn %d năm (%s) vào %s; ngày phạm tội mới %s" % (han, han_node, het, self.ngay)
        elif inst.get("thang_tu_khi_chap_hanh_xong") is not None:
            elapsed_ok = inst["thang_tu_khi_chap_hanh_xong"] >= han * 12
            moc = "%s tháng từ khi chấp hành xong, thời hạn %d năm (%s)" % (inst["thang_tu_khi_chap_hanh_xong"], han, han_node)
        else:
            return CHUA_RO, "thiếu ngày chấp hành xong hình phạt chính (ngay_chap_hanh_xong / thang_tu_khi_chap_hanh_xong)"
        if not elapsed_ok:
            return DUNG, "chưa đủ thời hạn: " + moc
        if dieu == "BLHS.71":
            return CHUA_RO, "đã đủ thời hạn nhưng Điều 71 cần quyết định của Tòa án: " + moc
        bs = inst.get("da_chap_hanh_xong_hp_bo_sung")
        if bs is False:
            return DUNG, "chưa chấp hành xong hình phạt bổ sung/quyết định khác (Điều 70 k2): " + moc
        if bs is None:
            return SAI, "đã đủ thời hạn: %s (giả định đã chấp hành xong hình phạt bổ sung và quyết định khác của bản án — cần xác nhận)" % moc
        return SAI, "đã đủ thời hạn: " + moc

    # ------------------------------------------------------------ phân tích một tội
    def phan_tich_toi(self, dieu):
        g = self.g
        self.toi = dieu
        out = {"toi": dieu, "ten": g.nodes[dieu]["tieu_de"], "khung": [], "canh_bao": self.canh_bao}
        trace = []
        cau_thanh = self.eval_node(dieu, None, 0, trace)
        out["cau_thanh_co_ban"] = cau_thanh
        out["trace_cau_thanh"] = trace
        res = []
        for k in g.khung(dieu):
            self.khoan = k
            t = []
            v = self.eval_node(k, None, 0, t)
            h, m = g.hang_cua_khoan(k)
            res.append({"khoan": k, "vi_tri": g.nodes[k]["vi_tri"], "ket_qua": v, "muc_cao_nhat_nam": m, "hang_loai_toi": h,
                        "he_qua": g.nodes[k]["bieu_thuc"]["he_qua"], "trace": t})
        res.sort(key=lambda r: r["muc_cao_nhat_nam"] or 0)
        out["khung"] = res
        dung = [r for r in res if r["ket_qua"] == DUNG]
        chon = dung[-1] if dung else None
        out["khung_ap_dung"] = chon["khoan"] if chon else None
        out["nhanh_chua_ro"] = [r["khoan"] for r in res if r["ket_qua"] == CHUA_RO and (not chon or (r["muc_cao_nhat_nam"] or 0) > (chon["muc_cao_nhat_nam"] or 0))]
        out["pham_toi"] = DUNG if chon else (CHUA_RO if out["nhanh_chua_ro"] else SAI)
        # sổ đã dùng: chạy lại khung được chọn (và khoản 1 nếu đúng) có ghi
        if chon:
            for k in [chon["khoan"]] + ([res[0]["khoan"]] if res and res[0]["ket_qua"] == DUNG and res[0] is not chon else []):
                self.khoan = k
                self.ghi = set()
                self.eval_node(k, None, 0, [])
                for x in self.ghi:
                    self.da_dung.setdefault(x, k)
                self.ghi = None
            # NQ04.5.k2.a: tình tiết định khung ở khoản khác (thấp hơn) cũng đúng thì không coi là tăng nặng
            for r in res:
                if r["ket_qua"] == DUNG and r is not chon and r is not res[0]:
                    self.khoan = r["khoan"]
                    self.ghi = set()
                    self.eval_node(r["khoan"], None, 0, [])
                    for x in self.ghi:
                        self.da_dung.setdefault(x, "%s (theo NQ04.5.k2.a)" % r["khoan"])
                    self.ghi = None
            self.khoan = chon["khoan"]
        out["so_da_dung"] = self.da_dung
        # quy định chung
        chung = []
        for nid in ["BLHS.12.k1", "BLHS.12.k2", "BLHS.53.k1", "BLHS.53.k2"] + \
                   ["BLHS.52.k1." + x for x in "a b c d đ e g h i k l m n o p".split()] + \
                   ["BLHS.51.k1." + x for x in "a b c d đ e g h i k l m n o p q r s t u v x".split()] + \
                   ["BLHS.51.k2", "BLHS.54.k1", "BLHS.54.k2", "BLHS.54.k3", "BLHS.65.k1", "BLTTHS.155.k1"]:
            t = []
            v = self.eval_node(nid, None, 0, t)
            chung.append({"node": nid, "vi_tri": g.nodes[nid]["vi_tri"], "ket_qua": v,
                          "he_qua": (g.nodes[nid].get("bieu_thuc") or {}).get("he_qua"), "trace": t})
        out["quy_dinh_chung"] = chung
        if chon:
            kn = [e for e in g.out.get(chon["khoan"], []) if e["quan_he"] == "SUY_RA"]
            out["loai_toi"] = {"khai_niem": kn[0]["den"], "theo": kn[0]["theo"], "muc_cao_nhat_nam": kn[0]["muc_cao_nhat_nam"]} if kn else None
        return out


# ====================================================================== in
MAX_SAU = [99]


def in_trace(trace, indent="    "):
    for s in trace:
        if s["sau"] > MAX_SAU[0]:
            continue
        kq = TEN_GT.get(s["ket_qua"], "") if s["ket_qua"] else ""
        line = indent + "  " * s["sau"] + ("[%s] " % kq if kq else "") + s["dieu_kien"]
        if s.get("ghi_chu"):
            line += "  — " + s["ghi_chu"]
        print(line)


def tong_hop(facts):
    """Điều 55 k1 a, b, c, d, đ cho danh sách hình phạt chính đã tuyên."""
    hps = facts.get("so_lieu", {}).get("hinh_phat_cac_toi") or []
    loai = [h["loai"] for h in hps]
    steps = []
    if "tu_hinh" in loai:
        return {"hinh_phat_chung": "tu_hinh", "can_cu": "BLHS.55.k1.d"}
    if "tu_chung_than" in loai:
        return {"hinh_phat_chung": "tu_chung_than", "can_cu": "BLHS.55.k1.c"}
    tu = sum(h.get("thang", 0) for h in hps if h["loai"] == "tu")
    ct = sum(h.get("thang", 0) for h in hps if h["loai"] == "cai_tao_khong_giam_giu")
    tien = sum(h.get("dong", 0) for h in hps if h["loai"] == "tien")
    res = {}
    if tu and ct:
        steps.append("BLHS.55.k1.b: %d tháng cải tạo không giam giữ → %.2f tháng tù (3 ngày = 1 ngày)" % (ct, ct / 3.0))
        tu = tu + ct / 3.0
        ct = 0
    if tu:
        res["tu_thang"] = min(tu, 360)
        steps.append("BLHS.55.k1.a: cộng tù = %.2f tháng, trần 30 năm (360 tháng) → %.2f" % (tu, res["tu_thang"]))
    if ct:
        res["cai_tao_khong_giam_giu_thang"] = min(ct, 36)
        steps.append("BLHS.55.k1.a: cộng cải tạo không giam giữ = %d tháng, trần 03 năm → %d" % (ct, res["cai_tao_khong_giam_giu_thang"]))
    if tien:
        res["tien_dong"] = tien
        steps.append("BLHS.55.k1.đ: phạt tiền không tổng hợp với hình phạt khác; cộng tiền = %d" % tien)
    res["buoc"] = steps
    return res


def chua_dat(g, kid):
    """Điều 57 k3: mức tối đa khi phạm tội chưa đạt, theo khung kid."""
    hq = g.nodes[kid]["bieu_thuc"]["he_qua"]
    loai = {o["hinh_phat"] for o in hq["lua_chon"]}
    if loai & {"tu_chung_than", "tu_hinh"}:
        return {"tu_toi_da_thang": 240, "can_cu": "BLHS.57.k3", "ly_do": "khung có tù chung thân/tử hình → tù không quá 20 năm"}
    mx = max(o.get("max_thang", 0) for o in hq["lua_chon"] if o["hinh_phat"] == "tu") if "tu" in loai else 0
    return {"tu_toi_da_thang": mx * 3 / 4.0, "can_cu": "BLHS.57.k3", "ly_do": "3/4 của %d tháng" % mx}


def main(argv=None):
    ap = argparse.ArgumentParser(description="Chạy biểu thức lớp 3 trên phiếu sự kiện.")
    ap.add_argument("--su-kien", required=True, help="file JSON phiếu sự kiện")
    ap.add_argument("--toi", help="id Điều tội để phân tích đầy đủ, vd BLHS.173")
    ap.add_argument("--node", action="append", help="id node để chạy riêng (lặp được)")
    ap.add_argument("--ban-ghi", type=int, help="chỉ số bản ghi SK:da_bi_ket_an dùng làm @ khi chạy --node")
    ap.add_argument("--khoan", help="đặt khoan_dang_xet (ngữ cảnh khung) khi chạy --node")
    ap.add_argument("--tong-hop", action="store_true", help="Điều 55: tổng hợp so_lieu.hinh_phat_cac_toi")
    ap.add_argument("--chua-dat", help="Điều 57 k3: mức tối đa khi chưa đạt cho khoản khung")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--gon", action="store_true", help="không in chuỗi lập luận của quy định chung cho kết quả SAI")
    ap.add_argument("--sau", type=int, default=99, help="chỉ in chuỗi lập luận tới độ sâu này")
    ap.add_argument("--do-thi", help="đường dẫn do-thi.json")
    a = ap.parse_args(argv)
    MAX_SAU[0] = a.sau
    g = DoThi(a.do_thi)
    facts = json.load(open(a.su_kien, encoding="utf-8"))
    bc = BoChay(g, facts)
    if a.khoan:
        bc.khoan = a.khoan
        bc.toi = g.nodes[a.khoan]["dieu"]
    if a.tong_hop:
        print(json.dumps(tong_hop(facts), ensure_ascii=False, indent=1))
        return 0
    if a.chua_dat:
        print(json.dumps(chua_dat(g, a.chua_dat), ensure_ascii=False, indent=1))
        return 0
    if a.toi:
        out = bc.phan_tich_toi(a.toi)
        if a.json:
            print(json.dumps(out, ensure_ascii=False, indent=1))
            return 0
        print("=== %s — %s" % (a.toi, out["ten"]))
        for w in out["canh_bao"]:
            print("CẢNH BÁO:", w)
        print("Cấu thành cơ bản (hành vi + đối tượng): %s" % TEN_GT[out["cau_thanh_co_ban"]])
        in_trace(out["trace_cau_thanh"])
        print("\n--- Các khung (thấp → cao)")
        for r in out["khung"]:
            print("* %s: %s  (mức cao nhất %s năm, hạng %s)" % (r["vi_tri"], TEN_GT[r["ket_qua"]], r["muc_cao_nhat_nam"], r["hang_loai_toi"]))
            in_trace(r["trace"])
        print("\n--- Kết luận định khung")
        print("Phạm tội: %s" % TEN_GT[out["pham_toi"]])
        print("Khung áp dụng: %s" % (out["khung_ap_dung"] or "không có khung nào ĐÚNG"))
        if out["nhanh_chua_ro"]:
            print("Nhánh chưa rõ (khung cao hơn, cần thêm sự kiện): %s" % ", ".join(out["nhanh_chua_ro"]))
        if out.get("loai_toi"):
            print("Loại tội: %s (theo %s, mức cao nhất %s năm)" % (out["loai_toi"]["khai_niem"], out["loai_toi"]["theo"], out["loai_toi"]["muc_cao_nhat_nam"]))
        print("Sổ đã dùng (dấu hiệu định tội/định khung): %s" % (", ".join("%s@%s" % kv for kv in out["so_da_dung"].items()) or "trống"))
        print("\n--- Quy định chung")
        for r in out["quy_dinh_chung"]:
            print("* %s: %s %s" % (r["vi_tri"], TEN_GT[r["ket_qua"]], json.dumps(r["he_qua"], ensure_ascii=False) if r["he_qua"] and r["ket_qua"] != SAI else ""))
            if not (a.gon and r["ket_qua"] == SAI):
                in_trace(r["trace"])
            elif r["trace"] and r["trace"][-1].get("ghi_chu"):
                print("    " + r["trace"][-1]["ghi_chu"])
        return 0
    for nid in a.node or []:
        inst = None
        if a.ban_ghi is not None:
            inst = bc.ban_ghi("SK:da_bi_ket_an")[a.ban_ghi]
        t = []
        v = bc.eval_node(nid, inst, 0, t)
        if a.json:
            print(json.dumps({"node": nid, "ket_qua": v, "trace": t}, ensure_ascii=False, indent=1))
        else:
            print("=== %s: %s" % (nid, TEN_GT[v]))
            in_trace(t)
    return 0


if __name__ == "__main__":
    sys.exit(main())
