"""Lớp 3: vai trò khoản/điểm, khung hình phạt (he_qua) và biểu thức điều kiện.

Nguồn biểu thức, theo thứ tự ưu tiên:
  1. BT_TAY[node id]      viết tay (phần chung, NQ04, cấu thành điều tội, khoản đặc biệt)
  2. CUM[nguyên văn điểm] viết tay theo cụm chữ lặp lại giữa các điều (ví dụ "Có tổ chức")
  3. sinh tự động         ngưỡng tiền / tỷ lệ thương tật / khối lượng ma túy bằng regex (bt.py)
Mọi con số lấy từ nguyên văn bằng regex lúc dựng (khoá "nguon_so" giữ cụm chữ gốc).
"""
import re
from bt import (VA, HOAC, MOT_TRONG, KHONG, CO, SO, DEM, BANG, THUOC, LA, LA_DANG, TON_TAI, GOI, HAM,
                DEM_DUNG, DT, money_leaf, pct_leaf, drug_leaf, num)
import lop1

TAI_SAN_CHIEM_DOAT = ["BLHS.168", "BLHS.169", "BLHS.170", "BLHS.171", "BLHS.172", "BLHS.173", "BLHS.174", "BLHS.175", "BLHS.290"]
MA_TUY = ["BLHS.248", "BLHS.249", "BLHS.250", "BLHS.251", "BLHS.252", "BLHS.256a"]

# Loại lỗi mặc định của tội (dùng khi phiếu không ghi TC:loi_co_y / TC:loi_vo_y).
# "van_ban": chữ "cố ý"/"vô ý" có trong tên hoặc khoản 1; "suy_ra": suy từ bản chất hành vi, cần xác nhận.
LOI_TOI = {"134": ("co_y", "van_ban"), "135": ("co_y", "van_ban"), "136": ("co_y", "van_ban"),
           "178": ("co_y", "van_ban"), "180": ("vo_y", "van_ban"), "179": ("vo_y", "suy_ra")}


def money_var(art):
    a = int(re.sub(r"[a-z]", "", art))
    if a in (178, 179, 180):
        return "gia_tri_thiet_hai"
    if a == 321:
        return "tien_danh_bac"
    if a == 322:
        return "tong_tien_danh_bac_mot_lan"
    return "gia_tri_tai_san"


# ------------------------------------------------------------------ hình phạt
def _thang(n, unit):
    return n * 12 if unit.startswith("năm") else n


def parse_penalty(text):
    """Câu 'thì bị phạt ...' → danh sách lựa chọn hình phạt chính."""
    m = re.search(r"thì bị (?:phạt |xử phạt )?(.*?)[.:]?$", text)
    if not m:
        return None
    s = m.group(1)
    opts = []
    for mm in re.finditer(r"tiền từ ([\d.]+) đồng đến ([\d.]+) đồng", s):
        opts.append({"hinh_phat": "tien", "min_dong": num(mm.group(1)), "max_dong": num(mm.group(2))})
    if "cảnh cáo" in s:
        opts.append({"hinh_phat": "canh_cao"})
    mm = re.search(r"cải tạo không giam giữ (?:từ (\d+) (năm|tháng) )?đến (\d+) (năm|tháng)", s)
    if mm:
        o = {"hinh_phat": "cai_tao_khong_giam_giu", "max_thang": _thang(int(mm.group(3)), mm.group(4))}
        if mm.group(1):
            o["min_thang"] = _thang(int(mm.group(1)), mm.group(2))
        opts.append(o)
    mm = re.search(r"tù từ (\d+) (năm|tháng) đến (\d+) (năm|tháng)", s)
    if mm:
        opts.append({"hinh_phat": "tu", "min_thang": _thang(int(mm.group(1)), mm.group(2)),
                     "max_thang": _thang(int(mm.group(3)), mm.group(4))})
    mm = re.search(r"tù (\d+) năm(?!\s*đến)", s)
    if mm and not re.search(r"tù từ", s):
        opts.append({"hinh_phat": "tu", "min_thang": int(mm.group(1)) * 12, "max_thang": int(mm.group(1)) * 12})
    if "chung thân" in s:
        opts.append({"hinh_phat": "tu_chung_than"})
    if "tử hình" in s:
        opts.append({"hinh_phat": "tu_hinh"})
    if not opts:
        return None
    return opts


def muc_cao_nhat_nam(opts):
    best = 0
    for o in opts:
        h = o["hinh_phat"]
        if h == "tu_hinh":
            best = max(best, 100)
        elif h == "tu_chung_than":
            best = max(best, 99)
        elif h in ("tu", "cai_tao_khong_giam_giu"):
            best = max(best, o["max_thang"] / 12.0)
    return best


def hang_tu_muc(m):
    """Điều 9 k1: mức cao nhất của khung → hạng loại tội (1..4)."""
    if m <= 3:
        return 1
    if m <= 7:
        return 2
    if m <= 15:
        return 3
    return 4


HANG_KN = {1: ("KN:toi_it_nghiem_trong", "BLHS.9.k1.a"), 2: ("KN:toi_nghiem_trong", "BLHS.9.k1.b"),
           3: ("KN:toi_rat_nghiem_trong", "BLHS.9.k1.c"), 4: ("KN:toi_dac_biet_nghiem_trong", "BLHS.9.k1.d")}


def parse_bo_sung(text):
    m = re.search(r"còn có thể bị (.*?)\.?$", text)
    s = m.group(1) if m else text
    out = []
    mm = re.search(r"phạt tiền từ ([\d.]+) đồng đến ([\d.]+) đồng", s)
    if mm:
        out.append({"hinh_phat": "tien", "min_dong": num(mm.group(1)), "max_dong": num(mm.group(2))})
    mm = re.search(r"cấm đảm nhiệm chức vụ, cấm hành nghề hoặc làm công việc nhất định từ (\d+) năm đến (\d+) năm", s)
    if mm:
        out.append({"hinh_phat": "cam_dam_nhiem_chuc_vu_hanh_nghe", "min_thang": int(mm.group(1)) * 12, "max_thang": int(mm.group(2)) * 12})
    mm = re.search(r"phạt quản chế, cấm cư trú từ (\d+) năm đến (\d+) năm", s)
    if mm:
        out.append({"hinh_phat": "quan_che_hoac_cam_cu_tru", "min_thang": int(mm.group(1)) * 12, "max_thang": int(mm.group(2)) * 12})
    if "tịch thu một phần hoặc toàn bộ tài sản" in s:
        out.append({"hinh_phat": "tich_thu_tai_san"})
    return out


# ------------------------------------------------------------------ cụm lặp lại (điểm)
def _mot(*ents):
    return HOAC(*[CO(e) for e in ents]) if len(ents) > 1 else CO(ents[0])


