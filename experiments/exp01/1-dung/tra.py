#!/usr/bin/env python3
"""Tra cứu đồ thị exp01 (chỉ thư viện chuẩn).

Các bước (dùng riêng hoặc gộp bằng lệnh `hoi`):
  (a) khop   : khớp câu chữ đời thường với cach_goi_khac/mau/ten → id thực thể (và tội).
  (b) nguoc  : từ thực thể đi ngược về khoản/điểm có bộ ba nhắc tới nó.
  (c) mo-rong: mở rộng theo THUOC (lên điều), DAN_CHIEU, dinh_nghia_tai, CO_KHUNG, goi,
               HUONG_DAN; kèm danh sách điều ap_dung_chung.
  (d) lọc theo hành vi chính (co_hanh_vi của khoản CAU_THANH) khi biết hành vi.
  (e) xem    : in nguyên văn + vị trí.
  (f) tim    : tìm từ khóa trên nguyên văn.

Ví dụ:
  python3 tra.py khop "lấy trộm điện thoại của người chạy xe ôm"
  python3 tra.py nguoc HV:trom_cap
  python3 tra.py mo-rong BLHS.173.k1.b
  python3 tra.py hoi "lấy trộm điện thoại 1,8 triệu, từng đi tù vì lạm dụng tín nhiệm"
  python3 tra.py xem BLHS.173.k1 BLHS.52.k1.h
  python3 tra.py tim "phương tiện kiếm sống"
Thêm --json để lấy kết quả máy đọc.
"""
import argparse
import json
import os
import re
import sys
import unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))
_G = {}


def nfc(s):
    return unicodedata.normalize("NFC", s or "").replace("\xa0", " ")


def chuan(s):
    return re.sub(r"\s+", " ", nfc(s).lower()).strip()


def do_thi(path=None):
    path = path or os.path.join(HERE, "do-thi.json")
    if path in _G:
        return _G[path]
    raw = json.load(open(path, encoding="utf-8"))
    g = {"nodes": {n["id"]: n for n in raw["nodes"]}, "out": {}, "inc": {}}
    for e in raw["edges"]:
        g["out"].setdefault(e["tu"], []).append(e)
        g["inc"].setdefault(e["den"], []).append(e)
    _G[path] = g
    return g


# ---------------------------------------------------------------- (a)
def khop_thuc_the(text, g=None):
    """Trả danh sách {id, loai, cum, do_dai} sắp theo cụm khớp dài nhất.
    Khớp theo ranh giới từ; cụm bị cụm dài hơn của thực thể khác che hết thì bỏ."""
    g = g or do_thi()
    t = " " + re.sub(r"[^\w%]+", " ", chuan(text)) + " "
    hits = []
    for nid, n in g["nodes"].items():
        if n["loai"] not in ("ThucThe", "Toi"):
            continue
        cums = [n.get("ten", "")] + list(n.get("goi_khac") or []) + list(n.get("mau") or [])
        best = None
        for c in cums:
            cc = re.sub(r"[^\w%]+", " ", chuan(c)).strip()
            if len(cc) < 3:
                continue
            i = t.find(" " + cc + " ")
            if i >= 0 and (best is None or len(cc) > len(best[0])):
                best = (cc, i)
        if best:
            hits.append({"id": nid, "loai": n["loai"], "ten": n.get("ten"), "cum": best[0],
                         "vi_tri_chu": (best[1], best[1] + len(best[0])), "do_dai": len(best[0])})
    # bỏ cụm nằm trọn trong cụm dài hơn của thực thể khác (vd "trộm" trong "trộm cắp")
    keep = []
    for h in hits:
        a, b = h["vi_tri_chu"]
        che = any(o is not h and o["do_dai"] > h["do_dai"] and o["vi_tri_chu"][0] <= a and b <= o["vi_tri_chu"][1]
                  and o["loai"] == h["loai"] for o in hits)
        if not che:
            keep.append(h)
    keep.sort(key=lambda h: (-h["do_dai"], h["id"]))
    for h in keep:
        del h["vi_tri_chu"]
    return keep


def toi_sang_thuc_the(toi_ids, g=None):
    """Toi → Dieu (LA_TOI) → hành vi chính."""
    g = g or do_thi()
    out = []
    for t in toi_ids:
        for e in g["out"].get(t, []) + g["inc"].get(t, []):
            if e["quan_he"] == "LA_TOI":
                d = e["tu"] if e["den"] == t else e["den"]
                out.extend(hanh_vi_chinh(d, g))
    return sorted(set(out))


# ---------------------------------------------------------------- (b)
TRIPLET = {"yeu_cau", "doi_tuong", "co_hanh_vi", "nan_nhan_la", "chu_the_la", "dung_khai_niem"}


