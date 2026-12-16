"""Bộ dựng biểu thức điều kiện (lớp 3) và trích số bằng regex.

Biểu thức là JSON. Các dạng nút (xem HUONG-DAN.md, mục "Ngôn ngữ biểu thức"):
  {"VA": [...]}, {"HOAC": [...]}, {"MOT_TRONG": [...]}, {"KHONG": x}
  {"co": "<thực thể>", "vai": "bi_hai|nguoi_pham_toi"}   có/không có sự kiện
  {"so": "<biến hoặc @thuộc tính>", "tu": a, "tren": a, "duoi": b, "den": b}
  {"dem": "<biến danh sách>", "tu":..,"den":..,"duoi":.., "it_nhat": n}
  {"bang": "<biến hoặc @thuộc tính>", "gia_tri": v}
  {"thuoc": "<biến hoặc @thuộc tính>", "trong": [...]}
  {"la": "@thuộc tính"}                                 thuộc tính đúng/sai của bản ghi
  {"la_dang": "@thuộc tính", "cua": "HV:..."}           hành vi trong bản ghi là dạng của HV
  {"ton_tai": "SK:...", "ma": [...]}                     có một bản ghi SK thoả mọi điều kiện
  {"goi": "<node id>"}                                   chạy biểu thức của node khác
  {"ham": "<tên hàm>", "theo": "<node id>"}              hàm do code tính (sự kiện suy ra)
  {"dem_dung": [node ids], "it_nhat": n}                 đếm số node cho kết quả đúng
Mọi nút lá có thể có "kind": "dinh_tinh" (code không tự quyết) và "ghi_chu".
"""
import re


def VA(*xs):
    return {"VA": list(xs)}


def HOAC(*xs):
    return {"HOAC": list(xs)}


def MOT_TRONG(*xs):
    return {"MOT_TRONG": list(xs)}


def KHONG(x):
    return {"KHONG": x}


def CO(e, vai=None, **kw):
    d = {"co": e}
    if vai:
        d["vai"] = vai
    d.update(kw)
    return d


def SO(var, **kw):
    d = {"so": var}
    d.update(kw)
    return d


def DEM(var, it_nhat=1, **kw):
    d = {"dem": var, "it_nhat": it_nhat}
    d.update(kw)
    return d


def BANG(var, v):
    return {"bang": var, "gia_tri": v}


def THUOC(var, lst):
    return {"thuoc": var, "trong": list(lst)}


def LA(attr):
    return {"la": attr}


def LA_DANG(attr, hv):
    return {"la_dang": attr, "cua": hv}


def TON_TAI(sk, *ma):
    return {"ton_tai": sk, "ma": list(ma)}


def GOI(nid):
    return {"goi": nid}


def HAM(name, theo=None, **kw):
    d = {"ham": name}
    if theo:
        d["theo"] = theo
    d.update(kw)
    return d


def DEM_DUNG(nodes, it_nhat):
    return {"dem_dung": list(nodes), "it_nhat": it_nhat}


def DT(x):
    """Đánh dấu một nút là định tính."""
    x = dict(x)
    x["kind"] = "dinh_tinh"
    return x


# ------------------------------------------------------------------ số
def num(s):
    s = s.strip()
    if "," in s:  # 0,1 → 0.1
        return float(s.replace(".", "").replace(",", "."))
    return int(s.replace(".", ""))


UNIT = {"gam": 1, "kilôgam": 1000, "mililít": 1, "lít": 1000}

MONEY_RANGE = re.compile(r"(?:trị giá|bất chính) từ ([\d.]+) đồng đến dưới ([\d.]+) đồng")
MONEY_UP = re.compile(r"(?:trị giá|bất chính) ([\d.]+) đồng trở lên")
PCT_RANGE = re.compile(r"từ (\d+)% đến (\d+)%")
PCT_UP = re.compile(r"(?:từ )?(\d+)% trở lên")
DRUG = re.compile(r"có (khối lượng|thể tích) (?:từ )?([\d.,]+) (gam|kilôgam|mililít|lít)"
                  r"(?: đến dưới ([\d.,]+) (gam|kilôgam|mililít|lít)| trở lên)")


def money_leaf(text, var):
    """Một ngưỡng tiền trong câu → nút 'so'. Trả None nếu không có."""
    m = MONEY_RANGE.search(text)
    if m:
        return SO(var, tu=num(m.group(1)), duoi=num(m.group(2)), nguon_so=m.group(0))
    m = MONEY_UP.search(text)
    if m:
        return SO(var, tu=num(m.group(1)), nguon_so=m.group(0))
    return None


def pct_leaf(text, var="ty_le_ton_thuong", it_nhat=1):
    m = PCT_RANGE.search(text)
    if m:
        return DEM(var, it_nhat, tu=int(m.group(1)), den=int(m.group(2)), nguon_so=m.group(0))
    m = PCT_UP.search(text)
    if m:
        return DEM(var, it_nhat, tu=int(m.group(1)), nguon_so=m.group(0))
    return None


def drug_leaf(text, entity):
    m = DRUG.search(text)
    if not m:
        return None
    attr = "khoi_luong_gam" if m.group(1) == "khối lượng" else "the_tich_ml"
    lo = num(m.group(2)) * UNIT[m.group(3)]
    d = SO("%s.%s" % (entity, attr), tu=lo, nguon_so=m.group(0))
    if m.group(4):
        d["duoi"] = num(m.group(4)) * UNIT[m.group(5)]
    return d


def leaves(expr):
    """Duyệt mọi nút lá của biểu thức."""
    if isinstance(expr, dict):
        for k in ("VA", "HOAC", "MOT_TRONG"):
            if k in expr:
                for x in expr[k]:
                    for y in leaves(x):
                        yield y
                return
        if "KHONG" in expr:
            for y in leaves(expr["KHONG"]):
                yield y
            return
        yield expr
        if "ton_tai" in expr:
            for x in expr["ma"]:
                for y in leaves(x):
                    yield y