CUM = {
    "Có tổ chức": CO("TC:co_to_chuc"),
    "Phạm tội có tổ chức": CO("TC:co_to_chuc"),
    "Có tính chất chuyên nghiệp": CO("TC:co_tinh_chat_chuyen_nghiep"),
    "Phạm tội 02 lần trở lên": CO("TC:pham_toi_02_lan_tro_len"),
    "Tái phạm nguy hiểm": CO("KN:tai_pham_nguy_hiem"),
    "Lợi dụng chức vụ, quyền hạn": CO("TC:loi_dung_chuc_vu_quyen_han"),
    "Lợi dụng danh nghĩa cơ quan, tổ chức": CO("TC:loi_dung_danh_nghia_co_quan_to_chuc"),
    "Lợi dụng chức vụ, quyền hạn hoặc lợi dụng danh nghĩa cơ quan, tổ chức": _mot("TC:loi_dung_chuc_vu_quyen_han", "TC:loi_dung_danh_nghia_co_quan_to_chuc"),
    "Có tính chất côn đồ": CO("TC:co_tinh_chat_con_do"),
    "Lợi dụng thiên tai, dịch bệnh": CO("TC:loi_dung_thien_tai_dich_benh"),
    "Lợi dụng hoàn cảnh chiến tranh, tình trạng khẩn cấp": CO("TC:loi_dung_chien_tranh_khan_cap"),
    "Gây ảnh hưởng xấu đến an ninh, trật tự, an toàn xã hội": DT(CO("TC:anh_huong_xau_an_ninh_trat_tu")),
    "Hành hung để tẩu thoát": CO("TC:hanh_hung_de_tau_thoat"),
    "Tài sản là phương tiện kiếm sống chính của người bị hại và gia đình họ": CO("DT:phuong_tien_kiem_song_chinh"),
    "Tài sản là di vật, cổ vật": CO("DT:di_vat_co_vat"),
    "Tài sản là bảo vật quốc gia": CO("DT:bao_vat_quoc_gia"),
    "Chiếm đoạt tài sản là hàng cứu trợ": CO("DT:hang_cuu_tro"),
    "Dùng thủ đoạn xảo quyệt": CO("TC:dung_thu_doan_xao_quyet"),
    "Dùng thủ đoạn xảo quyệt, nguy hiểm": _mot("TC:dung_thu_doan_xao_quyet", "TC:dung_thu_doan_nguy_hiem"),
    "Dùng thủ đoạn nguy hiểm": CO("TC:dung_thu_doan_nguy_hiem"),
    "Sử dụng vũ khí, phương tiện hoặc thủ đoạn nguy hiểm khác": _mot("TC:dung_vu_khi", "TC:dung_phuong_tien_nguy_hiem", "TC:dung_thu_doan_nguy_hiem"),
    "Dùng vũ khí, phương tiện hoặc thủ đoạn nguy hiểm khác": _mot("TC:dung_vu_khi", "TC:dung_phuong_tien_nguy_hiem", "TC:dung_thu_doan_nguy_hiem"),
    "Dùng chất nguy hiểm về cháy, nổ hoặc thủ đoạn nguy hiểm khác": _mot("TC:dung_chat_chay_no", "TC:dung_thu_doan_nguy_hiem"),
    "Để che giấu tội phạm khác": CO("TC:de_che_giau_toi_pham_khac"),
    "Vì lý do công vụ của người bị hại": CO("TC:vi_ly_do_cong_vu_cua_nan_nhan"),
    "Đã bị xử phạt vi phạm hành chính về hành vi chiếm đoạt tài sản mà còn vi phạm":
        TON_TAI("SK:da_bi_xu_phat_vphc", LA_DANG("@hanh_vi", "HV:chiem_doat_tai_san"), LA("@chua_het_thoi_han")),
    "Phạm tội đối với người dưới 16 tuổi, phụ nữ mà biết là có thai, người già yếu hoặc người không có khả năng tự vệ":
        HOAC(CO("CT:nguoi_duoi_16_tuoi"), VA(CO("CT:phu_nu_co_thai"), CO("TC:biet_nan_nhan_co_thai")),
             CO("CT:nguoi_gia_yeu_om_dau"), CO("CT:nguoi_khong_the_tu_ve")),
    "Đối với người dưới 16 tuổi": CO("CT:nguoi_duoi_16_tuoi"),
    "Đối với người dưới 10 tuổi": CO("CT:nguoi_duoi_10_tuoi"),
    "Đối với người dưới 13 tuổi": CO("CT:nguoi_duoi_13_tuoi"),
    "Đối với người từ đủ 13 tuổi đến dưới 18 tuổi": CO("CT:nguoi_tu_du_13_den_duoi_18_tuoi"),
    "Đối với phụ nữ mà biết là có thai": VA(CO("CT:phu_nu_co_thai"), CO("TC:biet_nan_nhan_co_thai")),
    "Đối với người đang cai nghiện": CO("CT:nguoi_dang_cai_nghien"),
    "Đối với 02 người trở lên": SO("so_nguoi_bi_hai", tu=2, nguon_so="02 người trở lên"),
    "Đối với người mà người phạm tội có trách nhiệm chăm sóc, giáo dục, chữa bệnh": CO("CT:nguoi_duoc_minh_cham_soc_giao_duc_chua_benh"),
    "Nhiều người hiếp một người": CO("TC:nhieu_nguoi_xam_hai_mot_nguoi"),
    "Nhiều người cưỡng dâm một người": CO("TC:nhieu_nguoi_xam_hai_mot_nguoi"),
    "Có tính chất loạn luân": CO("TC:co_tinh_chat_loan_luan"),
    "Làm nạn nhân có thai": CO("SK:lam_nan_nhan_co_thai"),
    "Biết mình bị nhiễm HIV mà vẫn phạm tội": CO("TC:biet_minh_nhiem_hiv"),
    "Làm nạn nhân chết hoặc tự sát": HOAC(CO("SK:hau_qua_chet_nguoi"), CO("SK:nan_nhan_tu_sat")),
    "Làm nạn nhân tự sát": CO("SK:nan_nhan_tu_sat"),
    "Làm chết người": CO("SK:hau_qua_chet_nguoi"),
    "Làm chết 02 người trở lên": VA(CO("SK:hau_qua_chet_nguoi"), SO("so_nguoi_chet", tu=2, nguon_so="chết 02 người trở lên")),
    "Sử dụng người dưới 16 tuổi vào việc phạm tội": CO("TC:su_dung_nguoi_duoi_16_vao_pham_toi"),
    "Sử dụng người dưới 16 tuổi vào việc phạm tội hoặc bán ma túy cho người dưới 16 tuổi":
        _mot("TC:su_dung_nguoi_duoi_16_vao_pham_toi", "TC:ban_ma_tuy_cho_nguoi_duoi_16"),
    "Qua biên giới": CO("TC:qua_bien_gioi"),
    "Gây bệnh nguy hiểm cho người khác": CO("SK:gay_benh_nguy_hiem"),
    "Gây bệnh nguy hiểm cho 02 người trở lên": VA(CO("SK:gay_benh_nguy_hiem"), SO("SK:gay_benh_nguy_hiem.so_nguoi", tu=2, nguon_so="02 người trở lên")),
    "Sử dụng mạng internet, mạng máy tính, mạng viễn thông, phương tiện điện tử để phạm tội": CO("TC:su_dung_mang_internet_dien_tu"),
    "Sử dụng mạng internet, mạng máy tính, mạng viễn thông hoặc phương tiện điện tử để phạm tội": CO("TC:su_dung_mang_internet_dien_tu"),
    "Dùng vũ khí, vật liệu nổ, hung khí nguy hiểm hoặc thủ đoạn có khả năng gây nguy hại cho nhiều người":
        _mot("TC:dung_vu_khi", "TC:dung_vat_lieu_no", "TC:dung_hung_khi_nguy_hiem", "TC:thu_doan_gay_nguy_hai_cho_nhieu_nguoi"),
    "Dùng a-xít nguy hiểm hoặc hóa chất nguy hiểm": CO("TC:dung_axit_hoa_chat_nguy_hiem"),
    "Đối với người dưới 16 tuổi, phụ nữ mà biết là có thai, người già yếu, ốm đau hoặc người khác không có khả năng tự vệ":
        HOAC(CO("CT:nguoi_duoi_16_tuoi"), VA(CO("CT:phu_nu_co_thai"), CO("TC:biet_nan_nhan_co_thai")),
             CO("CT:nguoi_gia_yeu_om_dau"), CO("CT:nguoi_khong_the_tu_ve")),
    "Đối với ông, bà, cha, mẹ, thầy giáo, cô giáo của mình, người nuôi dưỡng, chữa bệnh cho mình":
        _mot("CT:ong_ba_cha_me_thay_co", "CT:nguoi_nuoi_duong_chua_benh_cho_minh"),
    "Trong thời gian đang bị giữ, tạm giữ, tạm giam, đang chấp hành án phạt tù, đang chấp hành biện pháp giáo dục tại trường giáo dưỡng hoặc đang chấp hành biện pháp xử lý vi phạm hành chính đưa vào cơ sở giáo dục bắt buộc, đưa vào trường giáo dưỡng hoặc đưa vào cơ sở cai nghiện bắt buộc":
        CO("SK:dang_bi_giu_tam_giam_chap_hanh_an"),
    "Thuê gây thương tích hoặc gây tổn hại cho sức khỏe của người khác hoặc gây thương tích hoặc gây tổn hại cho sức khỏe của người khác do được thuê":
        CO("TC:thue_hoac_duoc_thue"),
    "Đối với người đang thi hành công vụ hoặc vì lý do công vụ của nạn nhân":
        _mot("CT:nguoi_thi_hanh_cong_vu", "TC:vi_ly_do_cong_vu_cua_nan_nhan"),
    "Có tổ chức nơi cầm cố tài sản cho người tham gia đánh bạc; có lắp đặt trang thiết bị phục vụ cho việc đánh bạc hoặc phân công người canh gác, người phục vụ khi đánh bạc; sắp đặt lối thoát khi bị vây bắt, sử dụng phương tiện để trợ giúp cho việc đánh bạc":
        CO("TC:co_phuong_tien_phuc_vu_danh_bac"),
}


def ket_an_ve(toi_list):
    return TON_TAI("SK:da_bi_ket_an", THUOC("@toi", toi_list), HAM("chua_xoa_an_tich", theo="BLHS.70"))


# ------------------------------------------------------------------ biểu thức viết tay
def _co(*e):
    return [CO(x) for x in e]


HV_VU_LUC = HOAC(CO("HV:dung_vu_luc"), CO("HV:de_doa_dung_vu_luc"), CO("TC:loi_dung_tinh_trang_khong_the_tu_ve"), DT(CO("TC:thu_doan_khac")))
HV_TINH_DUC = HOAC(CO("HV:giao_cau"), CO("HV:quan_he_tinh_duc_khac"))