def ho_hang(ent, g=None):
    """Thực thể liên quan 1 bước qua la_dang_cua / la_loai_cua / la_trang_thai_cua (cả hai chiều)."""
    g = g or do_thi()
    out = {}
    for e in g["out"].get(ent, []):
        if e["quan_he"] in ("la_dang_cua", "la_loai_cua", "la_trang_thai_cua", "ve_hanh_vi", "thuoc_ve"):
            out[e["den"]] = "%s %s %s" % (ent, e["quan_he"], e["den"])
    for e in g["inc"].get(ent, []):
        if e["quan_he"] in ("la_dang_cua", "la_loai_cua", "la_trang_thai_cua"):
            out[e["tu"]] = "%s %s %s" % (e["tu"], e["quan_he"], ent)
    return out


def nguoc_ve_node(ents, g=None, ho=True):
    """Trả {node_id: [lý do]} các khoản/điểm có bộ ba trỏ tới thực thể."""
    g = g or do_thi()
    res = {}
    todo = {x: "khớp trực tiếp" for x in ents}
    if ho:
        for x in list(ents):
            for y, why in ho_hang(x, g).items():
                todo.setdefault(y, "họ hàng: " + why)
    for ent, why in todo.items():
        for e in g["inc"].get(ent, []):
            if e["quan_he"] in TRIPLET:
                res.setdefault(e["tu"], []).append("%s %s %s (%s)" % (e["tu"], e["quan_he"], ent, why))
            elif e["quan_he"] == "dinh_nghia_tai":
                pass
        for e in g["out"].get(ent, []):
            if e["quan_he"] == "dinh_nghia_tai":
                res.setdefault(e["den"], []).append("%s dinh_nghia_tai %s (%s)" % (ent, e["den"], why))
    return res


# ---------------------------------------------------------------- (c)
def _goi(e, out):
    if isinstance(e, dict):
        if "goi" in e:
            out.append(e["goi"])
        if "dem_dung" in e:
            out.extend(e["dem_dung"])
        for v in e.values():
            if isinstance(v, (dict, list)):
                _goi(v, out)
    elif isinstance(e, list):
        for x in e:
            _goi(x, out)
    return out


def dieu_cua(nid, g=None):
    g = g or do_thi()
    n = g["nodes"].get(nid, {})
    return n.get("dieu") or (nid if n.get("loai") == "Dieu" else None)


def mo_rong(nodes, g=None, sau=1):
    """nodes: list hoặc {id: lý do}. Trả {id: [lý do]} gồm cả node gốc."""
    g = g or do_thi()
    res = {k: (list(v) if isinstance(v, list) else ["gốc"]) for k, v in (nodes.items() if isinstance(nodes, dict) else ((x, ["gốc"]) for x in nodes))}
    frontier = list(res)
    for _ in range(sau):
        new = []

        def add(x, why):
            if x not in res:
                res[x] = []
                new.append(x)
            if why not in res[x]:
                res[x].append(why)

        for nid in frontier:
            n = g["nodes"].get(nid)
            if not n:
                continue
            # lên khoản/điều
            if n.get("loai") == "Diem" and n.get("khoan"):
                add(n["khoan"], "%s THUOC %s" % (nid, n["khoan"]))
            d = n.get("dieu")
            if d:
                add(d, "%s THUOC %s" % (nid, d))
                # các khung của điều tội
                for e in g["out"].get(d, []):
                    if e["quan_he"] == "CO_KHUNG":
                        add(e["den"], "%s CO_KHUNG %s" % (d, e["den"]))
            for e in g["out"].get(nid, []):
                if e["quan_he"] == "DAN_CHIEU" and not e.get("ngoai_pham_vi"):
                    add(e["den"], "%s DAN_CHIEU %s" % (nid, e["den"]))
                if e["quan_he"] == "DAN_CHIEU" and e.get("ngoai_pham_vi"):
                    add(e["den"], "%s DAN_CHIEU %s (ngoài phạm vi đồ thị)" % (nid, e["den"]))
                if e["quan_he"] in TRIPLET:
                    for e2 in g["out"].get(e["den"], []):
                        if e2["quan_he"] == "dinh_nghia_tai":
                            add(e2["den"], "%s dinh_nghia_tai %s (thực thể trong %s)" % (e["den"], e2["den"], nid))
                    sr = g["nodes"].get(e["den"], {}).get("suy_ra_theo")
                    if sr:
                        add(sr, "%s suy_ra_theo %s" % (e["den"], sr))
            for x in _goi((n.get("bieu_thuc") or {}).get("dieu_kien"), []):
                add(x, "%s goi %s" % (nid, x))
            # hướng dẫn trỏ vào node hoặc điều của nó
            for t in [nid, n.get("khoan") if n.get("loai") == "Diem" else None, d]:
                for e in g["inc"].get(t or "", []):
                    if e["quan_he"] == "HUONG_DAN":
                        add(e["tu"], "%s HUONG_DAN %s" % (e["tu"], t))
        frontier = new
    return res


