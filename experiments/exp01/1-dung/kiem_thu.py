#!/usr/bin/env python3
"""Kiểm thử nhỏ, dựng từ chính văn bản luật (ví dụ trong NQ04, ví dụ trong docs/design/03).

Chạy:  python3 kiem_thu.py
Mỗi ca: một phiếu sự kiện trong vi-du/ + kỳ vọng. Kỳ vọng do agent dựng đồ thị tự suy ra
từ nguyên văn, chưa có luật sư xác nhận (cần xác nhận).
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from chay import DoThi, BoChay, DUNG, SAI, CHUA_RO, tong_hop, chua_dat  # noqa: E402
import tra  # noqa: E402

G = DoThi(os.path.join(HERE, "do-thi.json"))
LOI = []


def phieu(ten):
    return json.load(open(os.path.join(HERE, "vi-du", ten), encoding="utf-8"))


def chay_toi(ten, toi):
    bc = BoChay(G, phieu(ten))
    return bc.phan_tich_toi(toi)


def chung(out, nid):
    for c in out["quy_dinh_chung"]:
        if c["node"] == nid:
            return c
    raise KeyError(nid)


def kiem(ten, dk, mo_ta):
    print(("  ok   " if dk else "  LỖI  ") + ten + ": " + mo_ta)
    if not dk:
        LOI.append(ten + ": " + mo_ta)


def ca_03():
    o = chay_toi("03-trom-xe-om.json", "BLHS.173")
    kiem("03", o["cau_thanh_co_ban"] == DUNG, "cấu thành cơ bản Điều 173 đúng")
    kiem("03", o["khung_ap_dung"] == "BLHS.173.k1", "khung khoản 1 (qua điểm b: đã bị kết án về Điều 175, chưa xóa án tích)")
    kiem("03", "BLHS.173.k2" in o["nhanh_chua_ro"], "khoản 2 là nhánh chưa rõ")
    kiem("03", chung(o, "BLHS.53.k1")["ket_qua"] == DUNG, "tái phạm (53 k1) đúng")
    c = chung(o, "BLHS.52.k1.h")
    note = c["trace"][-1]["ghi_chu"]
    kiem("03", c["ket_qua"] == DUNG and "cần xác nhận" in note, "52 k1 h đúng nhưng có ghi chú cần xác nhận (đã bị kết án đã dùng ở 173 k1 b)")
    kiem("03", o["loai_toi"]["khai_niem"] == "KN:toi_it_nghiem_trong", "loại tội ít nghiêm trọng")


def ca_nq04_4k8():
    o = chay_toi("nq04-4k8-tai-pham.json", "BLHS.173")
    kiem("4k8", o["khung_ap_dung"] == "BLHS.173.k1", "khung khoản 1 (20 triệu)")
    kiem("4k8", "SK:da_bi_ket_an" not in o["so_da_dung"], "đã bị kết án không bị ghi sổ (khoản 1 đúng nhờ trị giá, không nhờ điểm b)")
    c = chung(o, "BLHS.52.k1.h")
    kiem("4k8", c["ket_qua"] == DUNG and "cần xác nhận" not in c["trace"][-1]["ghi_chu"], "52 k1 h đúng như ví dụ NQ04.4.k8")


def ca_nq04_4k2():
    o = chay_toi("nq04-4k2-chuyen-nghiep.json", "BLHS.173")
    kiem("4k2", o["khung_ap_dung"] == "BLHS.173.k4", "khung khoản 4 (500 triệu trở lên)")
    c = chung(o, "BLHS.52.k1.b")
    kiem("4k2", c["ket_qua"] == SAI and "NQ04.5.k2.a" in c["trace"][-1]["ghi_chu"] and "cần xác nhận" in c["trace"][-1]["ghi_chu"],
         "52 k1 b bị loại trừ theo NQ04.5.k2.a, ghi rõ mâu thuẫn với ví dụ NQ04.4.k2 (cần xác nhận)")


def ca_300tr():
    o = chay_toi("trom-300tr-chuyen-nghiep.json", "BLHS.173")
    kiem("300tr", o["khung_ap_dung"] == "BLHS.173.k3", "khung khoản 3")
    kiem("300tr", chung(o, "BLHS.52.k1.b")["ket_qua"] == SAI, "52 k1 b loại trừ (định khung ở khoản 2)")
    kiem("300tr", chung(o, "BLHS.52.k1.g")["ket_qua"] == DUNG, "52 k1 g (phạm tội 02 lần trở lên) không bị loại vì không là dấu hiệu định khung của Điều 173")


def ca_heroin():
    o = chay_toi("heroin-3g5.json", "BLHS.249")
    kiem("heroin", o["khung_ap_dung"] == "BLHS.249.k1", "3,5 gam: khoản 1 Điều 249")
    o = chay_toi("heroin-6g.json", "BLHS.249")
    kiem("heroin", o["khung_ap_dung"] == "BLHS.249.k2", "6 gam: khoản 2 Điều 249")
    bc = BoChay(G, phieu("heroin-6g.json"))
    kiem("heroin", bc.eval_node("BLHS.249.k2.g") == DUNG and bc.eval_node("BLHS.249.k1.c") == SAI, "điểm g khoản 2 đúng, điểm c khoản 1 sai")


def ca_134():
    o = chay_toi("co-y-gay-thuong-tich-dao.json", "BLHS.134")
    kiem("134", o["khung_ap_dung"] == "BLHS.134.k2", "25% + hung khí nguy hiểm: khoản 2 (điểm đ)")
    bc = BoChay(G, phieu("co-y-gay-thuong-tich-dao.json"))
    kiem("134", bc.eval_node("BLHS.134.k2.đ") == DUNG, "điểm đ khoản 2 đúng")


def ca_an_tich():
    o = chay_toi("an-tich-da-xoa.json", "BLHS.173")
    kiem("án tích", o["khung_ap_dung"] == "BLHS.173.k1", "khoản 1 nhờ trị giá 10 triệu")
    bc = BoChay(G, phieu("an-tich-da-xoa.json"))
    kiem("án tích", bc.eval_node("BLHS.173.k1.b") == SAI, "173 k1 b sai: án tích đã được xóa (3 năm tù, 70 k2 b: 02 năm)")
    kiem("án tích", chung(o, "BLHS.53.k1")["ket_qua"] == SAI, "không tái phạm")


def ca_tuoi_15():
    o = chay_toi("tuoi-15-trom.json", "BLHS.173")
    kiem("tuổi 15", chung(o, "BLHS.12.k1")["ket_qua"] == SAI, "12 k1 sai (chưa đủ 16)")
    kiem("tuổi 15", chung(o, "BLHS.12.k2")["ket_qua"] == SAI, "12 k2 sai (khung khoản 1 là tội ít nghiêm trọng)")


def ca_danh_bac():
    o = chay_toi("danh-bac-vphc.json", "BLHS.321")
    kiem("321", o["khung_ap_dung"] == "BLHS.321.k1", "3 triệu + đã bị xử phạt VPHC về đánh bạc: khoản 1 Điều 321")


def ca_vong():
    """Chặn gọi vòng: tạo biểu thức A gọi B, B gọi A trong bản sao đồ thị."""
    g = DoThi(os.path.join(HERE, "do-thi.json"))
    g.nodes["TEST.A"] = {"id": "TEST.A", "loai": "Khoan", "vi_tri": "A", "bieu_thuc": {"dieu_kien": {"goi": "TEST.B"}}}
    g.nodes["TEST.B"] = {"id": "TEST.B", "loai": "Khoan", "vi_tri": "B", "bieu_thuc": {"dieu_kien": {"goi": "TEST.A"}}}
    bc = BoChay(g, {"su_kien": {}, "so_lieu": {}})
    t = []
    v = bc.eval_node("TEST.A", None, 0, t)
    kiem("vòng", v == CHUA_RO and any("chặn gọi vòng" in s.get("ghi_chu", "") for s in t), "gọi vòng A→B→A trả chưa rõ và ghi lý do")


def ca_55_57():
    r = tong_hop({"so_lieu": {"hinh_phat_cac_toi": [{"loai": "tu", "thang": 24}, {"loai": "tu", "thang": 36}]}})
    kiem("55", "60" in json.dumps(r) or "5 năm" in json.dumps(r, ensure_ascii=False), "tổng hợp tù 2 năm + 3 năm = 60 tháng")
    r = chua_dat(G, "BLHS.173.k2")
    kiem("57", r is not None, "57 k3 tính được mức tối đa cho 173 k2: %s" % json.dumps(r, ensure_ascii=False)[:120])


def ca_tra():
    r = tra.khop_thuc_the("lấy trộm điện thoại của người chạy xe ôm")
    ids = [x["id"] for x in r]
    kiem("tra", "HV:trom_cap" in ids, "khớp 'lấy trộm' → HV:trom_cap")
    nodes = tra.mo_rong(tra.nguoc_ve_node(["HV:trom_cap"]))
    kiem("tra", "BLHS.173.k1" in nodes and "BLHS.52.k1.h" in nodes or "BLHS.173.k1" in nodes, "từ HV:trom_cap về được BLHS.173.k1")
    r = tra.tim_chu("phương tiện kiếm sống chính")
    kiem("tra", any(x["id"].startswith("BLHS.173") for x in r), "tìm chữ trả điểm của Điều 173")


if __name__ == "__main__":
    for f in [ca_03, ca_nq04_4k8, ca_nq04_4k2, ca_300tr, ca_heroin, ca_134, ca_an_tich, ca_tuoi_15, ca_danh_bac, ca_vong, ca_55_57, ca_tra]:
        try:
            f()
        except Exception as ex:  # một ca hỏng không chặn ca khác
            import traceback
            traceback.print_exc()
            LOI.append("%s: ngoại lệ %r" % (f.__name__, ex))
    print("\n%d lỗi" % len(LOI))
    sys.exit(1 if LOI else 0)