BT_TAY = {
    # ---------------- cấu thành cơ bản ("phạm tội này") trên node Điều
    "BLHS.134": CO("HV:co_y_gay_thuong_tich"),
    "BLHS.135": VA(CO("HV:co_y_gay_thuong_tich"), CO("TT:bi_kich_dong_manh"), CO("SK:hanh_vi_trai_phap_luat_cua_nan_nhan"),
                   LA("SK:hanh_vi_trai_phap_luat_cua_nan_nhan.nghiem_trong")),
    "BLHS.136": VA(CO("HV:co_y_gay_thuong_tich"), HOAC(CO("TC:vuot_qua_gioi_han_phong_ve_chinh_dang"), CO("TC:vuot_qua_muc_can_thiet_khi_bat_giu"))),
    "BLHS.141": VA(HV_VU_LUC, HV_TINH_DUC, CO("TC:trai_y_muon_nan_nhan")),
    "BLHS.142": MOT_TRONG(GOI("BLHS.142.k1.a"), GOI("BLHS.142.k1.b")),
    "BLHS.142.k1.a": VA(HV_VU_LUC, HV_TINH_DUC, CO("CT:nguoi_tu_du_13_den_duoi_16_tuoi"), CO("TC:trai_y_muon_nan_nhan")),
    "BLHS.142.k1.b": VA(HV_TINH_DUC, CO("CT:nguoi_duoi_13_tuoi")),
    "BLHS.144": VA(CO("HV:cuong_ep_mien_cuong_giao_cau"), CO("CT:nguoi_tu_du_13_den_duoi_16_tuoi"), CO("TC:tinh_trang_le_thuoc_quan_bach")),
    "BLHS.145": VA(SO("tuoi", tu=18, nguon_so="đủ 18 tuổi trở lên"), HV_TINH_DUC, CO("CT:nguoi_tu_du_13_den_duoi_16_tuoi"),
                   KHONG(GOI("BLHS.142")), KHONG(GOI("BLHS.144"))),
    "BLHS.146": VA(SO("tuoi", tu=18, nguon_so="đủ 18 tuổi trở lên"), CO("HV:dam_o"), CO("CT:nguoi_duoi_16_tuoi"),
                   KHONG(CO("TC:nham_muc_dich_giao_cau"))),
    "BLHS.168": VA(HOAC(CO("HV:dung_vu_luc"), CO("HV:de_doa_dung_vu_luc"), CO("HV:hanh_vi_lam_te_liet_chong_cu")), CO("HV:chiem_doat_tai_san")),
    "BLHS.169": VA(CO("HV:bat_coc_lam_con_tin"), CO("HV:chiem_doat_tai_san")),
    "BLHS.170": VA(CO("HV:de_doa_se_dung_vu_luc_uy_hiep_tinh_than"), CO("HV:chiem_doat_tai_san")),
    "BLHS.171": VA(CO("HV:cuop_giat"), CO("DT:tai_san_cua_nguoi_khac")),
    "BLHS.172": VA(CO("HV:cong_nhien_chiem_doat"), CO("DT:tai_san_cua_nguoi_khac")),
    "BLHS.173": VA(CO("HV:trom_cap"), CO("DT:tai_san_cua_nguoi_khac")),
    "BLHS.174": VA(CO("HV:dung_thu_doan_gian_doi"), CO("HV:chiem_doat_tai_san"), CO("DT:tai_san_cua_nguoi_khac")),
    "BLHS.175": VA(CO("HV:nhan_tai_san_qua_hop_dong"), MOT_TRONG(GOI("BLHS.175.k1.a"), GOI("BLHS.175.k1.b")), CO("DT:tai_san_cua_nguoi_khac")),
    "BLHS.175.k1.a": VA(CO("HV:nhan_tai_san_qua_hop_dong"), HOAC(CO("HV:dung_thu_doan_gian_doi"), CO("HV:bo_tron"), CO("HV:co_tinh_khong_tra"))),
    "BLHS.175.k1.b": VA(CO("HV:nhan_tai_san_qua_hop_dong"), CO("HV:su_dung_tai_san_vao_muc_dich_bat_hop_phap"), CO("TC:khong_co_kha_nang_tra_lai")),
    "BLHS.176": VA(CO("HV:chiem_giu_trai_phep"), CO("DT:tai_san_bi_giao_nham_tim_duoc"), CO("SK:chu_so_huu_yeu_cau_nhan_lai")),
    "BLHS.177": VA(CO("HV:su_dung_trai_phep_tai_san"), CO("TC:vi_vu_loi"), CO("DT:tai_san_cua_nguoi_khac")),
    "BLHS.178": VA(CO("HV:huy_hoai_lam_hu_hong_tai_san"), CO("DT:tai_san_cua_nguoi_khac")),
    "BLHS.179": VA(CO("CT:nguoi_co_nhiem_vu_quan_ly_tai_san", vai="nguoi_pham_toi"), CO("HV:thieu_trach_nhiem_de_thiet_hai_tai_san"),
                   CO("DT:tai_san_nha_nuoc_co_quan_to_chuc")),
    "BLHS.180": VA(CO("HV:vo_y_gay_thiet_hai_tai_san"), CO("DT:tai_san_cua_nguoi_khac")),
    "BLHS.248": CO("HV:san_xuat_trai_phep_ma_tuy"),
    "BLHS.249": VA(CO("HV:tang_tru_trai_phep_ma_tuy"), KHONG(CO("TC:nham_ban_van_chuyen_san_xuat_ma_tuy"))),
    "BLHS.250": VA(CO("HV:van_chuyen_trai_phep_ma_tuy"), KHONG(CO("TC:nham_ban_van_chuyen_san_xuat_ma_tuy"))),
    "BLHS.251": CO("HV:mua_ban_trai_phep_ma_tuy"),
    "BLHS.252": CO("HV:chiem_doat_chat_ma_tuy"),
    "BLHS.255": CO("HV:to_chuc_su_dung_ma_tuy"),
    "BLHS.256": VA(CO("HV:chua_chap_su_dung_ma_tuy"), KHONG(GOI("BLHS.255"))),
    "BLHS.321": CO("HV:danh_bac_trai_phep"),
    "BLHS.322": CO("HV:to_chuc_danh_bac_ga_bac"),

    # ---------------- khoản 1 không theo mẫu
    "BLHS.175.k1": VA(GOI("BLHS.175"), HOAC(
        SO("gia_tri_tai_san", tu=4000000, duoi=50000000, nguon_so="trị giá từ 4.000.000 đồng đến dưới 50.000.000 đồng"),
        VA(SO("gia_tri_tai_san", duoi=4000000, nguon_so="dưới 4.000.000 đồng"), MOT_TRONG(
            TON_TAI("SK:da_bi_xu_phat_vphc", LA_DANG("@hanh_vi", "HV:chiem_doat_tai_san"), LA("@chua_het_thoi_han")),
            ket_an_ve(["BLHS.175", "BLHS.168", "BLHS.169", "BLHS.170", "BLHS.171", "BLHS.172", "BLHS.173", "BLHS.174", "BLHS.290"]),
            CO("DT:phuong_tien_kiem_song_chinh"))))),
    "BLHS.176.k1": VA(GOI("BLHS.176"), HOAC(
        SO("gia_tri_tai_san", tu=10000000, duoi=200000000, nguon_so="trị giá từ 10.000.000 đồng đến dưới 200.000.000 đồng"),
        VA(SO("gia_tri_tai_san", duoi=10000000, nguon_so="dưới 10.000.000 đồng"), CO("DT:di_vat_co_vat")))),
    "BLHS.176.k2": VA(GOI("BLHS.176"), HOAC(SO("gia_tri_tai_san", tu=200000000, nguon_so="trị giá 200.000.000 đồng trở lên"), CO("DT:bao_vat_quoc_gia"))),
    "BLHS.177.k1": VA(GOI("BLHS.177"), HOAC(
        VA(SO("gia_tri_tai_san", tu=100000000, duoi=500000000, nguon_so="trị giá từ 100.000.000 đồng đến dưới 500.000.000 đồng"),
           MOT_TRONG(CO("SK:da_bi_xu_ly_ky_luat"),
                     TON_TAI("SK:da_bi_xu_phat_vphc", LA_DANG("@hanh_vi", "HV:su_dung_trai_phep_tai_san"), LA("@chua_het_thoi_han")),
                     ket_an_ve(["BLHS.177"]))),
        VA(SO("gia_tri_tai_san", duoi=500000000, nguon_so="dưới 500.000.000 đồng"), CO("DT:di_vat_co_vat"))),
        KHONG(GOI("BLHS.219")), KHONG(GOI("BLHS.220"))),
    "BLHS.179.k1": VA(GOI("BLHS.179"), SO("gia_tri_thiet_hai", tu=100000000, duoi=500000000, nguon_so="từ 100.000.000 đồng đến dưới 500.000.000 đồng")),
    "BLHS.179.k2": VA(GOI("BLHS.179"), SO("gia_tri_thiet_hai", tu=500000000, duoi=2000000000, nguon_so="trị giá từ 500.000.000 đồng đến dưới 2.000.000.000 đồng")),
    "BLHS.179.k3": VA(GOI("BLHS.179"), SO("gia_tri_thiet_hai", tu=2000000000, nguon_so="trị giá 2.000.000.000 đồng trở lên")),
    "BLHS.321.k1": VA(GOI("BLHS.321"), HOAC(
        SO("tien_danh_bac", tu=5000000, duoi=50000000, nguon_so="trị giá từ 5.000.000 đồng đến dưới 50.000.000 đồng"),
        VA(SO("tien_danh_bac", duoi=5000000, nguon_so="dưới 5.000.000 đồng"), MOT_TRONG(
            TON_TAI("SK:da_bi_xu_phat_vphc", HOAC(LA_DANG("@hanh_vi", "HV:danh_bac_trai_phep"), LA_DANG("@hanh_vi", "HV:to_chuc_danh_bac_ga_bac"),
                                                    THUOC("@dieu", ["BLHS.321", "BLHS.322"])), LA("@chua_het_thoi_han")),
            ket_an_ve(["BLHS.321", "BLHS.322"]))))),
    "BLHS.135.k1": VA(GOI("BLHS.135"), DEM("ty_le_ton_thuong", 1, tu=31, den=60, nguon_so="từ 31% đến 60%")),
    "BLHS.136.k1": VA(GOI("BLHS.136"), DEM("ty_le_ton_thuong", 1, tu=31, den=60, nguon_so="từ 31% đến 60%")),
    "BLHS.136.k3": VA(GOI("BLHS.136"), HOAC(CO("SK:hau_qua_chet_nguoi"), DEM("ty_le_ton_thuong", 2, tu=61, nguon_so="02 người trở lên … 61% trở lên"))),
    "BLHS.134.k6": VA(HOAC(CO("TC:chuan_bi_cong_cu_phuong_tien"), CO("TC:dung_vu_khi"), CO("TC:dung_vat_lieu_no"), CO("TC:dung_hung_khi_nguy_hiem"),
                           CO("TC:dung_axit_hoa_chat_nguy_hiem"), CO("KN:nhom_toi_pham")),
                      CO("KN:chuan_bi_pham_toi"), CO("HV:co_y_gay_thuong_tich")),
    "BLHS.141.k4": VA(GOI("BLHS.141"), CO("CT:nguoi_tu_du_16_den_duoi_18_tuoi")),
    "BLHS.168.k4.b": HOAC(DEM("ty_le_ton_thuong", 1, tu=61, nguon_so="của 01 người mà tỷ lệ tổn thương cơ thể 61% trở lên"),
                          DEM("ty_le_ton_thuong", 2, tu=31, nguon_so="của 02 người trở lên mà tỷ lệ tổn thương cơ thể của mỗi người 31% trở lên")),
    "BLHS.171.k4.b": HOAC(DEM("ty_le_ton_thuong", 1, tu=61, nguon_so="của 01 người mà tỷ lệ tổn thương cơ thể 61% trở lên"),
                          DEM("ty_le_ton_thuong", 2, tu=31, nguon_so="của 02 người trở lên mà tỷ lệ tổn thương cơ thể của mỗi người 31% trở lên")),
    "BLHS.142.k1": GOI("BLHS.142"),
    "BLHS.168.k5": CO("KN:chuan_bi_pham_toi"),
    "BLHS.169.k5": CO("KN:chuan_bi_pham_toi"),
    "BLHS.322.k1.a": HOAC(VA(SO("so_nguoi_danh_bac", tu=10, nguon_so="10 người đánh bạc trở lên"), SO("tong_tien_danh_bac_mot_lan", tu=5000000, nguon_so="trị giá 5.000.000 đồng trở lên")),
                          VA(SO("so_chieu_bac", tu=2, nguon_so="02 chiếu bạc trở lên"), SO("tong_tien_danh_bac_mot_lan", tu=5000000, nguon_so="trị giá 5.000.000 đồng trở lên"))),
    "BLHS.322.k1.b": VA(CO("TC:su_dung_dia_diem_cua_minh"), HOAC(
        VA(SO("so_nguoi_danh_bac", tu=10, nguon_so="10 người đánh bạc trở lên"), SO("tong_tien_danh_bac_mot_lan", tu=5000000, nguon_so="trị giá 5.000.000 đồng trở lên")),
        VA(SO("so_chieu_bac", tu=2, nguon_so="02 chiếu bạc trở lên"), SO("tong_tien_danh_bac_mot_lan", tu=5000000, nguon_so="trị giá 5.000.000 đồng trở lên")))),
    "BLHS.322.k1.c": SO("tong_tien_danh_bac_mot_lan", tu=20000000, nguon_so="trong cùng 01 lần trị giá 20.000.000 đồng trở lên"),
    "BLHS.322.k1.đ": MOT_TRONG(
        TON_TAI("SK:da_bi_xu_phat_vphc", HOAC(LA_DANG("@hanh_vi", "HV:danh_bac_trai_phep"), LA_DANG("@hanh_vi", "HV:to_chuc_danh_bac_ga_bac"),
                                                THUOC("@dieu", ["BLHS.321", "BLHS.322"])), LA("@chua_het_thoi_han")),
        ket_an_ve(["BLHS.322", "BLHS.321"])),
    "BLHS.322.k2.b": SO("thu_loi_bat_chinh", tu=50000000, nguon_so="Thu lợi bất chính 50.000.000 đồng trở lên"),
    "BLHS.321.k2.b": SO("tien_danh_bac", tu=50000000, nguon_so="trị giá 50.000.000 đồng trở lên"),
    "BLHS.178.k1.a": TON_TAI("SK:da_bi_xu_phat_vphc", HOAC(LA_DANG("@hanh_vi", "HV:huy_hoai_lam_hu_hong_tai_san"), THUOC("@dieu", ["BLHS.178"])), LA("@chua_het_thoi_han")),
    "BLHS.178.k1.b": ket_an_ve(["BLHS.178"]),
    "BLHS.134.k4.b": VA(CO("SK:bien_dang_vung_mat"), DEM("ty_le_ton_thuong", 1, tu=61, nguon_so="61% trở lên")),
    "BLHS.146.k2.đ": VA(CO("SK:gay_roi_loan_tam_than"), DEM("ty_le_ton_thuong", 1, tu=31, den=60, nguon_so="từ 31% đến 60%")),
    "BLHS.146.k3.a": VA(CO("SK:gay_roi_loan_tam_than"), DEM("ty_le_ton_thuong", 1, tu=61, nguon_so="61% trở lên")),
    "BLHS.135.k2.b": HOAC(DEM("ty_le_ton_thuong", 1, tu=61, nguon_so="61% trở lên"), CO("SK:hau_qua_chet_nguoi")),
    "BLHS.255.k3.a": HOAC(DEM("ty_le_ton_thuong", 1, tu=61, nguon_so="từ 61% trở lên"), CO("SK:hau_qua_chet_nguoi")),
}