def ap_dung_chung(g=None):
    g = g or do_thi()
    return [nid for nid, n in g["nodes"].items() if n.get("ap_dung_chung")]


# ---------------------------------------------------------------- (d)
def hanh_vi_chinh(dieu, g=None):
    """H6: hành vi chính = co_hanh_vi của khoản CAU_THANH (bộ ba tu_cau_thanh_co_ban)."""
    g = g or do_thi()
    out = []
    for nid in [dieu] + [e["den"] for e in g["out"].get(dieu, []) if e["quan_he"] == "CO_KHUNG"]:
        for e in g["out"].get(nid, []):
            if e["quan_he"] == "co_hanh_vi" and (e.get("tu_cau_thanh_co_ban") or "CAU_THANH" in (g["nodes"][nid].get("vai_tro") or [])):
                out.append(e["den"])
    return sorted(set(out))


def loc_hanh_vi(res, hv, g=None):
    """Giữ node thuộc điều tội có hành vi chính trong hv (tính cả họ hàng 1 bước);
    node không thuộc điều tội nào (quy định chung, NQ04, BLTTHS) luôn giữ."""
    g = g or do_thi()
    hv = set(hv)
    for x in list(hv):   # chỉ thêm dạng con (X la_dang_cua / la_loai_cua hv), không thêm hành vi cha
        hv |= {e["tu"] for e in g["inc"].get(x, []) if e["quan_he"] in ("la_dang_cua", "la_loai_cua")}
    out = {}
    for nid, why in res.items():
        d = dieu_cua(nid, g)
        chinh = hanh_vi_chinh(d, g) if d else []
        if not chinh or hv & set(chinh):
            out[nid] = why
    return out


# ---------------------------------------------------------------- (e)
def xem(nid, g=None, day_du=False):
    g = g or do_thi()
    n = g["nodes"].get(nid)
    if not n:
        return "%s: ngoài đồ thị" % nid
    if n.get("ngoai_pham_vi"):
        return "%s: ngoài đồ thị (điều ngoài phạm vi, chỉ có node giữ chỗ)" % nid
    if n.get("khong_co_trong_bo_nguon"):
        return "%s: không có nguyên văn trong bộ nguồn (%s)" % (nid, n.get("ly_do", "đã bãi bỏ"))
    if n["loai"] == "Dieu":
        txt = n.get("toan_van") if day_du else "Điều %s. %s" % (n.get("so"), n.get("tieu_de", ""))
    elif n["loai"] in ("ThucThe", "Toi"):
        return "%s [%s] %s; gọi khác: %s" % (nid, n["loai"], n.get("ten"), ", ".join(n.get("goi_khac") or []))
    else:
        parts = [n.get("nguyen_van", "")]
        parts += n.get("doan_tiep") or []
        if day_du:
            parts += n.get("vi_du") or []
        txt = "\n".join(parts)
    s = "[%s] %s\n%s" % (n.get("vi_tri", nid), " (vai trò: %s)" % ", ".join(n.get("vai_tro") or []) if n.get("vai_tro") else "", txt)
    if n.get("sua_doi"):
        s += "\n  (sửa đổi: %s)" % "; ".join(x.get("ghi_chu", "") for x in n["sua_doi"])
    return s


# ---------------------------------------------------------------- (f)
def tim_chu(q, g=None, gioi_han=30):
    g = g or do_thi()
    toks = [t for t in chuan(q).split() if t]
    cum = chuan(q)
    out = []
    for nid, n in g["nodes"].items():
        if n["loai"] not in ("Khoan", "Diem", "HuongDan", "Dieu"):
            continue
        txt = n.get("nguyen_van") or ("%s" % n.get("tieu_de", ""))
        txt_all = chuan(" ".join([txt] + (n.get("doan_tiep") or []) + (n.get("vi_du") or [])))
        if all(t in txt_all for t in toks):
            diem = 2 if cum in txt_all else 1
            out.append({"id": nid, "vi_tri": n.get("vi_tri"), "khop_ca_cum": diem == 2, "trich": txt[:200]})
    out.sort(key=lambda x: (not x["khop_ca_cum"], x["id"]))
    return out[:gioi_han]