# ---- 249/250/252 k1 a (đã bị xử phạt / kết án về ma túy)
for _a, _lst in [("249", ["BLHS.249", "BLHS.248", "BLHS.250", "BLHS.251", "BLHS.252", "BLHS.256a"]),
                 ("250", ["BLHS.250", "BLHS.248", "BLHS.249", "BLHS.251", "BLHS.252", "BLHS.256a"]),
                 ("252", ["BLHS.252", "BLHS.248", "BLHS.249", "BLHS.250", "BLHS.251", "BLHS.256a"])]:
    BT_TAY["BLHS.%s.k1.a" % _a] = MOT_TRONG(
        TON_TAI("SK:da_bi_xu_phat_vphc", HOAC(THUOC("@dieu", ["BLHS." + _a]), LA_DANG("@hanh_vi", {"249": "HV:tang_tru_trai_phep_ma_tuy",
                                                                                              "250": "HV:van_chuyen_trai_phep_ma_tuy",
                                                                                              "252": "HV:chiem_doat_chat_ma_tuy"}[_a])),
                LA("@chua_het_thoi_han")),
        ket_an_ve(_lst))
for _a in ("172", "173", "174"):
    _lst = ["BLHS." + _a] + [x for x in TAI_SAN_CHIEM_DOAT if x != "BLHS." + _a]
    BT_TAY["BLHS.%s.k1.b" % _a] = ket_an_ve(_lst)

# ------------------------------------------------------------------ phần chung (viết tay)
D51 = ["BLHS.51.k1." + x for x in ["a", "b", "c", "d", "đ", "e", "g", "h", "i", "k", "l", "m", "n", "o", "p", "q", "r", "s", "t", "u", "v", "x"]]
D52 = ["BLHS.52.k1." + x for x in ["a", "b", "c", "d", "đ", "e", "g", "h", "i", "k", "l", "m", "n", "o", "p"]]
TOI_12K2 = ["BLHS." + x for x in "123 134 141 142 143 144 150 151 168 169 170 171 173 178 248 249 250 251 252 265 266 286 287 289 290 299 303 304".split()]
TOI_14K2 = ["BLHS." + x for x in "108 109 110 111 112 113 114 115 116 117 118 119 120 121 123 134 168 169 207 299 300 301 302 303 324".split()]
KHOAN_155 = ["BLHS.%s.k1" % x for x in "134 135 136 138 139 141 143 155 156".split()]

HQ = {}  # he_qua viết tay theo node

BT_TAY.update({
    "BLHS.8.k1": VA(CO("KN:toi_pham")),
    "BLHS.9.k1.a": SO("muc_cao_nhat_khung_nam", den=3, nguon_so="phạt tù đến 03 năm"),
    "BLHS.9.k1.b": SO("muc_cao_nhat_khung_nam", tren=3, den=7, nguon_so="từ trên 03 năm tù đến 07 năm tù"),
    "BLHS.9.k1.c": SO("muc_cao_nhat_khung_nam", tren=7, den=15, nguon_so="từ trên 07 năm tù đến 15 năm tù"),
    "BLHS.9.k1.d": SO("muc_cao_nhat_khung_nam", tren=15, nguon_so="từ trên 15 năm tù đến 20 năm tù, tù chung thân hoặc tử hình"),
    "BLHS.12.k1": SO("tuoi", tu=16, nguon_so="từ đủ 16 tuổi trở lên"),
    "BLHS.12.k2": VA(SO("tuoi", tu=14, duoi=16, nguon_so="từ đủ 14 tuổi đến dưới 16 tuổi"),
                     SO("hang_loai_toi", tu=3, nguon_so="tội phạm rất nghiêm trọng, tội phạm đặc biệt nghiêm trọng"),
                     THUOC("toi_dang_xet", TOI_12K2)),
    "BLHS.13.p1": CO("TT:mat_kha_nang_nhan_thuc_do_ruou_bia"),
    "BLHS.14.k1": HOAC(CO("TC:chuan_bi_cong_cu_phuong_tien"), CO("KN:nhom_toi_pham")),
    "BLHS.14.k2": VA(CO("KN:chuan_bi_pham_toi"), THUOC("toi_dang_xet", TOI_14K2)),
    "BLHS.14.k3": VA(CO("KN:chuan_bi_pham_toi"), SO("tuoi", tu=14, duoi=16, nguon_so="từ đủ 14 tuổi đến dưới 16 tuổi"),
                     THUOC("toi_dang_xet", ["BLHS.123", "BLHS.168"])),
    "BLHS.15.p1": VA(CO("TC:loi_co_y"), CO("TC:khong_thuc_hien_duoc_den_cung_ngoai_y_muon")),
    "BLHS.15.p2": CO("KN:pham_toi_chua_dat"),
    "BLHS.16.p1": CO("TC:tu_y_cham_dut"),
    "BLHS.16.p2": CO("KN:tu_y_nua_chung_cham_dut"),
    "BLHS.17.k1": VA(SO("so_nguoi_cung_thuc_hien", tu=2, nguon_so="hai người trở lên"), CO("TC:loi_co_y")),
    "BLHS.17.k2": VA(GOI("BLHS.17.k1"), CO("TC:cau_ket_chat_che")),
    "BLHS.18.k1": VA(KHONG(CO("TC:hua_hen_truoc")), CO("HV:che_giau_toi_pham")),
    "BLHS.18.k2": VA(GOI("BLHS.18.k1"), CO("CT:than_thich_nguoi_pham_toi", vai="nguoi_pham_toi"),
                     KHONG(HOAC(BANG("toi_lien_quan.chuong", 13), SO("toi_lien_quan.hang_loai_toi", tu=4, nguon_so="tội đặc biệt nghiêm trọng")))),
    "BLHS.19.k1": VA(CO("TC:biet_ro_toi_pham"), CO("HV:khong_to_giac")),
    "BLHS.19.k2": VA(GOI("BLHS.19.k1"), CO("CT:than_thich_nguoi_pham_toi", vai="nguoi_pham_toi"),
                     KHONG(HOAC(BANG("toi_lien_quan.chuong", 13), SO("toi_lien_quan.hang_loai_toi", tu=4, nguon_so="tội phạm đặc biệt nghiêm trọng")))),
    "BLHS.19.k3": VA(GOI("BLHS.19.k1"), CO("CT:nguoi_bao_chua", vai="nguoi_pham_toi"),
                     KHONG(HOAC(BANG("toi_lien_quan.chuong", 13), SO("toi_lien_quan.hang_loai_toi", tu=4, nguon_so="tội phạm đặc biệt nghiêm trọng")))),
    # Điều 51
    "BLHS.51.k1.a": CO("TC:ngan_chan_giam_tac_hai"),
    "BLHS.51.k1.b": CO("TC:tu_nguyen_boi_thuong_khac_phuc"),
    "BLHS.51.k1.c": CO("TC:vuot_qua_gioi_han_phong_ve_chinh_dang"),
    "BLHS.51.k1.d": CO("TC:vuot_qua_yeu_cau_tinh_the_cap_thiet"),
    "BLHS.51.k1.đ": CO("TC:vuot_qua_muc_can_thiet_khi_bat_giu"),
    "BLHS.51.k1.e": VA(CO("TT:bi_kich_dong_tinh_than"), CO("SK:hanh_vi_trai_phap_luat_cua_nan_nhan"), GOI("NQ04.2.k6")),
    "BLHS.51.k1.g": DT(CO("TC:hoan_canh_dac_biet_kho_khan")),
    "BLHS.51.k1.h": DT(CO("TC:chua_gay_thiet_hai_hoac_khong_lon")),
    "BLHS.51.k1.i": VA(CO("TC:pham_toi_lan_dau"), GOI("NQ04.2.k9.b")),
    "BLHS.51.k1.k": CO("TC:bi_de_doa_cuong_buc"),
    "BLHS.51.k1.l": CO("TC:han_che_nhan_thuc_khong_do_loi_minh"),
    "BLHS.51.k1.m": DT(CO("TC:lac_hau")),
    "BLHS.51.k1.n": CO("CT:phu_nu_co_thai", vai="nguoi_pham_toi"),
    "BLHS.51.k1.o": CO("CT:nguoi_du_70_tuoi", vai="nguoi_pham_toi"),
    "BLHS.51.k1.p": CO("CT:nguoi_khuyet_tat_nang", vai="nguoi_pham_toi"),
    "BLHS.51.k1.q": CO("TC:co_benh_han_che_nhan_thuc_dieu_khien"),
    "BLHS.51.k1.r": CO("TC:tu_thu"),
    "BLHS.51.k1.s": CO("TC:thanh_khan_khai_bao_an_nan"),
    "BLHS.51.k1.t": CO("TC:tich_cuc_hop_tac"),
    "BLHS.51.k1.u": CO("TC:lap_cong_chuoc_toi"),
    "BLHS.51.k1.v": CO("TC:thanh_tich_xuat_sac"),
    "BLHS.51.k1.x": CO("CT:nguoi_co_cong_cach_mang_than_nhan_liet_si", vai="nguoi_pham_toi"),
    "BLHS.51.k2": HOAC(CO("TC:dau_thu"), GOI("NQ04.3.k2"), GOI("NQ04.3.k3"), GOI("NQ04.3.k4"), GOI("NQ04.3.k5"),
                       GOI("NQ04.3.k6"), GOI("NQ04.3.k7"), GOI("NQ04.3.k8"), GOI("NQ04.3.k9")),
    # Điều 52
    "BLHS.52.k1.a": CO("TC:co_to_chuc"),
    "BLHS.52.k1.b": CO("TC:co_tinh_chat_chuyen_nghiep"),
    "BLHS.52.k1.c": CO("TC:loi_dung_chuc_vu_quyen_han"),
    "BLHS.52.k1.d": CO("TC:co_tinh_chat_con_do"),
    "BLHS.52.k1.đ": CO("TC:dong_co_de_hen"),
    "BLHS.52.k1.e": CO("TC:co_tinh_thuc_hien_den_cung"),
    "BLHS.52.k1.g": CO("TC:pham_toi_02_lan_tro_len"),
    "BLHS.52.k1.h": HOAC(CO("KN:tai_pham"), CO("KN:tai_pham_nguy_hiem")),
    "BLHS.52.k1.i": VA(HOAC(CO("CT:nguoi_duoi_16_tuoi"), CO("CT:phu_nu_co_thai"), CO("CT:nguoi_du_70_tuoi")), GOI("NQ04.4.k9")),
    "BLHS.52.k1.k": HOAC(CO("CT:nguoi_khong_the_tu_ve"), CO("CT:nguoi_khuyet_tat_nang"), CO("CT:nguoi_bi_han_che_kha_nang_nhan_thuc"), CO("CT:nguoi_le_thuoc")),
    "BLHS.52.k1.l": HOAC(CO("TC:loi_dung_chien_tranh_khan_cap"), CO("TC:loi_dung_thien_tai_dich_benh"), CO("TC:loi_dung_kho_khan_dac_biet_khac")),
    "BLHS.52.k1.m": HOAC(CO("TC:dung_thu_doan_tinh_vi"), CO("TC:dung_thu_doan_xao_quyet"), CO("TC:dung_thu_doan_tan_ac")),
    "BLHS.52.k1.n": CO("TC:thu_doan_gay_nguy_hai_cho_nhieu_nguoi"),
    "BLHS.52.k1.o": VA(CO("TC:xui_giuc_nguoi_duoi_18"), GOI("NQ04.4.k14")),
    "BLHS.52.k1.p": CO("TC:hanh_dong_xao_quyet_hung_han_tron_tranh"),
    # Điều 53
    "BLHS.53.k1": VA(TON_TAI("SK:da_bi_ket_an", HAM("chua_xoa_an_tich", theo="BLHS.70")),
                     HOAC(CO("TC:loi_co_y"), VA(CO("TC:loi_vo_y"), SO("hang_loai_toi", tu=3, nguon_so="tội phạm rất nghiêm trọng, tội phạm đặc biệt nghiêm trọng do vô ý")))),
    "BLHS.53.k2": MOT_TRONG(GOI("BLHS.53.k2.a"), GOI("BLHS.53.k2.b")),
    "BLHS.53.k2.a": VA(TON_TAI("SK:da_bi_ket_an", SO("@hang_loai_toi", tu=3, nguon_so="tội phạm rất nghiêm trọng, tội phạm đặc biệt nghiêm trọng"),
                               BANG("@loi", "co_y"), HAM("chua_xoa_an_tich", theo="BLHS.70")),
                       SO("hang_loai_toi", tu=3, nguon_so="tội phạm rất nghiêm trọng, tội phạm đặc biệt nghiêm trọng"), CO("TC:loi_co_y")),
    "BLHS.53.k2.b": VA(TON_TAI("SK:da_bi_ket_an", LA("@la_tai_pham"), HAM("chua_xoa_an_tich", theo="BLHS.70")), CO("TC:loi_co_y")),
    # Điều 54
    "BLHS.54.k1": VA(DEM_DUNG(D51, 2), GOI("NQ04.5.k1")),
    "BLHS.54.k2": VA(CO("TC:pham_toi_lan_dau"), CO("CT:nguoi_giup_suc", vai="nguoi_pham_toi"), CO("TC:vai_tro_khong_dang_ke")),
    "BLHS.54.k3": VA(HOAC(GOI("BLHS.54.k1"), GOI("BLHS.54.k2")), HAM("khung_duy_nhat_hoac_nhe_nhat", theo="BLHS.54.k3")),
    # Điều 55, 56, 57
    "BLHS.55.k1.a": HAM("tong_hop_cung_loai", theo="BLHS.55.k1.a"),
    "BLHS.55.k1.b": HAM("tong_hop_ctkgg_va_tu", theo="BLHS.55.k1.b"),
    "BLHS.55.k1.c": HAM("nang_nhat_la", theo="BLHS.55.k1.c", loai="tu_chung_than"),
    "BLHS.55.k1.d": HAM("nang_nhat_la", theo="BLHS.55.k1.d", loai="tu_hinh"),
    "BLHS.56.k1": VA(CO("SK:dang_chap_hanh_ban_an"), BANG("toi_moi_pham_truoc_ban_an", True)),
    "BLHS.56.k2": VA(CO("SK:dang_chap_hanh_ban_an"), BANG("toi_moi_pham_truoc_ban_an", False)),
    "BLHS.57.k2": CO("KN:chuan_bi_pham_toi"),
    "BLHS.57.k3": CO("KN:pham_toi_chua_dat"),
    # Điều 65
    "BLHS.65.k1": VA(SO("hinh_phat_tu_thang", den=36, nguon_so="phạt tù không quá 03 năm"), DT(CO("TC:nhan_than_tot")),
                     DEM_DUNG(D51 + ["BLHS.51.k2"], 1), DT(CO("TC:khong_can_bat_chap_hanh_tu"))),
    "BLHS.65.k4": VA(CO("SK:dang_trong_thoi_gian_thu_thach"), SO("ty_le_thoi_gian_thu_thach_da_qua", tu=0.5, nguon_so="một phần hai thời gian thử thách"),
                     DT(CO("TC:nhieu_tien_bo_thu_thach"))),
    "BLHS.65.k5": VA(CO("SK:dang_trong_thoi_gian_thu_thach"), CO("SK:vi_pham_nghia_vu_thu_thach"),
                     SO("SK:vi_pham_nghia_vu_thu_thach.so_lan", tu=2, nguon_so="02 lần trở lên")),
    # Điều 69–73 (trên bản ghi SK:da_bi_ket_an; @ = thuộc tính bản ghi)
    "BLHS.69.k2": HOAC(VA(BANG("@loi", "vo_y"), SO("@hang_loai_toi", den=2, nguon_so="tội phạm ít nghiêm trọng, tội phạm nghiêm trọng")), LA("@mien_hinh_phat")),
    "BLHS.70.k1": KHONG(THUOC("@chuong", [13, 26])),
    "BLHS.71.k1": THUOC("@chuong", [13, 26]),
    "BLHS.70.k2.a": THUOC("@hinh_phat.loai", ["canh_cao", "tien", "cai_tao_khong_giam_giu", "an_treo"]),
    "BLHS.70.k2.b": VA(BANG("@hinh_phat.loai", "tu"), SO("@hinh_phat.thang", den=60, nguon_so="phạt tù đến 05 năm")),
    "BLHS.70.k2.c": VA(BANG("@hinh_phat.loai", "tu"), SO("@hinh_phat.thang", tren=60, den=180, nguon_so="từ trên 05 năm đến 15 năm")),
    "BLHS.70.k2.d": HOAC(VA(BANG("@hinh_phat.loai", "tu"), SO("@hinh_phat.thang", tren=180, nguon_so="từ trên 15 năm")),
                         THUOC("@hinh_phat.loai", ["tu_chung_than", "tu_hinh"])),
    "BLHS.71.k2.a": THUOC("@hinh_phat.loai", ["canh_cao", "cai_tao_khong_giam_giu", "an_treo"]),
    "BLHS.71.k2.b": VA(BANG("@hinh_phat.loai", "tu"), SO("@hinh_phat.thang", den=60, nguon_so="phạt tù đến 05 năm")),
    "BLHS.71.k2.c": VA(BANG("@hinh_phat.loai", "tu"), SO("@hinh_phat.thang", tren=60, den=180, nguon_so="từ trên 05 năm đến 15 năm")),
    "BLHS.71.k2.d": HOAC(VA(BANG("@hinh_phat.loai", "tu"), SO("@hinh_phat.thang", tren=180, nguon_so="trên 15 năm")),
                         THUOC("@hinh_phat.loai", ["tu_chung_than", "tu_hinh"])),
    "BLHS.71.k3": CO("SK:bi_toa_bac_don_xoa_an_tich"),
    "BLHS.51.k1": MOT_TRONG(*[GOI(x) for x in D51]),
    "BLHS.52.k1": MOT_TRONG(*[GOI(x) for x in D52]),
    "BLHS.70.k2": MOT_TRONG(*[GOI("BLHS.70.k2." + x) for x in "abcd"]),
    "BLHS.71.k2": MOT_TRONG(*[GOI("BLHS.71.k2." + x) for x in "abcd"]),
    "BLHS.70.k3": HAM("chua_xoa_an_tich", theo="BLHS.70.k3"),
    "BLHS.65.k3": CO("KN:an_treo"),
    "BLHS.72.p1": DT(CO("TC:tien_bo_ro_ret_lap_cong")),
    # BLTTHS 155
    "BLTTHS.155.k1": THUOC("khoan_dang_xet", KHOAN_155),
    "BLTTHS.155.k2": VA(CO("SK:rut_yeu_cau_khoi_to"), KHONG(CO("TC:bi_ep_buoc_rut_yeu_cau"))),
    "BLTTHS.155.k3": VA(CO("SK:rut_yeu_cau_khoi_to"), KHONG(CO("TC:bi_ep_buoc_rut_yeu_cau"))),
    # NQ04 (định nghĩa có thể kiểm bằng code)
    "NQ04.2.k6": VA(CO("SK:hanh_vi_trai_phap_luat_cua_nan_nhan"), LA("SK:hanh_vi_trai_phap_luat_cua_nan_nhan.xam_pham_nguoi_pham_toi_hoac_than_thich")),
    "NQ04.2.k9": VA(GOI("NQ04.2.k9.a"), GOI("NQ04.2.k9.b")),
    "NQ04.2.k9.a": VA(KHONG(TON_TAI("SK:da_bi_ket_an", HAM("chua_xoa_an_tich", theo="BLHS.70"))),
                      KHONG(SO("so_lan_pham_toi", tu=2, nguon_so="chưa phạm tội lần nào"))),
    "NQ04.2.k9.b": HOAC(SO("hang_loai_toi", den=1, nguon_so="mức cao nhất của khung hình phạt … phạt tù đến 03 năm"),
                        VA(CO("TC:vai_tro_khong_dang_ke"), SO("hang_loai_toi", tu=2, nguon_so="tội nghiêm trọng, rất nghiêm trọng, đặc biệt nghiêm trọng"))),
    "NQ04.2.k14": HOAC(GOI("NQ04.2.k14.a"), GOI("NQ04.2.k14.b")),
    "NQ04.2.k14.a": SO("CT:nguoi_khuyet_tat_nang.suy_giam_kha_nang_lao_dong", tu=61, den=80, nguon_so="suy giảm khả năng lao động từ 61% đến 80%"),
    "NQ04.2.k14.b": SO("CT:nguoi_khuyet_tat_nang.suy_giam_kha_nang_lao_dong", tu=81, nguon_so="suy giảm khả năng lao động từ 81% trở lên"),
    "NQ04.3.k1": CO("TC:dau_thu"),
    "NQ04.3.k2": VA(CO("TC:tu_nguyen_nop_lai_thu_loi"), SO("TC:tu_nguyen_nop_lai_thu_loi.ty_le", tu=0.5, nguon_so="ít nhất một phần hai")),
    "NQ04.3.k3": CO("TC:phuc_vu_cong_tac_dot_xuat"),
    "NQ04.3.k4": CO("TC:hoat_dong_khang_chien_chua_co_huan_chuong"),
    "NQ04.3.k5": CO("TC:co_than_nhan_anh_hung"),
    "NQ04.3.k6": CO("TC:cha_me_co_thanh_tich"),
    "NQ04.3.k7": CO("SK:bi_hai_xin_giam_nhe"),
    "NQ04.3.k8": CO("TC:bi_hai_cung_co_loi"),
    "NQ04.3.k9": VA(CO("TC:hoan_canh_gia_dinh_kho_khan_con_nho"), DT(CO("TC:hoan_canh_gia_dinh_kho_khan_con_nho", ghi_chu="03 con nhỏ dưới 15 tuổi, hoặc con khuyết tật nặng/bệnh hiểm nghèo; vợ/chồng không có việc làm; được xác nhận"))),
    "NQ04.4.k1": VA(GOI("BLHS.17.k1"), CO("TC:cau_ket_chat_che")),
    "NQ04.4.k2": VA(SO("so_lan_pham_toi", tu=5, nguon_so="từ 05 lần trở lên"), DT(CO("TC:lay_loi_bat_chinh_lam_nguon_thu_nhap"))),
    "NQ04.4.k7": VA(SO("so_lan_pham_toi", tu=2, nguon_so="từ 02 lần phạm tội trở lên"), DT(CO("TC:chua_lan_nao_bi_truy_cuu"))),
    "NQ04.4.k8": HOAC(CO("KN:tai_pham"), CO("KN:tai_pham_nguy_hiem")),
    "NQ04.4.k9": CO("TC:loi_co_y"),
    "NQ04.4.k14": VA(SO("tuoi", tu=18, nguon_so="người đã thành niên"), CO("TC:biet_ro_nguoi_bi_xui_giuc_duoi_18")),
    "NQ04.5.k1": HAM("hieu_giam_nhe_tang_nang", theo="NQ04.5.k1", it_nhat=2, it_nhat_51k1=2),
})