# ---------------------------------------------------------------- gộp
def hoi(text, g=None, sau=1):
    g = g or do_thi()
    hits = khop_thuc_the(text, g)
    ents = [h["id"] for h in hits if h["loai"] == "ThucThe"]
    toi = [h["id"] for h in hits if h["loai"] == "Toi"]
    hv = [x for x in ents if x.startswith("HV:")]
    hv_toi = toi_sang_thuc_the(toi, g)
    ents += [x for x in hv_toi if x not in ents]
    if not hv:   # tên tội chỉ dùng để lọc khi câu không nêu hành vi trực tiếp
        hv = hv_toi
    base = nguoc_ve_node(ents, g)
    res = mo_rong(base, g, sau=sau)
    if hv:
        res = loc_hanh_vi(res, hv, g)
    return {"khop": hits, "thuc_the": ents, "hanh_vi": hv, "node": res,
            "ap_dung_chung": ap_dung_chung(g)}


def _sx(ids):
    def key(x):
        return [(0, int(p)) if p.isdigit() else (1, p) for p in re.split(r"[.]", x)]
    return sorted(ids, key=key)


def main(argv=None):
    ap = argparse.ArgumentParser(description="Tra cứu đồ thị exp01", formatter_class=argparse.RawDescriptionHelpFormatter, epilog=__doc__)
    ap.add_argument("lenh", choices=["khop", "nguoc", "mo-rong", "hoi", "xem", "tim", "hanh-vi", "thuc-the"])
    ap.add_argument("doi_so", nargs="*")
    ap.add_argument("--sau", type=int, default=1, help="số bước mở rộng (mặc định 1)")
    ap.add_argument("--day-du", action="store_true", help="in toàn văn điều / cả ví dụ")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--do-thi")
    a = ap.parse_args(argv)
    g = do_thi(a.do_thi)
    arg = " ".join(a.doi_so)
    if a.lenh == "khop":
        r = khop_thuc_the(arg, g)
        if a.json:
            print(json.dumps(r, ensure_ascii=False, indent=1))
        else:
            for h in r:
                print("%-45s «%s»  %s" % (h["id"], h["cum"], h["ten"]))
    elif a.lenh == "nguoc":
        r = nguoc_ve_node(a.doi_so, g)
        if a.json:
            print(json.dumps(r, ensure_ascii=False, indent=1))
        else:
            for nid in _sx(r):
                print("%-22s %s" % (nid, " | ".join(r[nid])))
    elif a.lenh == "mo-rong":
        r = mo_rong(a.doi_so, g, a.sau)
        if a.json:
            print(json.dumps(r, ensure_ascii=False, indent=1))
        else:
            for nid in _sx(r):
                print("%-22s %s" % (nid, " | ".join(r[nid])))
    elif a.lenh == "hanh-vi":
        for d in a.doi_so:
            print(d, hanh_vi_chinh(d, g))
    elif a.lenh == "hoi":
        r = hoi(arg, g, a.sau)
        if a.json:
            print(json.dumps(r, ensure_ascii=False, indent=1))
            return
        print("== (a) Khớp thực thể")
        for h in r["khop"]:
            print("  %-42s «%s»" % (h["id"], h["cum"]))
        print("== Hành vi chính dùng để lọc: %s" % (", ".join(r["hanh_vi"]) or "(không có — không lọc)"))
        print("== (b–d) %d node liên quan" % len(r["node"]))
        for nid in _sx(r["node"]):
            print("  %-22s %s" % (nid, r["node"][nid][0]))
        print("== Điều áp dụng chung (luôn xét): %s" % ", ".join(r["ap_dung_chung"]))
        print("== (e) Nguyên văn")
        for nid in _sx(r["node"]):
            if g["nodes"].get(nid, {}).get("loai") in ("Khoan", "Diem", "HuongDan"):
                print(xem(nid, g, a.day_du))
    elif a.lenh == "xem":
        for nid in a.doi_so:
            print(xem(nid, g, a.day_du))
            print()
    elif a.lenh == "thuc-the":
        # danh sách thực thể (lọc theo loại: HV DT CT SK TT TC KN); dùng để viết phiếu sự kiện
        loai = set(a.doi_so)
        for nid, n in sorted(g["nodes"].items()):
            if n["loai"] != "ThucThe" or (loai and n["loai_thuc_the"] not in loai):
                continue
            flag = n["nguon"] + (", suy ra được" if n.get("suy_ra_duoc") else "") + (", định tính" if n.get("dinh_tinh") else "")
            tt = ("; thuộc tính: " + ", ".join(n["thuoc_tinh"])) if n.get("thuoc_tinh") else ""
            print("| `%s` | %s | %s%s |" % (nid, n["ten"], flag, tt))
    elif a.lenh == "tim":
        r = tim_chu(arg, g)
        if a.json:
            print(json.dumps(r, ensure_ascii=False, indent=1))
        else:
            for x in r:
                print("%s%-22s %s" % ("*" if x["khop_ca_cum"] else " ", x["id"], x["trich"][:140]))


if __name__ == "__main__":
    main()