HQ.update({
    "BLHS.8.k1": {"loai": "khai_niem", "khai_niem": "KN:toi_pham"},
    "BLHS.9.k1.a": {"loai": "phan_loai_toi", "khai_niem": "KN:toi_it_nghiem_trong", "hang": 1},
    "BLHS.9.k1.b": {"loai": "phan_loai_toi", "khai_niem": "KN:toi_nghiem_trong", "hang": 2},
    "BLHS.9.k1.c": {"loai": "phan_loai_toi", "khai_niem": "KN:toi_rat_nghiem_trong", "hang": 3},
    "BLHS.9.k1.d": {"loai": "phan_loai_toi", "khai_niem": "KN:toi_dac_biet_nghiem_trong", "hang": 4},
    "BLHS.12.k1": {"loai": "chiu_tnhs", "pham_vi": "mọi tội phạm, trừ tội Bộ luật có quy định khác", "tinh_chat": "bat_buoc"},
    "BLHS.12.k2": {"loai": "chiu_tnhs", "pham_vi": "tội rất nghiêm trọng, đặc biệt nghiêm trọng tại các điều liệt kê", "tinh_chat": "bat_buoc"},
    "BLHS.13.p1": {"loai": "chiu_tnhs", "tinh_chat": "bat_buoc"},
    "BLHS.14.k2": {"loai": "chiu_tnhs", "pham_vi": "chuẩn bị phạm tội", "tinh_chat": "bat_buoc"},
    "BLHS.14.k3": {"loai": "chiu_tnhs", "pham_vi": "chuẩn bị phạm tội (14–16 tuổi)", "tinh_chat": "bat_buoc"},
    "BLHS.15.p1": {"loai": "khai_niem", "khai_niem": "KN:pham_toi_chua_dat"},
    "BLHS.15.p2": {"loai": "chiu_tnhs", "pham_vi": "tội phạm chưa đạt", "tinh_chat": "bat_buoc"},
    "BLHS.16.p1": {"loai": "khai_niem", "khai_niem": "KN:tu_y_nua_chung_cham_dut"},
    "BLHS.16.p2": {"loai": "mien_tnhs", "pham_vi": "tội định phạm; vẫn chịu TNHS nếu hành vi đã thực hiện đủ yếu tố tội khác", "tinh_chat": "bat_buoc"},
    "BLHS.17.k1": {"loai": "khai_niem", "khai_niem": "KN:dong_pham"},
    "BLHS.17.k2": {"loai": "khai_niem", "khai_niem": "TC:co_to_chuc"},
    "BLHS.18.k1": {"loai": "chiu_tnhs", "pham_vi": "tội che giấu tội phạm (trong trường hợp Bộ luật quy định, Điều 389 – ngoài đồ thị)", "tinh_chat": "bat_buoc"},
    "BLHS.18.k2": {"loai": "khong_chiu_tnhs", "tinh_chat": "bat_buoc"},
    "BLHS.19.k1": {"loai": "chiu_tnhs", "pham_vi": "tội không tố giác tội phạm (Điều 390 – ngoài đồ thị)", "tinh_chat": "bat_buoc"},
    "BLHS.19.k2": {"loai": "khong_chiu_tnhs", "tinh_chat": "bat_buoc"},
    "BLHS.19.k3": {"loai": "khong_chiu_tnhs", "tinh_chat": "bat_buoc"},
    "BLHS.51.k2": {"loai": "tinh_tiet_giam_nhe", "tinh_chat": "tuy_nghi", "ghi_chu": "Tòa án có thể coi; phải ghi rõ lý do"},
    "BLHS.51.k3": {"loai": "loai_tru_dung_trung", "ap_dung_cho": "BLHS.51.k1"},
    "BLHS.52.k2": {"loai": "loai_tru_dung_trung", "ap_dung_cho": "BLHS.52.k1"},
    "BLHS.53.k1": {"loai": "khai_niem", "khai_niem": "KN:tai_pham"},
    "BLHS.53.k2": {"loai": "khai_niem", "khai_niem": "KN:tai_pham_nguy_hiem"},
    "BLHS.53.k2.a": {"loai": "khai_niem", "khai_niem": "KN:tai_pham_nguy_hiem"},
    "BLHS.53.k2.b": {"loai": "khai_niem", "khai_niem": "KN:tai_pham_nguy_hiem"},
    "BLHS.54.k1": {"loai": "duoi_muc_thap_nhat", "tinh_chat": "tuy_nghi", "pham_vi": "trong khung hình phạt liền kề nhẹ hơn"},
    "BLHS.54.k2": {"loai": "duoi_muc_thap_nhat", "tinh_chat": "tuy_nghi", "pham_vi": "không bắt buộc trong khung liền kề nhẹ hơn"},
    "BLHS.54.k3": {"loai": "duoi_muc_thap_nhat", "tinh_chat": "tuy_nghi", "pham_vi": "dưới mức thấp nhất hoặc chuyển hình phạt khác nhẹ hơn"},
    "BLHS.55.k1.a": {"loai": "tong_hop_hinh_phat", "tran_thang": {"cai_tao_khong_giam_giu": 36, "tu": 360}},
    "BLHS.55.k1.b": {"loai": "tong_hop_hinh_phat", "quy_doi": "03 ngày cải tạo không giam giữ = 01 ngày tù"},
    "BLHS.55.k1.c": {"loai": "tong_hop_hinh_phat", "hinh_phat_chung": "tu_chung_than"},
    "BLHS.55.k1.d": {"loai": "tong_hop_hinh_phat", "hinh_phat_chung": "tu_hinh"},
    "BLHS.56.k1": {"loai": "tong_hop_hinh_phat", "cach": "quyết định hình phạt tội đang xét rồi tổng hợp theo Điều 55; trừ thời gian đã chấp hành"},
    "BLHS.56.k2": {"loai": "tong_hop_hinh_phat", "cach": "tổng hợp hình phạt tội mới với phần chưa chấp hành của bản án trước"},
    "BLHS.57.k2": {"loai": "muc_hinh_phat", "pham_vi": "trong khung hình phạt của điều luật cụ thể"},
    "BLHS.57.k3": {"loai": "muc_hinh_phat", "ham": "muc_toi_da_chua_dat", "noi_dung": "chung thân/tử hình → tù không quá 20 năm; tù có thời hạn → không quá 3/4 mức phạt tù điều luật quy định"},
    "BLHS.65.k1": {"loai": "an_treo", "tinh_chat": "tuy_nghi", "thu_thach_thang": [12, 60]},
    "BLHS.65.k4": {"loai": "rut_ngan_thu_thach", "tinh_chat": "tuy_nghi"},
    "BLHS.65.k3": {"loai": "hinh_phat_bo_sung", "tinh_chat": "tuy_nghi", "noi_dung": "nếu điều luật áp dụng có quy định hình phạt này"},
    "BLHS.51.k1": {"loai": "danh_sach_tinh_tiet_giam_nhe"},
    "BLHS.52.k1": {"loai": "danh_sach_tinh_tiet_tang_nang", "danh_sach_dong": True},
    "BLHS.70.k2": {"loai": "thoi_han_xoa_an_tich", "theo_diem": True},
    "BLHS.71.k2": {"loai": "thoi_han_xoa_an_tich", "theo_diem": True},
    "BLHS.65.k5": {"loai": "buoc_chap_hanh_hinh_phat_tu", "tinh_chat": "tuy_nghi",
                   "phu": "Trường hợp thực hiện hành vi phạm tội mới: bắt buộc chấp hành hình phạt bản án trước và tổng hợp theo Điều 56"},
    "BLHS.69.k2": {"loai": "khong_co_an_tich", "tinh_chat": "bat_buoc"},
    "BLHS.70.k1": {"loai": "ap_dung", "noi_dung": "đương nhiên được xóa án tích (Điều 70)"},
    "BLHS.71.k1": {"loai": "ap_dung", "noi_dung": "xóa án tích theo quyết định của Tòa án (Điều 71)"},
    "BLHS.70.k2.a": {"loai": "thoi_han_xoa_an_tich", "nam": 1}, "BLHS.70.k2.b": {"loai": "thoi_han_xoa_an_tich", "nam": 2},
    "BLHS.70.k2.c": {"loai": "thoi_han_xoa_an_tich", "nam": 3}, "BLHS.70.k2.d": {"loai": "thoi_han_xoa_an_tich", "nam": 5},
    "BLHS.71.k2.a": {"loai": "thoi_han_xoa_an_tich", "nam": 1}, "BLHS.71.k2.b": {"loai": "thoi_han_xoa_an_tich", "nam": 3},
    "BLHS.71.k2.c": {"loai": "thoi_han_xoa_an_tich", "nam": 5}, "BLHS.71.k2.d": {"loai": "thoi_han_xoa_an_tich", "nam": 7},
    "BLHS.71.k3": {"loai": "thoi_han_xin_lai", "nam_lan_dau": 1, "nam_lan_hai_tro_di": 2},
    "BLHS.72.p1": {"loai": "xoa_an_tich_dac_biet", "tinh_chat": "tuy_nghi", "dieu_kien_thoi_gian": "ít nhất một phần ba thời hạn tại khoản 2 Điều 70 và khoản 2 Điều 71"},
    "BLTTHS.155.k1": {"loai": "thu_tuc", "noi_dung": "chỉ được khởi tố khi có yêu cầu của bị hại hoặc người đại diện", "tinh_chat": "bat_buoc"},
    "BLTTHS.155.k2": {"loai": "thu_tuc", "noi_dung": "vụ án phải được đình chỉ", "tinh_chat": "bat_buoc"},
    "BLTTHS.155.k3": {"loai": "thu_tuc", "noi_dung": "không có quyền yêu cầu lại", "tinh_chat": "bat_buoc"},
    "NQ04.4.k2": {"loai": "khai_niem", "khai_niem": "TC:co_tinh_chat_chuyen_nghiep"},
    "NQ04.4.k7": {"loai": "khai_niem", "khai_niem": "TC:pham_toi_02_lan_tro_len"},
    "NQ04.2.k9.a": {"loai": "khai_niem", "khai_niem": "TC:pham_toi_lan_dau"},
    "NQ04.2.k14": {"loai": "khai_niem", "khai_niem": "CT:nguoi_khuyet_tat_nang"},
    "NQ04.5.k1": {"loai": "dieu_kien_ap_dung", "ap_dung_cho": "BLHS.54.k1"},
})
for _x in D51:
    HQ[_x] = {"loai": "tinh_tiet_giam_nhe", "tinh_chat": "bat_buoc"}
for _x in D52:
    HQ[_x] = {"loai": "tinh_tiet_tang_nang", "tinh_chat": "bat_buoc"}

# ------------------------------------------------------------------ vai trò phần chung
VT_CHUNG = {
    "BLHS.8": ["DINH_NGHIA"], "BLHS.9": ["DINH_NGHIA"], "BLHS.10": ["DINH_NGHIA"], "BLHS.11": ["DINH_NGHIA"],
    "BLHS.12": ["DIEU_KIEN_AP_DUNG"], "BLHS.13": ["NGUYEN_TAC"], "BLHS.14.k1": ["DINH_NGHIA"], "BLHS.14": ["DIEU_KIEN_AP_DUNG"],
    "BLHS.15.p1": ["DINH_NGHIA"], "BLHS.15.p2": ["NGUYEN_TAC"], "BLHS.16.p1": ["DINH_NGHIA"], "BLHS.16.p2": ["NGUYEN_TAC", "LOAI_TRU"],
    "BLHS.17": ["DINH_NGHIA"], "BLHS.17.k4": ["NGUYEN_TAC"],
    "BLHS.18.k1": ["DINH_NGHIA", "DIEU_KIEN_AP_DUNG"], "BLHS.18.k2": ["LOAI_TRU"],
    "BLHS.19.k1": ["DINH_NGHIA", "DIEU_KIEN_AP_DUNG"], "BLHS.19.k2": ["LOAI_TRU"], "BLHS.19.k3": ["LOAI_TRU"],
    "BLHS.50": ["NGUYEN_TAC"], "BLHS.51.k1": ["TINH_TIET"], "BLHS.51.k2": ["TINH_TIET"], "BLHS.51.k3": ["LOAI_TRU"],
    "BLHS.52.k1": ["TINH_TIET"], "BLHS.52.k2": ["LOAI_TRU"], "BLHS.53": ["DINH_NGHIA"],
    "BLHS.54": ["DIEU_KIEN_AP_DUNG"], "BLHS.55": ["NGUYEN_TAC"], "BLHS.56": ["NGUYEN_TAC"], "BLHS.57": ["NGUYEN_TAC"],
    "BLHS.58": ["NGUYEN_TAC"], "BLHS.65": ["DIEU_KIEN_AP_DUNG"], "BLHS.65.k2": ["THU_TUC"],
    "BLHS.69.k1": ["NGUYEN_TAC"], "BLHS.69.k2": ["DINH_NGHIA", "LOAI_TRU"], "BLHS.70": ["DIEU_KIEN_AP_DUNG"], "BLHS.70.k4": ["THU_TUC"],
    "BLHS.71": ["DIEU_KIEN_AP_DUNG"], "BLHS.72": ["DIEU_KIEN_AP_DUNG"], "BLHS.73": ["NGUYEN_TAC"],
    "BLTTHS.155": ["THU_TUC", "DIEU_KIEN_AP_DUNG"],
    "NQ04.1": ["NGUYEN_TAC"], "NQ04.2": ["DINH_NGHIA"], "NQ04.3": ["TINH_TIET"], "NQ04.4": ["DINH_NGHIA"],
    "NQ04.5": ["NGUYEN_TAC"], "NQ04.6": ["NGUYEN_TAC"], "NQ04.3.k10": ["NGUYEN_TAC"],
}


def vai_tro_chung(nid):
    """Tra vai trò theo id cụ thể nhất (điểm → khoản → điều)."""
    parts = nid.split(".")
    for i in range(len(parts), 1, -1):
        key = ".".join(parts[:i])
        if key in VT_CHUNG:
            return list(VT_CHUNG[key])
    return ["NGUYEN_TAC"]


# Điều áp dụng chung (luôn xét, không cần cạnh)
AP_DUNG_CHUNG = {"BLHS.%d" % n for n in [8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 50, 51, 52, 53, 54, 55, 56, 57, 58, 65, 69, 70, 71, 72, 73]}

# Cạnh LOAI_TRU viết tay: (nguồn, đích, loại, ghi chú)
LOAI_TRU = [
    ("BLHS.51.k3", "BLHS.51.k1", "khong_dung_trung", "tình tiết đã là dấu hiệu định tội/định khung thì không coi là giảm nhẹ"),
    ("BLHS.52.k2", "BLHS.52.k1", "khong_dung_trung", "tình tiết đã là dấu hiệu định tội/định khung thì không coi là tăng nặng"),
    ("NQ04.5.k2", "BLHS.52.k1", "khong_dung_trung", "tình tiết định khung đồng thời là tăng nặng: chỉ áp dụng định khung cao nhất / 01 tình tiết"),
    ("BLHS.142", "BLHS.145.k1", "ngoai_le", "nếu không thuộc trường hợp quy định tại Điều 142"),
    ("BLHS.144", "BLHS.145.k1", "ngoai_le", "nếu không thuộc trường hợp quy định tại Điều 144"),
    ("BLHS.255", "BLHS.256.k1", "ngoai_le", "nếu không thuộc trường hợp quy định tại Điều 255"),
    ("BLHS.219", "BLHS.177.k1", "ngoai_le", "nếu không thuộc trường hợp quy định tại Điều 219 (ngoài đồ thị)"),
    ("BLHS.220", "BLHS.177.k1", "ngoai_le", "nếu không thuộc trường hợp quy định tại Điều 220 (ngoài đồ thị)"),
    ("BLHS.134.k4.b", "BLHS.134.k3.a", "ngoai_le", "nếu không thuộc trường hợp quy định tại điểm b khoản 4"),
    ("BLHS.18.k2", "BLHS.18.k1", "ngoai_le", "thân thích không chịu TNHS (trừ an ninh quốc gia, đặc biệt nghiêm trọng)"),
    ("BLHS.19.k2", "BLHS.19.k1", "ngoai_le", "thân thích không chịu TNHS (trừ Chương XIII, đặc biệt nghiêm trọng)"),
    ("BLHS.19.k3", "BLHS.19.k1", "ngoai_le", "người bào chữa không chịu TNHS (có ngoại lệ)"),
    ("BLHS.69.k2", "BLHS.70", "ngoai_le", "không bị coi là có án tích thì không cần xét xóa"),
    ("BLHS.69.k2", "BLHS.71", "ngoai_le", "không bị coi là có án tích thì không cần xét xóa"),
    ("BLHS.71.k1", "BLHS.70.k1", "khong_giao_nhau", "Chương XIII, XXVI theo Điều 71; còn lại theo Điều 70"),
    ("BLHS.16.p2", "BLHS.15.p2", "ngoai_le", "tự ý nửa chừng chấm dứt được miễn TNHS về tội định phạm"),
    ("BLTTHS.155.k2", "BLTTHS.155.k1", "ngoai_le", "rút yêu cầu khởi tố → đình chỉ (trừ bị ép buộc)"),
    ("BLHS.141.k2", "BLHS.141.k4", "uu_tien", "thuộc khoản 2 hoặc 3 thì xử theo mức hình phạt khoản đó"),
    ("BLHS.141.k3", "BLHS.141.k4", "uu_tien", "thuộc khoản 2 hoặc 3 thì xử theo mức hình phạt khoản đó"),
]


# ------------------------------------------------------------------ dựng biểu thức cho điều tội
def _norm(t):
    return t.strip().rstrip(";.").strip()


DRUG_ENT = [("Nhựa thuốc phiện, nhựa cần sa hoặc cao côca", "DT:mt_nhua_thuoc_phien_can_sa_coca"),
            ("Heroine, Cocaine, Methamphetamine, Amphetamine, Ketamine, Fentanyl, MDMA hoặc XLR-11", "DT:mt_heroine_cocaine_nhom"),
            ("Lá cây côca; lá khát", "DT:mt_la_coca_can_sa"),
            ("Quả thuốc phiện khô", "DT:mt_qua_thuoc_phien_kho"),
            ("Quả thuốc phiện tươi", "DT:mt_qua_thuoc_phien_tuoi"),
            ("Các chất ma túy khác ở thể rắn", "DT:mt_khac_the_ran"),
            ("Các chất ma túy khác ở thể lỏng", "DT:mt_khac_the_long")]


def bt_diem_tu_dong(node, dieu, khoan):
    """Biểu thức cho một điểm của điều tội. Trả (biểu thức, nguồn) hoặc (None, None)."""
    nid = node["id"]
    t = _norm(node["nguyen_van"])
    if nid in BT_TAY:
        return BT_TAY[nid], "tay"
    if t in CUM:
        return CUM[t], "cum"
    for prefix, ent in DRUG_ENT:
        if t.startswith(prefix):
            leaf = drug_leaf(t, ent)
            if leaf:
                return VA(CO(ent), leaf), "regex"
    if t.startswith("Có 02 chất ma túy trở lên"):
        rs = lop1.refs(t, dieu["van_ban"], dieu["so"], khoan["so"])
        return VA(SO("DT:mt_nhieu_chat.so_chat", tu=2, nguon_so="02 chất ma túy trở lên"),
                  DT(THUOC("DT:mt_nhieu_chat.tuong_duong_diem", [lop1.ref_id(r) for r in rs]))), "regex"
    if "tỷ lệ tổn thương cơ thể" in t:
        n = 2 if "02 người trở lên" in t else 1
        leaf = pct_leaf(t, it_nhat=n)
        parts = [leaf]
        if "rối loạn tâm thần" in t and not t.startswith("Gây thương tích"):
            parts.insert(0, CO("SK:gay_roi_loan_tam_than"))
        if "nhưng thuộc một trong các trường hợp quy định tại" in t:
            rs = lop1.refs(t, dieu["van_ban"], dieu["so"], khoan["so"])
            parts.append(MOT_TRONG(*[GOI(lop1.ref_id(r)) for r in rs]))
        if "nếu không thuộc trường hợp quy định tại" in t:
            rs = lop1.refs(t, dieu["van_ban"], dieu["so"], khoan["so"])
            parts.append(KHONG(HOAC(*[GOI(lop1.ref_id(r)) for r in rs])))
        if "dẫn đến chết người" in t or "gây chết người" in t:
            return HOAC(VA(*parts), CO("SK:hau_qua_chet_nguoi")), "regex"
        return (VA(*parts) if len(parts) > 1 else parts[0]), "regex"
    leaf = money_leaf(t, money_var(dieu["so"]))
    if leaf:
        if t.startswith("Chiếm đoạt") or t.startswith("Tài sản trị giá") or t.startswith("Gây thiệt hại"):
            hv = {"177": "HV:su_dung_trai_phep_tai_san", "178": "HV:huy_hoai_lam_hu_hong_tai_san"}.get(dieu["so"], "HV:chiem_doat_tai_san")
            if t.startswith("Chiếm đoạt"):
                return VA(CO(hv), leaf), "regex"
        return leaf, "regex"
    return None, None


def bt_khoan_dieu_toi(dieu, k):
    """Biểu thức cho khoản của điều tội."""
    nid = k["id"]
    t = k["nguyen_van"]
    did = dieu["id"]
    if nid in BT_TAY:
        return BT_TAY[nid], "tay"
    pts = [GOI(p["id"]) for p in k["diem"] if not p.get("bai_bo")]
    if t.startswith("Người phạm tội còn có thể bị"):
        return GOI(did), "mau"
    if k["so"] == 1:
        m = re.search(r"trị giá từ ([\d.]+) đồng đến dưới ([\d.]+) đồng hoặc dưới ([\d.]+) đồng nhưng thuộc một trong các trường hợp sau đây", t)
        if m:
            var = money_var(dieu["so"])
            return VA(GOI(did), HOAC(SO(var, tu=num(m.group(1)), duoi=num(m.group(2)), nguon_so=m.group(0).split(" hoặc")[0]),
                                     VA(SO(var, duoi=num(m.group(3)), nguon_so="dưới %s đồng" % m.group(3)), MOT_TRONG(*pts)))), "mau"
        m = re.search(r"tỷ lệ tổn thương cơ thể từ (\d+)% đến (\d+)% hoặc dưới (\d+)% nhưng thuộc một trong các trường hợp sau đây", t)
        if m:
            return VA(GOI(did), HOAC(DEM("ty_le_ton_thuong", 1, tu=int(m.group(1)), den=int(m.group(2)), nguon_so="từ %s%% đến %s%%" % (m.group(1), m.group(2))),
                                     VA(DEM("ty_le_ton_thuong", 1, duoi=int(m.group(3)), nguon_so="dưới %s%%" % m.group(3)), MOT_TRONG(*pts)))), "mau"
        if "thuộc một trong các trường hợp sau đây" in t and pts:
            return VA(GOI(did), MOT_TRONG(*pts)), "mau"
        return GOI(did), "mau"
    # khoản khung tăng nặng
    if pts:
        return VA(GOI(did), MOT_TRONG(*pts)), "mau"
    head = t.split("thì bị")[0]
    leaf = money_leaf(head, money_var(dieu["so"]))
    if leaf:
        return VA(GOI(did), leaf), "regex"
    return None, None


def vai_tro_dieu_toi(dieu, k, p=None):
    t = k["nguyen_van"]
    if p is not None:
        if p.get("bai_bo"):
            return []
        if "KHUNG_HP" in vai_tro_dieu_toi(dieu, k) and "CAU_THANH" not in vai_tro_dieu_toi(dieu, k):
            return ["TINH_TIET_DINH_KHUNG"]
        if "thực hiện một trong các hành vi sau đây" in t:
            return ["CAU_THANH"]
        return ["DIEU_KIEN"]
    if t.startswith("Người phạm tội còn có thể bị"):
        return ["HP_BO_SUNG"]
    roles = []
    if t.startswith("Người nào") and "chuẩn bị" not in t.split("thì bị")[0][:40]:
        roles.append("CAU_THANH")
    if "chuẩn bị" in t.split("thì bị")[0]:
        roles.append("DIEU_KIEN")
    if "thì bị" in t:
        roles.append("KHUNG_HP")
    if "KHUNG_HP" in roles and "CAU_THANH" not in roles and not k["diem"] and "chuẩn bị" not in t:
        roles.append("TINH_TIET_DINH_KHUNG")
    return roles
