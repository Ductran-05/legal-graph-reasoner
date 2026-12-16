"""Lớp 2: từ vựng thực thể dùng chung (ontology nhẹ) và quan hệ giữa thực thể.

Mỗi thực thể:
  id         "<LOẠI>:<tên_không_dấu>"; LOẠI thuộc danh sách đóng HV, DT, CT, SK, TT, TC, KN
  ten        tên đọc được
  mau        các cụm chữ xuất hiện NGUYÊN VĂN trong luật (dùng làm bằng chứng cho triplet)
  goi_khac   cách nói đời thường để khớp câu hỏi (tra.py)
  nguon      "input" (LLM điền vào phiếu sự kiện) | "derived" (code tự tính, LLM không điền)
  dinh_tinh  True nếu code không tự quyết được (LLM đánh giá kèm lý do)
  thuoc_tinh thuộc tính sự kiện được phép (đọc bằng cú pháp THỰC_THỂ.thuộc_tính hoặc @thuộc_tính)
  dinh_nghia biểu thức để code tự suy ra khi phiếu không ghi thực thể này (tuỳ chọn)
  ham        tên hàm code tính (chỉ cho derived)
"""
from bt import SO, DEM, CO, HOAC, VA, HAM

THUC_THE = []


def E(id_, ten, mau=(), goi_khac=(), nguon="input", **kw):
    d = {"id": id_, "loai": id_.split(":")[0], "ten": ten, "mau": list(mau),
         "goi_khac": list(goi_khac), "nguon": nguon}
    d.update(kw)
    # suy_ra_duoc: có cách suy ra trong đồ thị (định nghĩa, tuổi, hàm, node suy_ra_theo).
    # Thực thể "input" mà suy_ra_duoc = true: phiếu có thể ghi thẳng; nếu không ghi, code tự suy ra.
    d["suy_ra_duoc"] = nguon == "derived" or any(k in kw for k in ("suy_ra_theo", "dinh_nghia", "dinh_nghia_tuoi", "ham"))
    THUC_THE.append(d)


ATTR_KET_AN = {
    "toi": "id điều luật của tội đã bị kết án, ví dụ BLHS.175 (có thể là danh sách)",
    "khoan": "id khoản đã bị kết án nếu biết, ví dụ BLHS.175.k1 (để code suy ra loại tội)",
    "hang_loai_toi": "1 ít nghiêm trọng, 2 nghiêm trọng, 3 rất nghiêm trọng, 4 đặc biệt nghiêm trọng (nếu không có 'khoan')",
    "loi": "co_y | vo_y",
    "hinh_phat": "{loai: tu|an_treo|canh_cao|tien|cai_tao_khong_giam_giu|tu_chung_than|tu_hinh, thang: số tháng tù/CTKGG, thu_thach_thang: số tháng thử thách}",
    "ngay_chap_hanh_xong": "YYYY-MM-DD: ngày chấp hành xong hình phạt chính hoặc hết thời gian thử thách án treo",
    "thang_tu_khi_chap_hanh_xong": "số tháng từ khi chấp hành xong tới ngày phạm tội mới (thay cho ngày, nếu câu hỏi chỉ nói 'ra tù được 1 năm')",
    "ngay_het_thoi_hieu_thi_hanh": "YYYY-MM-DD (Điều 70 k3)",
    "da_chap_hanh_xong_hp_bo_sung": "true/false",
    "ngay_xong_hp_bo_sung": "YYYY-MM-DD",
    "mien_hinh_phat": "true nếu được miễn hình phạt (Điều 69 k2)",
    "da_duoc_xoa_an_tich": "true/false nếu câu hỏi nói rõ",
    "la_tai_pham": "true nếu lần kết án đó đã là tái phạm (Điều 53 k2 b)",
}

# ======================================================================= HV
E("HV:chiem_doat_tai_san", "chiếm đoạt tài sản", ["chiếm đoạt tài sản", "chiếm đoạt"],
  ["lấy tài sản", "chiếm đoạt", "lấy của người khác", "chiếm lấy"])
E("HV:trom_cap", "trộm cắp tài sản", ["trộm cắp"], ["trộm", "ăn trộm", "ăn cắp", "lấy trộm", "lén lút lấy", "móc túi", "chôm"])
E("HV:cuop_giat", "cướp giật tài sản", ["cướp giật"], ["giật", "giật túi", "giật điện thoại", "giật dây chuyền", "giật đồ"])
E("HV:cong_nhien_chiem_doat", "công nhiên chiếm đoạt tài sản", ["công nhiên chiếm đoạt"], ["công khai lấy", "ngang nhiên lấy", "lấy công khai"])
E("HV:dung_thu_doan_gian_doi", "dùng thủ đoạn gian dối", ["thủ đoạn gian dối"],
  ["lừa", "lừa đảo", "lừa gạt", "gian dối", "giả danh", "nói dối để lấy", "lừa tiền"])
E("HV:nhan_tai_san_qua_hop_dong", "vay, mượn, thuê hoặc nhận tài sản bằng hợp đồng",
  ["Vay, mượn, thuê tài sản", "bằng hình thức hợp đồng"],
  ["vay tiền", "mượn xe", "mượn tài sản", "thuê xe", "nhận hàng", "giữ hộ", "cầm hộ", "vay", "mượn", "thuê"])
E("HV:bo_tron", "bỏ trốn để chiếm đoạt", ["bỏ trốn"], ["bỏ trốn", "trốn mất", "ôm tiền bỏ trốn", "cắt liên lạc"])
E("HV:co_tinh_khong_tra", "đến hạn có điều kiện nhưng cố tình không trả", ["cố tình không trả"], ["không trả", "quỵt", "không chịu trả", "xù nợ"])
E("HV:su_dung_tai_san_vao_muc_dich_bat_hop_phap", "sử dụng tài sản vào mục đích bất hợp pháp",
  ["mục đích bất hợp pháp"], ["dùng tiền vay để đánh bạc", "dùng tài sản vào việc phạm pháp"])
E("HV:dung_vu_luc", "dùng vũ lực", ["dùng vũ lực"], ["đánh", "đấm", "đạp", "khống chế", "vật ngã", "bóp cổ"])
E("HV:de_doa_dung_vu_luc", "đe dọa dùng vũ lực (ngay tức khắc)", ["đe dọa dùng vũ lực", "đe doạ dùng vũ lực"],
  ["dí dao", "kề dao", "chĩa súng", "dọa đánh ngay"])
E("HV:hanh_vi_lam_te_liet_chong_cu", "hành vi khác làm người bị tấn công không thể chống cự",
  ["lâm vào tình trạng không thể chống cự"], ["chuốc thuốc mê", "xịt hơi cay", "đánh thuốc mê"])
E("HV:bat_coc_lam_con_tin", "bắt cóc người khác làm con tin", ["bắt cóc"], ["bắt cóc", "giữ người đòi tiền chuộc", "đòi tiền chuộc"])
E("HV:de_doa_se_dung_vu_luc_uy_hiep_tinh_than", "đe dọa sẽ dùng vũ lực hoặc uy hiếp tinh thần",
  ["đe dọa sẽ dùng vũ lực", "uy hiếp tinh thần"], ["tống tiền", "dọa tung ảnh", "dọa đánh nếu không đưa tiền", "đòi tiền bảo kê", "uy hiếp"])
E("HV:chiem_giu_trai_phep", "cố tình không trả lại tài sản bị giao nhầm hoặc tìm được, bắt được",
  ["cố tình không trả lại", "không giao nộp"], ["nhặt được không trả", "chuyển nhầm tiền không trả", "nhặt được của rơi", "giữ của rơi"])
E("HV:su_dung_trai_phep_tai_san", "sử dụng trái phép tài sản của người khác", ["sử dụng trái phép tài sản"],
  ["tự ý dùng xe người khác", "lấy xe đi rồi trả", "dùng tạm"])
E("HV:huy_hoai_lam_hu_hong_tai_san", "hủy hoại hoặc cố ý làm hư hỏng tài sản", ["hủy hoại", "cố ý làm hư hỏng"],
  ["đập phá", "đốt xe", "phá hoại", "làm hỏng", "đốt nhà", "phá tài sản"])
E("HV:thieu_trach_nhiem_de_thiet_hai_tai_san", "thiếu trách nhiệm để mất mát, hư hỏng, lãng phí tài sản",
  ["thiếu trách nhiệm"], ["lơ là để mất tài sản cơ quan", "thiếu trách nhiệm"])
E("HV:vo_y_gay_thiet_hai_tai_san", "vô ý gây thiệt hại cho tài sản", ["vô ý gây thiệt hại"], ["sơ ý làm cháy", "vô tình làm hỏng"])
E("HV:co_y_gay_thuong_tich", "cố ý gây thương tích hoặc gây tổn hại cho sức khỏe",
  ["gây thương tích", "gây tổn hại cho sức khỏe", "gây tổn hại sức khỏe"],
  ["đánh người", "đâm", "chém", "đánh bị thương", "gây thương tích", "hành hung", "ẩu đả", "đánh nhau"])
E("HV:giao_cau", "giao cấu", ["giao cấu"], ["quan hệ tình dục", "ăn nằm", "ngủ với", "quan hệ"])
E("HV:quan_he_tinh_duc_khac", "thực hiện hành vi quan hệ tình dục khác", ["quan hệ tình dục khác"], ["quan hệ bằng miệng", "xâm hại tình dục"])
E("HV:cuong_ep_mien_cuong_giao_cau", "dùng thủ đoạn khiến nạn nhân miễn cưỡng giao cấu",
  ["miễn cưỡng giao cấu", "miễn cưỡng thực hiện"], ["ép quan hệ", "cưỡng dâm", "ép buộc quan hệ"])
E("HV:dam_o", "hành vi dâm ô", ["dâm ô"], ["sờ mó", "sàm sỡ", "dâm ô", "động chạm vùng kín"])
E("HV:san_xuat_trai_phep_ma_tuy", "sản xuất trái phép chất ma túy", ["sản xuất trái phép chất ma túy"], ["sản xuất ma túy", "điều chế ma túy", "chế ma túy", "nấu ma túy", "trồng cần sa để chế"])
E("HV:tang_tru_trai_phep_ma_tuy", "tàng trữ trái phép chất ma túy", ["tàng trữ trái phép chất ma túy"], ["tàng trữ", "cất giữ ma túy", "giữ ma túy", "mang theo ma túy", "cất ma túy"])
E("HV:van_chuyen_trai_phep_ma_tuy", "vận chuyển trái phép chất ma túy", ["vận chuyển trái phép chất ma túy"], ["vận chuyển", "chở ma túy", "vận chuyển ma túy", "xách ma túy hộ"])
E("HV:mua_ban_trai_phep_ma_tuy", "mua bán trái phép chất ma túy", ["mua bán trái phép chất ma túy", "bán ma túy"], ["mua bán", "bán ma túy", "buôn ma túy", "bán lẻ ma túy"])
E("HV:chiem_doat_chat_ma_tuy", "chiếm đoạt chất ma túy", ["chiếm đoạt chất ma túy"], ["cướp ma túy", "trộm ma túy"])
E("HV:to_chuc_su_dung_ma_tuy", "tổ chức sử dụng trái phép chất ma túy", ["tổ chức sử dụng trái phép chất ma túy"], ["rủ nhau sử dụng ma túy", "tổ chức bay lắc", "chuẩn bị ma túy cho người khác dùng"])
E("HV:chua_chap_su_dung_ma_tuy", "chứa chấp việc sử dụng trái phép chất ma túy", ["chứa chấp việc sử dụng trái phép chất ma túy", "cho thuê, cho mượn địa điểm"],
  ["cho mượn phòng để chơi ma túy", "cho dùng ma túy tại nhà"])
E("HV:danh_bac_trai_phep", "đánh bạc trái phép", ["đánh bạc"], ["đánh bài ăn tiền", "cá độ", "chơi lô đề", "đánh bạc", "xóc đĩa", "cờ bạc"])
E("HV:to_chuc_danh_bac_ga_bac", "tổ chức đánh bạc hoặc gá bạc", ["tổ chức đánh bạc", "gá bạc", "Tổ chức cho"], ["tổ chức sòng bạc", "chứa bạc", "mở sòng", "làm cái"])
E("HV:che_giau_toi_pham", "che giấu người phạm tội, dấu vết, tang vật", ["che giấu"], ["che giấu", "giấu giùm", "tiêu thụ tang vật"])
E("HV:khong_to_giac", "không tố giác tội phạm", ["không tố giác"], ["biết mà không báo", "không báo công an"])

# ======================================================================= DT
E("DT:tai_san_cua_nguoi_khac", "tài sản của người khác", ["tài sản của người khác"],
  ["đồ của người khác", "tiền của người khác", "xe của người khác", "điện thoại", "xe máy", "tài sản"])
E("DT:tai_san_nha_nuoc_co_quan_to_chuc", "tài sản của Nhà nước, cơ quan, tổ chức, doanh nghiệp",
  ["tài sản của Nhà nước, cơ quan, tổ chức, doanh nghiệp"], ["tài sản công", "tài sản cơ quan", "tài sản công ty nhà nước"])
E("DT:phuong_tien_kiem_song_chinh", "phương tiện kiếm sống chính của người bị hại và gia đình họ",
  ["phương tiện kiếm sống chính"], ["xe chạy xe ôm", "công cụ làm ăn duy nhất", "chiếc xe kiếm sống", "máy duy nhất để làm việc", "kế sinh nhai"])
E("DT:di_vat_co_vat", "di vật, cổ vật", ["di vật, cổ vật"], ["đồ cổ", "cổ vật", "di vật"])
E("DT:bao_vat_quoc_gia", "bảo vật quốc gia", ["bảo vật quốc gia"], ["bảo vật"])
E("DT:hang_cuu_tro", "hàng cứu trợ", ["hàng cứu trợ"], ["hàng cứu trợ", "đồ cứu trợ", "tiền cứu trợ"])
E("DT:tai_san_bi_giao_nham_tim_duoc", "tài sản bị giao nhầm hoặc do mình tìm được, bắt được",
  ["bị giao nhầm hoặc do mình tìm được, bắt được"], ["chuyển khoản nhầm", "nhặt được", "giao nhầm", "của rơi"])
E("DT:chat_ma_tuy", "chất ma túy", ["chất ma túy", "ma túy"], ["ma túy", "hàng trắng", "ma túy đá", "heroin", "cần sa", "thuốc lắc", "ke"])
E("DT:mt_nhua_thuoc_phien_can_sa_coca", "nhựa thuốc phiện, nhựa cần sa hoặc cao côca",
  ["Nhựa thuốc phiện, nhựa cần sa hoặc cao côca"], ["nhựa thuốc phiện", "nhựa cần sa", "cao côca", "thuốc phiện"],
  thuoc_tinh={"khoi_luong_gam": "khối lượng (gam)"})
E("DT:mt_heroine_cocaine_nhom", "Heroine, Cocaine, Methamphetamine, Amphetamine, Ketamine, Fentanyl, MDMA hoặc XLR-11",
  ["Heroine, Cocaine, Methamphetamine, Amphetamine, Ketamine, Fentanyl, MDMA hoặc XLR-11"],
  ["heroin", "heroine", "cocaine", "ma túy đá", "methamphetamine", "hồng phiến", "thuốc lắc", "mdma", "ketamine", "ke", "fentanyl"],
  thuoc_tinh={"khoi_luong_gam": "khối lượng (gam)"})
E("DT:mt_la_coca_can_sa", "lá cây côca, lá khát, lá/rễ/thân/cành/hoa/quả cây cần sa hoặc bộ phận cây khác có chứa chất ma túy",
  ["Lá cây côca; lá khát"], ["lá cần sa", "cây cần sa khô", "lá khát", "bồ đà"], thuoc_tinh={"khoi_luong_gam": "khối lượng (gam)"})
E("DT:mt_qua_thuoc_phien_kho", "quả thuốc phiện khô", ["Quả thuốc phiện khô"], ["quả thuốc phiện khô"], thuoc_tinh={"khoi_luong_gam": "khối lượng (gam)"})
E("DT:mt_qua_thuoc_phien_tuoi", "quả thuốc phiện tươi", ["Quả thuốc phiện tươi"], ["quả thuốc phiện tươi"], thuoc_tinh={"khoi_luong_gam": "khối lượng (gam)"})
E("DT:mt_khac_the_ran", "các chất ma túy khác ở thể rắn", ["Các chất ma túy khác ở thể rắn"], ["ma túy dạng viên khác", "ma túy rắn khác"], thuoc_tinh={"khoi_luong_gam": "khối lượng (gam)"})
E("DT:mt_khac_the_long", "các chất ma túy khác ở thể lỏng", ["Các chất ma túy khác ở thể lỏng"], ["ma túy dạng lỏng", "nước vui"], thuoc_tinh={"the_tich_ml": "thể tích (ml)"})
E("DT:mt_nhieu_chat", "02 chất ma túy trở lên", ["Có 02 chất ma túy trở lên"], ["nhiều loại ma túy", "cả ma túy đá và heroin"],
  thuoc_tinh={"so_chat": "số chất ma túy", "tuong_duong_diem": "id điểm mà tổng lượng tương đương (người/LLM xác định theo văn bản quy đổi, ngoài đồ thị)"})
E("DT:tien_hien_vat_danh_bac", "tiền hoặc hiện vật dùng đánh bạc", ["hiện vật dùng đánh bạc", "tiền hay hiện vật"], ["tiền đánh bạc", "tiền cược", "tiền trên chiếu bạc"])

# ======================================================================= CT
E("CT:nguoi_bi_hai", "người bị hại", ["người bị hại", "bị hại", "nạn nhân"], ["nạn nhân", "người bị mất đồ", "chủ tài sản", "người bị đánh"])
E("CT:nguoi_duoi_16_tuoi", "người dưới 16 tuổi", ["người dưới 16 tuổi"], ["trẻ em", "học sinh cấp 2", "bé", "cháu bé", "em nhỏ"],
  dinh_nghia_tuoi={"duoi": 16})
E("CT:nguoi_duoi_13_tuoi", "người dưới 13 tuổi", ["người dưới 13 tuổi"], ["bé gái 12 tuổi", "trẻ dưới 13"], dinh_nghia_tuoi={"duoi": 13})
E("CT:nguoi_duoi_10_tuoi", "người dưới 10 tuổi", ["người dưới 10 tuổi"], ["trẻ dưới 10 tuổi"], dinh_nghia_tuoi={"duoi": 10})
E("CT:nguoi_tu_du_13_den_duoi_16_tuoi", "người từ đủ 13 tuổi đến dưới 16 tuổi", ["người từ đủ 13 tuổi đến dưới 16 tuổi"], ["14 tuổi", "15 tuổi", "13 tuổi"],
  dinh_nghia_tuoi={"tu": 13, "duoi": 16})
E("CT:nguoi_tu_du_16_den_duoi_18_tuoi", "người từ đủ 16 tuổi đến dưới 18 tuổi", ["người từ đủ 16 tuổi đến dưới 18 tuổi"], ["16 tuổi", "17 tuổi", "vị thành niên"],
  dinh_nghia_tuoi={"tu": 16, "duoi": 18})
E("CT:nguoi_tu_du_13_den_duoi_18_tuoi", "người từ đủ 13 tuổi đến dưới 18 tuổi", ["người từ đủ 13 tuổi đến dưới 18 tuổi"], ["người chưa thành niên"],
  dinh_nghia_tuoi={"tu": 13, "duoi": 18})
E("CT:nguoi_duoi_18_tuoi", "người dưới 18 tuổi", ["người dưới 18 tuổi"], ["người chưa thành niên", "trẻ vị thành niên"], dinh_nghia_tuoi={"duoi": 18})
E("CT:nguoi_du_70_tuoi", "người đủ 70 tuổi trở lên", ["đủ 70 tuổi trở lên"], ["cụ già", "người già 70 tuổi", "ông cụ", "bà cụ"], dinh_nghia_tuoi={"tu": 70})
E("CT:phu_nu_co_thai", "phụ nữ có thai", ["phụ nữ có thai", "phụ nữ mà biết là có thai"], ["bà bầu", "đang mang thai", "có bầu"])
E("CT:nguoi_gia_yeu_om_dau", "người già yếu, ốm đau", ["người già yếu"], ["người già", "người ốm", "người bệnh"])
E("CT:nguoi_khong_the_tu_ve", "người không có khả năng tự vệ / ở trong tình trạng không thể tự vệ được",
  ["không có khả năng tự vệ", "không thể tự vệ được"], ["đang ngủ say", "say rượu bất tỉnh", "bị trói", "hôn mê", "không chống cự được"])
E("CT:ong_ba_cha_me_thay_co", "ông, bà, cha, mẹ, thầy giáo, cô giáo của mình", ["ông, bà, cha, mẹ, thầy giáo, cô giáo"], ["đánh bố", "đánh mẹ", "đánh thầy giáo", "đánh cô giáo"])
E("CT:nguoi_nuoi_duong_chua_benh_cho_minh", "người nuôi dưỡng, chữa bệnh cho mình", ["người nuôi dưỡng, chữa bệnh cho mình"], ["bác sĩ chữa cho mình", "người nuôi mình"])
E("CT:nguoi_thi_hanh_cong_vu", "người đang thi hành công vụ", ["người đang thi hành công vụ"], ["công an đang làm nhiệm vụ", "cảnh sát giao thông", "cán bộ đang làm nhiệm vụ"])
E("CT:nguoi_duoc_minh_cham_soc_giao_duc_chua_benh", "người mà người phạm tội có trách nhiệm chăm sóc, giáo dục, chữa bệnh",
  ["có trách nhiệm chăm sóc, giáo dục, chữa bệnh"], ["học sinh của mình", "bệnh nhân của mình", "con nuôi", "cháu được giao chăm sóc"])
E("CT:nguoi_khuyet_tat_nang", "người khuyết tật nặng hoặc khuyết tật đặc biệt nặng", ["khuyết tật nặng"], ["người tàn tật", "khuyết tật"],
  thuoc_tinh={"suy_giam_kha_nang_lao_dong": "% suy giảm khả năng lao động (NQ04 Đ2 k14)"})
E("CT:nguoi_bi_han_che_kha_nang_nhan_thuc", "người bị hạn chế khả năng nhận thức", ["người bị hạn chế khả năng nhận thức"], ["người thiểu năng", "người tâm thần"])
E("CT:nguoi_le_thuoc", "người lệ thuộc người phạm tội (vật chất, tinh thần, công tác…)", ["lệ thuộc mình"], ["nhân viên cấp dưới", "người giúp việc", "người phụ thuộc"])
E("CT:nguoi_dang_cai_nghien", "người đang cai nghiện", ["người đang cai nghiện"], ["đang cai nghiện"])
E("CT:than_thich_nguoi_pham_toi", "ông, bà, cha, mẹ, con, cháu, anh chị em ruột, vợ hoặc chồng của người phạm tội",
  ["ông, bà, cha, mẹ, con, cháu, anh chị em ruột, vợ hoặc chồng"], ["bố mẹ", "vợ", "chồng", "con", "anh ruột", "em ruột", "người nhà"])
E("CT:nguoi_bao_chua", "người bào chữa", ["người bào chữa"], ["luật sư bào chữa", "luật sư"])
E("CT:nguoi_co_cong_cach_mang_than_nhan_liet_si", "người có công với cách mạng hoặc cha, mẹ, vợ, chồng, con của liệt sĩ",
  ["người có công với cách mạng", "liệt sĩ"], ["con liệt sĩ", "thương binh", "gia đình có công"])
E("CT:nguoi_co_nhiem_vu_quan_ly_tai_san", "người có nhiệm vụ trực tiếp quản lý tài sản của Nhà nước, cơ quan, tổ chức",
  ["có nhiệm vụ trực tiếp trong công tác quản lý tài sản"], ["thủ kho", "kế toán", "người quản lý kho"])
E("CT:phap_nhan_thuong_mai", "pháp nhân thương mại", ["pháp nhân thương mại"], ["công ty", "doanh nghiệp"])
E("CT:nguoi_to_chuc", "người tổ chức (chủ mưu, cầm đầu, chỉ huy)", ["người tổ chức", "chủ mưu, cầm đầu, chỉ huy"], ["cầm đầu", "chủ mưu", "trùm"])
E("CT:nguoi_thuc_hanh", "người thực hành", ["người thực hành"], ["trực tiếp ra tay"])
E("CT:nguoi_xui_giuc", "người xúi giục", ["người xúi giục"], ["xúi", "kích động người khác", "rủ rê"])
E("CT:nguoi_giup_suc", "người giúp sức", ["người giúp sức"], ["cảnh giới", "đứng canh", "cho mượn xe để đi trộm", "giúp sức"])

# ======================================================================= SK
E("SK:da_bi_ket_an", "đã bị kết án", ["đã bị kết án", "bị kết án", "Người bị kết án", "Đã tái phạm"],
  ["tiền án", "từng đi tù", "đã có án", "từng bị tù", "ra tù", "từng bị kết án", "có án tích"], thuoc_tinh=ATTR_KET_AN)
E("SK:da_bi_xu_phat_vphc", "đã bị xử phạt vi phạm hành chính", ["đã bị xử phạt vi phạm hành chính", "xử phạt vi phạm hành chính"],
  ["bị phạt hành chính", "tiền sự", "từng bị công an phạt", "bị xử phạt hành chính"],
  thuoc_tinh={"hanh_vi": "id HV của hành vi bị xử phạt (vd HV:trom_cap)", "dieu": "id điều luật của hành vi bị xử phạt nếu là 'hành vi quy định tại Điều này' (vd BLHS.249)",
              "chua_het_thoi_han": "true nếu chưa hết thời hạn được coi là chưa bị xử phạt (theo Luật Xử lý VPHC, ngoài đồ thị)", "ngay": "YYYY-MM-DD"})
E("SK:da_bi_xu_ly_ky_luat", "đã bị xử lý kỷ luật về hành vi này", ["đã bị xử lý kỷ luật"], ["bị kỷ luật"])
E("SK:hanh_vi_trai_phap_luat_cua_nan_nhan", "hành vi trái pháp luật của nạn nhân", ["hành vi trái pháp luật"],
  ["bị nạn nhân chửi bới, đánh trước", "nạn nhân gây sự trước", "bị khiêu khích", "bị xúc phạm"],
  thuoc_tinh={"nghiem_trong": "true nếu là hành vi trái pháp luật nghiêm trọng (Điều 135)",
              "xam_pham_nguoi_pham_toi_hoac_than_thich": "true nếu xâm phạm quyền, lợi ích của người phạm tội hoặc người thân thích (NQ04 Đ2 k6)"})
E("SK:dang_bi_giu_tam_giam_chap_hanh_an", "đang bị giữ, tạm giữ, tạm giam, chấp hành án phạt tù, biện pháp giáo dục, cai nghiện bắt buộc",
  ["đang bị giữ, tạm giữ, tạm giam"], ["trong trại giam", "đang bị tạm giam", "đang ở tù", "đang cai nghiện bắt buộc"])
E("SK:hau_qua_chet_nguoi", "làm chết người", ["chết người", "Làm chết", "nạn nhân chết"], ["chết", "tử vong", "thiệt mạng"],
  dinh_nghia=SO("so_nguoi_chet", tu=1))
E("SK:lam_nan_nhan_co_thai", "làm nạn nhân có thai", ["Làm nạn nhân có thai"], ["làm có bầu", "dẫn đến mang thai"])
E("SK:nan_nhan_tu_sat", "làm nạn nhân tự sát", ["tự sát"], ["tự tử", "tự sát"])
E("SK:gay_roi_loan_tam_than", "gây rối loạn tâm thần và hành vi của nạn nhân", ["rối loạn tâm thần và hành vi"], ["trầm cảm", "sang chấn tâm lý", "rối loạn tâm thần"])
E("SK:gay_benh_nguy_hiem", "gây bệnh nguy hiểm cho người khác", ["Gây bệnh nguy hiểm"], ["lây HIV", "lây bệnh"],
  thuoc_tinh={"so_nguoi": "số người bị gây bệnh"})
E("SK:yeu_cau_khoi_to_cua_bi_hai", "có yêu cầu khởi tố của bị hại hoặc người đại diện", ["khi có yêu cầu của bị hại"], ["bị hại làm đơn yêu cầu khởi tố", "gửi đơn tố cáo đề nghị xử lý"])
E("SK:rut_yeu_cau_khoi_to", "người đã yêu cầu khởi tố rút yêu cầu", ["rút yêu cầu"], ["rút đơn", "bãi nại", "xin rút đơn"])
E("SK:dang_chap_hanh_ban_an", "đang phải chấp hành một bản án", ["đang phải chấp hành một bản án"], ["đang thi hành án", "đang ở tù"])
E("SK:dang_trong_thoi_gian_thu_thach", "đang trong thời gian thử thách án treo", ["Trong thời gian thử thách", "thời gian thử thách"], ["đang hưởng án treo", "đang thử thách án treo"])
E("SK:vi_pham_nghia_vu_thu_thach", "cố ý vi phạm nghĩa vụ trong thời gian thử thách", ["cố ý vi phạm nghĩa vụ"], ["vi phạm nghĩa vụ án treo"],
  thuoc_tinh={"so_lan": "số lần vi phạm"})
E("SK:bi_hai_xin_giam_nhe", "người bị hại hoặc người đại diện xin giảm nhẹ hình phạt", ["xin giảm nhẹ hình phạt"], ["bị hại có đơn bãi nại", "bị hại xin giảm án", "bị hại xin tha"])
E("SK:bi_toa_bac_don_xoa_an_tich", "bị Tòa án bác đơn xin xóa án tích", ["bác đơn"], ["bị bác đơn xóa án tích"], thuoc_tinh={"lan": "lần bị bác", "ngay": "YYYY-MM-DD"})

# ======================================================================= TT
E("TT:chua_xoa_an_tich", "chưa được xóa án tích", ["chưa được xóa án tích", "chưa được xóa án\xa0 tích", "xóa án tích"],
  ["còn án tích", "chưa xóa án", "còn tiền án"], nguon="derived", ham="chua_xoa_an_tich")
E("TT:bi_kich_dong_tinh_than", "bị kích động về tinh thần do hành vi trái pháp luật của nạn nhân", ["bị kích động về tinh thần"],
  ["nóng giận vì bị xúc phạm", "uất ức", "bị chọc tức"])
E("TT:bi_kich_dong_manh", "trạng thái tinh thần bị kích động mạnh", ["kích động mạnh"], ["mất bình tĩnh", "uất ức tột độ"])
E("TT:mat_kha_nang_nhan_thuc_do_ruou_bia", "mất khả năng nhận thức/điều khiển hành vi do dùng rượu, bia, chất kích thích",
  ["do dùng rượu, bia hoặc chất kích thích mạnh khác"], ["say rượu", "say xỉn", "phê ma túy", "nhậu say"])

# ======================================================================= TC
E("TC:loi_co_y", "lỗi cố ý", ["cố ý", "Cố ý"], ["cố tình", "chủ đích", "biết mà vẫn làm"])
E("TC:loi_vo_y", "lỗi vô ý", ["vô ý", "Vô ý"], ["vô tình", "sơ ý", "không cố ý", "bất cẩn"])
E("TC:co_to_chuc", "phạm tội có tổ chức", ["có tổ chức", "Có tổ chức"], ["băng nhóm", "có phân công", "đường dây", "cấu kết", "chia nhau người canh người lấy"])
E("TC:co_tinh_chat_chuyen_nghiep", "có tính chất chuyên nghiệp", ["tính chất chuyên nghiệp"], ["chuyên đi trộm", "sống bằng nghề", "nhiều lần lấy làm nguồn sống", "chuyên nghiệp"])
E("TC:pham_toi_02_lan_tro_len", "phạm tội 02 lần trở lên", ["02 lần trở lên"], ["nhiều lần", "hai lần", "ba lần", "lặp lại"])
E("TC:loi_dung_chuc_vu_quyen_han", "lợi dụng chức vụ, quyền hạn", ["Lợi dụng chức vụ, quyền hạn", "lợi dụng chức vụ, quyền hạn"], ["lợi dụng chức vụ", "lợi dụng vị trí công tác", "là cán bộ"])
E("TC:loi_dung_danh_nghia_co_quan_to_chuc", "lợi dụng danh nghĩa cơ quan, tổ chức", ["lợi dụng danh nghĩa cơ quan, tổ chức", "Lợi dụng danh nghĩa cơ quan, tổ chức"], ["mạo danh cơ quan", "nhân danh công ty"])
E("TC:co_tinh_chat_con_do", "có tính chất côn đồ", ["côn đồ"], ["côn đồ", "hung hãn vô cớ", "đánh người vô cớ"])
E("TC:dong_co_de_hen", "động cơ đê hèn", ["động cơ đê hèn"], ["trả thù", "bội bạc", "phản trắc"])
E("TC:co_tinh_thuc_hien_den_cung", "cố tình thực hiện tội phạm đến cùng", ["Cố tình thực hiện tội phạm đến cùng"], ["truy đuổi đến cùng", "quyết tâm làm bằng được"])
E("TC:loi_dung_chien_tranh_khan_cap", "lợi dụng hoàn cảnh chiến tranh, tình trạng khẩn cấp", ["hoàn cảnh chiến tranh, tình trạng khẩn cấp"], ["lợi dụng chiến tranh", "lợi dụng tình trạng khẩn cấp"])
E("TC:loi_dung_thien_tai_dich_benh", "lợi dụng thiên tai, dịch bệnh", ["thiên tai, dịch bệnh"], ["lợi dụng bão lũ", "lợi dụng dịch covid", "lúc lũ lụt", "lúc sơ tán"])
E("TC:loi_dung_kho_khan_dac_biet_khac", "lợi dụng những khó khăn đặc biệt khác của xã hội", ["khó khăn đặc biệt khác của xã hội"], ["lợi dụng hỏa hoạn", "lợi dụng động đất"])
E("TC:dung_vu_khi", "dùng vũ khí", ["vũ khí"], ["súng", "dao găm", "mã tấu", "kiếm"])
E("TC:dung_vat_lieu_no", "dùng vật liệu nổ", ["vật liệu nổ"], ["thuốc nổ", "lựu đạn", "bom"])
E("TC:dung_hung_khi_nguy_hiem", "dùng hung khí nguy hiểm", ["hung khí nguy hiểm"], ["dao", "gậy", "tuýp sắt", "gạch đá", "chai bia", "búa"])
E("TC:dung_phuong_tien_nguy_hiem", "sử dụng phương tiện nguy hiểm", ["phương tiện hoặc thủ đoạn nguy hiểm"], ["dùng xe tông", "công cụ nguy hiểm"])
E("TC:dung_thu_doan_nguy_hiem", "dùng thủ đoạn nguy hiểm", ["thủ đoạn nguy hiểm", "xảo quyệt, nguy hiểm"], ["giật làm ngã xe", "thủ đoạn nguy hiểm", "kéo lê nạn nhân"])
E("TC:thu_doan_gay_nguy_hai_cho_nhieu_nguoi", "thủ đoạn hoặc phương tiện có khả năng gây nguy hại cho nhiều người",
  ["gây nguy hại cho nhiều người"], ["đầu độc nguồn nước", "đốt nơi đông người", "lao xe vào đám đông"])
E("TC:dung_axit_hoa_chat_nguy_hiem", "dùng a-xít nguy hiểm hoặc hóa chất nguy hiểm", ["a-xít nguy hiểm"], ["tạt axit", "axit", "hóa chất"])
E("TC:dung_chat_chay_no", "dùng chất nguy hiểm về cháy, nổ", ["chất nguy hiểm về cháy, nổ"], ["xăng", "đốt", "phóng hỏa"])
E("TC:dung_thu_doan_xao_quyet", "dùng thủ đoạn xảo quyệt", ["xảo quyệt"], ["xảo quyệt", "mánh khóe tinh vi"])
E("TC:dung_thu_doan_tinh_vi", "dùng thủ đoạn tinh vi", ["tinh vi"], ["tinh vi", "công nghệ cao"])
E("TC:dung_thu_doan_tan_ac", "dùng thủ đoạn tàn ác", ["tàn ác"], ["tàn ác", "man rợ", "hành hạ dã man"])
E("TC:thue_hoac_duoc_thue", "thuê hoặc được thuê gây thương tích", ["do được thuê", "Thuê gây thương tích"], ["thuê người đánh", "được thuê đánh", "đánh thuê"])
E("TC:vi_ly_do_cong_vu_cua_nan_nhan", "vì lý do công vụ của nạn nhân/người bị hại", ["lý do công vụ"], ["trả thù vì bị lập biên bản", "trả thù cán bộ"])
E("TC:hanh_hung_de_tau_thoat", "hành hung để tẩu thoát", ["Hành hung để tẩu thoát"], ["đánh người đuổi bắt", "chống trả để chạy thoát", "đâm người truy đuổi"])
E("TC:anh_huong_xau_an_ninh_trat_tu", "gây ảnh hưởng xấu đến an ninh, trật tự, an toàn xã hội",
  ["ảnh hưởng xấu đến an ninh, trật tự, an toàn xã hội"], ["gây hoang mang dư luận", "gây bức xúc"], dinh_tinh=True)
E("TC:nhieu_nguoi_xam_hai_mot_nguoi", "nhiều người hiếp/cưỡng dâm một người", ["Nhiều người hiếp một người", "Nhiều người cưỡng dâm một người"], ["hiếp dâm tập thể"])
E("TC:co_tinh_chat_loan_luan", "có tính chất loạn luân", ["loạn luân"], ["với con đẻ", "với cháu ruột", "loạn luân"])
E("TC:biet_minh_nhiem_hiv", "biết mình bị nhiễm HIV mà vẫn phạm tội", ["nhiễm HIV"], ["có HIV"])
E("TC:biet_nan_nhan_co_thai", "biết là (nạn nhân) có thai", ["mà biết là có thai"], ["biết đang mang bầu"])
E("TC:trai_y_muon_nan_nhan", "trái với ý muốn của nạn nhân", ["trái với ý muốn"], ["không đồng ý", "cưỡng ép", "chống cự"])
E("TC:loi_dung_tinh_trang_khong_the_tu_ve", "lợi dụng tình trạng không thể tự vệ được của nạn nhân", ["lợi dụng tình trạng không thể tự vệ được"], ["lợi dụng say rượu", "lợi dụng ngủ say"])
E("TC:thu_doan_khac", "thủ đoạn khác (cưỡng ép)", ["thủ đoạn khác"], ["chuốc thuốc", "lừa vào nhà nghỉ"], dinh_tinh=True)
E("TC:tinh_trang_le_thuoc_quan_bach", "nạn nhân đang lệ thuộc người phạm tội hoặc trong tình trạng quẫn bách",
  ["tình trạng lệ thuộc mình", "tình trạng quẫn bách"], ["ép người làm thuê", "lúc túng quẫn"])
E("TC:nham_muc_dich_giao_cau", "nhằm mục đích giao cấu / quan hệ tình dục khác", ["nhằm mục đích giao cấu"], ["định quan hệ"])
E("TC:nham_ban_van_chuyen_san_xuat_ma_tuy", "nhằm mục đích mua bán, vận chuyển, sản xuất (hoặc tàng trữ) trái phép chất ma túy",
  ["không nhằm mục đích"], ["để bán", "để chở thuê"])
E("TC:qua_bien_gioi", "qua biên giới", ["Qua biên giới"], ["mang từ Lào về", "xách qua biên giới", "vận chuyển từ nước ngoài"])
E("TC:su_dung_nguoi_duoi_16_vao_pham_toi", "sử dụng người dưới 16 tuổi vào việc phạm tội", ["Sử dụng người dưới 16 tuổi vào việc phạm tội"], ["sai trẻ em đi giao ma túy"])
E("TC:ban_ma_tuy_cho_nguoi_duoi_16", "bán ma túy cho người dưới 16 tuổi", ["bán ma túy cho người dưới 16 tuổi"], ["bán ma túy cho học sinh"])
E("TC:su_dung_mang_internet_dien_tu", "sử dụng mạng internet, mạng máy tính, mạng viễn thông, phương tiện điện tử để phạm tội",
  ["mạng internet"], ["đánh bạc online", "cá độ qua mạng", "qua app", "trên mạng"])
E("TC:de_che_giau_toi_pham_khac", "để che giấu tội phạm khác", ["Để che giấu tội phạm khác"], ["đốt để phi tang", "xóa dấu vết"])
E("TC:vi_vu_loi", "vì vụ lợi", ["vì vụ lợi"], ["để kiếm lời", "để chở khách kiếm tiền"])
E("TC:su_dung_dia_diem_cua_minh", "sử dụng địa điểm thuộc quyền sở hữu hoặc quản lý của mình", ["Sử dụng địa điểm thuộc quyền sở hữu hoặc quản lý của mình"], ["cho đánh bạc tại nhà mình", "chứa bạc tại quán"])
E("TC:co_phuong_tien_phuc_vu_danh_bac", "tổ chức nơi cầm cố, lắp đặt thiết bị, phân công canh gác, sắp đặt lối thoát, dùng phương tiện trợ giúp đánh bạc",
  ["nơi cầm cố tài sản cho người tham gia đánh bạc"], ["có người canh gác sòng bạc", "cho vay tại sòng", "lắp camera canh"])
# Tình tiết giảm nhẹ Điều 51 k1
E("TC:ngan_chan_giam_tac_hai", "đã ngăn chặn hoặc làm giảm bớt tác hại của tội phạm", ["ngăn chặn hoặc làm giảm bớt tác hại"], ["đưa nạn nhân đi cấp cứu", "kịp thời ngăn hậu quả"])
E("TC:tu_nguyen_boi_thuong_khac_phuc", "tự nguyện sửa chữa, bồi thường thiệt hại hoặc khắc phục hậu quả", ["tự nguyện sửa chữa, bồi thường thiệt hại"],
  ["đã bồi thường", "trả lại tài sản", "gia đình đã bồi thường", "khắc phục hậu quả", "đền tiền"])
E("TC:vuot_qua_gioi_han_phong_ve_chinh_dang", "vượt quá giới hạn phòng vệ chính đáng", ["vượt quá giới hạn phòng vệ chính đáng"], ["tự vệ quá mức", "chống trả quá tay"])
E("TC:vuot_qua_yeu_cau_tinh_the_cap_thiet", "vượt quá yêu cầu của tình thế cấp thiết", ["vượt quá yêu cầu của tình thế cấp thiết"], ["tình thế cấp thiết"])
E("TC:vuot_qua_muc_can_thiet_khi_bat_giu", "vượt quá mức cần thiết khi bắt giữ người phạm tội", ["vượt quá mức cần thiết khi bắt giữ người phạm tội"], ["đánh kẻ trộm bị bắt", "bắt trộm rồi đánh"])
E("TC:hoan_canh_dac_biet_kho_khan", "phạm tội vì hoàn cảnh đặc biệt khó khăn không do mình gây ra", ["hoàn cảnh đặc biệt khó khăn"], ["nhà nghèo", "con ốm không có tiền", "túng quẫn"])
E("TC:chua_gay_thiet_hai_hoac_khong_lon", "phạm tội nhưng chưa gây thiệt hại hoặc gây thiệt hại không lớn", ["chưa gây thiệt hại hoặc gây thiệt hại không lớn"], ["bị bắt ngay, tài sản được thu hồi", "chưa gây thiệt hại"])
E("TC:pham_toi_lan_dau", "phạm tội lần đầu", ["lần đầu"], ["chưa có tiền án", "lần đầu phạm tội", "chưa từng vi phạm", "nhân thân tốt"])
E("TC:bi_de_doa_cuong_buc", "phạm tội vì bị người khác đe dọa hoặc cưỡng bức", ["bị người khác đe dọa hoặc cưỡng bức"], ["bị ép làm", "bị dọa giết nếu không làm"])
E("TC:han_che_nhan_thuc_khong_do_loi_minh", "bị hạn chế khả năng nhận thức mà không phải do lỗi của mình", ["bị hạn chế khả năng nhận thức mà không phải do lỗi"], ["bị chuốc rượu", "bị ép dùng chất kích thích"])
E("TC:lac_hau", "phạm tội do lạc hậu", ["do lạc hậu"], ["hủ tục", "bắt vợ", "không hiểu biết pháp luật"])
E("TC:co_benh_han_che_nhan_thuc_dieu_khien", "người phạm tội có bệnh bị hạn chế khả năng nhận thức hoặc điều khiển hành vi",
  ["người có bệnh bị hạn chế khả năng nhận thức"], ["bị bệnh tâm thần", "rối loạn tâm thần", "chậm phát triển"])
E("TC:tu_thu", "người phạm tội tự thú", ["tự thú"], ["tự đến công an khai báo", "ra trình diện trước khi bị phát hiện"])
E("TC:thanh_khan_khai_bao_an_nan", "thành khẩn khai báo, ăn năn hối cải", ["thành khẩn khai báo"], ["thành khẩn", "nhận tội", "ăn năn", "hối hận", "khai nhận"])
E("TC:tich_cuc_hop_tac", "tích cực hợp tác với cơ quan có trách nhiệm", ["tích cực hợp tác"], ["khai ra đồng bọn", "giúp công an bắt đồng phạm", "chỉ nơi cất giấu tang vật"])
E("TC:lap_cong_chuoc_toi", "lập công chuộc tội", ["lập công chuộc tội"], ["cứu người", "giúp bắt tội phạm khác"])
E("TC:thanh_tich_xuat_sac", "có thành tích xuất sắc trong sản xuất, chiến đấu, học tập hoặc công tác", ["thành tích xuất sắc"], ["bằng khen", "huân chương", "chiến sĩ thi đua"])
E("TC:dau_thu", "đầu thú", ["đầu thú"], ["ra đầu thú", "tự đến công an sau khi bị truy nã", "đến trình diện"])
E("TC:tu_nguyen_nop_lai_thu_loi", "tự nguyện nộp lại ít nhất một phần hai tiền thu lợi bất chính hoặc tiền phạt bổ sung",
  ["nộp lại ít nhất một phần hai"], ["nộp lại tiền thu lợi"], thuoc_tinh={"ty_le": "tỷ lệ đã nộp (0–1)"})
E("TC:phuc_vu_cong_tac_dot_xuat", "phạm tội vì phục vụ yêu cầu công tác đột xuất", ["công tác đột xuất"], ["đi chống bão", "chống dịch"])
E("TC:hoat_dong_khang_chien_chua_co_huan_chuong", "người hoạt động kháng chiến… chưa có Huân chương, Huy chương", ["Người hoạt động kháng chiến"], ["cựu chiến binh"])
E("TC:co_than_nhan_anh_hung", "có mẹ/bà là Bà mẹ Việt Nam anh hùng; cha, mẹ, ông, bà là Anh hùng", ["Bà mẹ Việt Nam anh hùng"], ["mẹ Việt Nam anh hùng", "bố là anh hùng"])
E("TC:cha_me_co_thanh_tich", "có cha, mẹ được tặng nhiều giấy khen, bằng khen", ["có cha, mẹ được tặng thưởng nhiều giấy khen"], ["bố mẹ có bằng khen"])
E("TC:bi_hai_cung_co_loi", "người bị hại cũng có lỗi hoặc thiệt hại do lỗi của người thứ ba", ["Người bị hại cũng có lỗi"], ["nạn nhân cũng có lỗi"])
E("TC:hoan_canh_gia_dinh_kho_khan_con_nho", "có từ 03 con nhỏ dưới 15 tuổi hoặc con khuyết tật nặng, bệnh hiểm nghèo… gia đình khó khăn",
  ["03 con nhỏ trở lên"], ["nuôi 3 con nhỏ", "con bị bệnh hiểm nghèo"], thuoc_tinh={"so_con_duoi_15": "số con dưới 15 tuổi"})
E("TC:xui_giuc_nguoi_duoi_18", "xúi giục người dưới 18 tuổi phạm tội", ["Xúi giục người dưới 18 tuổi phạm tội"], ["rủ trẻ em đi trộm", "xúi học sinh"])
E("TC:hanh_dong_xao_quyet_hung_han_tron_tranh", "có hành động xảo quyệt hoặc hung hãn nhằm trốn tránh hoặc che giấu tội phạm",
  ["nhằm trốn tránh hoặc che giấu tội phạm"], ["phi tang", "tạo hiện trường giả", "bỏ trốn khỏi hiện trường"])
E("TC:nhan_than_tot", "nhân thân tốt, không cần bắt chấp hành hình phạt tù (Điều 65)", ["nhân thân"], ["nhân thân tốt", "có nơi cư trú rõ ràng"], dinh_tinh=True)
E("TC:vai_tro_khong_dang_ke", "người giúp sức có vai trò không đáng kể", ["vai trò không đáng kể", "không đáng kể"], ["chỉ đứng ngoài", "vai trò thứ yếu"])
E("TC:hua_hen_truoc", "có hứa hẹn trước (với người phạm tội)", ["không hứa hẹn trước"], ["hẹn trước sẽ giúp tiêu thụ"])
E("TC:biet_ro_toi_pham", "biết rõ tội phạm đang được chuẩn bị, đang/đã được thực hiện", ["biết rõ tội phạm"], ["biết bạn đi trộm", "biết rõ"])
E("TC:chuan_bi_cong_cu_phuong_tien", "tìm kiếm, sửa soạn công cụ, phương tiện hoặc tạo điều kiện để thực hiện tội phạm",
  ["sửa soạn công cụ, phương tiện", "chuẩn bị vũ khí"], ["chuẩn bị dao", "mua sẵn hung khí", "lên kế hoạch"])
E("TC:khong_thuc_hien_duoc_den_cung_ngoai_y_muon", "không thực hiện được đến cùng vì nguyên nhân ngoài ý muốn", ["ngoài ý muốn"], ["bị bắt quả tang khi đang lấy", "bị phát hiện giữa chừng"])
E("TC:tu_y_cham_dut", "tự mình không thực hiện tội phạm đến cùng, tuy không có gì ngăn cản", ["tự mình không thực hiện tội phạm đến cùng"], ["tự dừng lại", "bỏ dở giữa chừng không ai ngăn"])
E("TC:cau_ket_chat_che", "câu kết chặt chẽ giữa những người cùng thực hiện tội phạm", ["câu kết chặt chẽ"], ["bàn bạc kỹ", "phân công vai trò"])

E("TC:khong_co_kha_nang_tra_lai", "dẫn đến không có khả năng trả lại tài sản", ["không có khả năng trả lại tài sản"], ["mất khả năng trả nợ", "không còn tiền trả"])
E("SK:chu_so_huu_yeu_cau_nhan_lai", "chủ sở hữu, người quản lý hợp pháp hoặc cơ quan có trách nhiệm đã yêu cầu nhận lại tài sản",
  ["yêu cầu được nhận lại tài sản"], ["chủ đã đòi lại", "ngân hàng yêu cầu trả lại", "đã được yêu cầu hoàn trả"])
E("SK:bien_dang_vung_mat", "gây thương tích làm biến dạng vùng mặt", ["biến dạng vùng mặt"], ["hủy hoại khuôn mặt", "tạt axit vào mặt"])
E("TC:bi_ep_buoc_rut_yeu_cau", "rút yêu cầu khởi tố do bị ép buộc, cưỡng bức", ["bị ép buộc, cưỡng bức"], ["bị ép rút đơn", "bị dọa phải rút đơn"])
E("TC:lay_loi_bat_chinh_lam_nguon_thu_nhap", "lấy khoản lợi bất chính thu được từ việc phạm tội làm nguồn thu nhập",
  ["làm nguồn thu nhập"], ["sống bằng tiền trộm", "lấy tiền phạm tội để tiêu xài"])
E("TC:chua_lan_nao_bi_truy_cuu", "mỗi lần đều đủ yếu tố cấu thành nhưng chưa lần nào bị truy cứu TNHS, chưa hết thời hiệu",
  ["chưa có lần nào bị truy cứu trách nhiệm hình sự"], ["chưa bị xử lần nào"])
E("TC:biet_ro_nguoi_bi_xui_giuc_duoi_18", "biết rõ người bị xúi giục là người dưới 18 tuổi", ["biết rõ người bị xúi giục là người dưới 18 tuổi"], ["biết nó còn nhỏ"])
E("TC:khong_can_bat_chap_hanh_tu", "xét thấy không cần phải bắt chấp hành hình phạt tù (Điều 65)", ["không cần phải bắt chấp hành hình phạt tù"], ["không cần cách ly khỏi xã hội"], dinh_tinh=True)
E("TC:nhieu_tien_bo_thu_thach", "có nhiều tiến bộ trong thời gian thử thách", ["có nhiều tiến bộ"], ["cải tạo tốt"], dinh_tinh=True)
E("TC:tien_bo_ro_ret_lap_cong", "có biểu hiện tiến bộ rõ rệt và đã lập công, được đề nghị (Điều 72)", ["biểu hiện tiến bộ rõ rệt và đã lập công"], ["tiến bộ rõ rệt"], dinh_tinh=True)

# ======================================================================= KN (đa số do code tính)
E("KN:toi_pham", "tội phạm", ["Tội phạm là"], ["tội", "phạm tội"])
E("KN:toi_it_nghiem_trong", "tội phạm ít nghiêm trọng", ["ít nghiêm trọng"], ["tội nhẹ"], nguon="derived", hang=1)
E("KN:toi_nghiem_trong", "tội phạm nghiêm trọng", ["Tội phạm nghiêm trọng", "tội phạm nghiêm trọng"], [], nguon="derived", hang=2)
E("KN:toi_rat_nghiem_trong", "tội phạm rất nghiêm trọng", ["rất nghiêm trọng"], [], nguon="derived", hang=3)
E("KN:toi_dac_biet_nghiem_trong", "tội phạm đặc biệt nghiêm trọng", ["đặc biệt nghiêm trọng"], [], nguon="derived", hang=4)
E("KN:tuoi_chiu_tnhs", "tuổi chịu trách nhiệm hình sự", ["tuổi trở lên phải chịu trách nhiệm hình sự", "đến dưới 16 tuổi phải chịu trách nhiệm hình sự"],
  ["bao nhiêu tuổi thì bị đi tù", "chưa đủ tuổi", "trẻ con phạm tội"], nguon="derived")
E("KN:chuan_bi_pham_toi", "chuẩn bị phạm tội", ["chuẩn bị phạm tội", "Chuẩn bị phạm tội", "Người nào chuẩn bị"], ["chuẩn bị đi cướp", "định đi cướp thì bị bắt"])
E("KN:pham_toi_chua_dat", "phạm tội chưa đạt", ["phạm tội chưa đạt", "Phạm tội chưa đạt"], ["chưa lấy được", "bị bắt khi đang lấy", "chưa đạt"])
E("KN:tu_y_nua_chung_cham_dut", "tự ý nửa chừng chấm dứt việc phạm tội", ["Tự ý nửa chừng chấm dứt việc phạm tội"], ["tự bỏ dở"])
E("KN:dong_pham", "đồng phạm", ["Đồng phạm", "đồng phạm"], ["cùng làm", "đi cùng", "rủ nhau", "đồng bọn"])
E("KN:che_giau_toi_pham", "che giấu tội phạm", ["che giấu tội phạm"], ["giấu đồ ăn trộm", "che giấu"])
E("KN:khong_to_giac_toi_pham", "không tố giác tội phạm", ["không tố giác tội phạm"], ["biết mà không báo"])
E("KN:tinh_tiet_giam_nhe", "tình tiết giảm nhẹ trách nhiệm hình sự", ["tình tiết giảm nhẹ"], ["được giảm nhẹ", "giảm án", "tình tiết giảm nhẹ"])
E("KN:tinh_tiet_tang_nang", "tình tiết tăng nặng trách nhiệm hình sự", ["tình tiết tăng nặng"], ["bị tăng nặng", "tình tiết tăng nặng"])
E("KN:dau_hieu_dinh_toi_dinh_khung", "dấu hiệu định tội hoặc định khung", ["dấu hiệu định tội hoặc định khung"], ["tình tiết định khung"])
E("KN:tai_pham", "tái phạm", ["Tái phạm", "tái phạm"], ["tái phạm", "phạm tội lại", "lại phạm tội"], nguon="derived")
E("KN:tai_pham_nguy_hiem", "tái phạm nguy hiểm", ["Tái phạm nguy hiểm", "tái phạm nguy hiểm"], ["tái phạm nguy hiểm"], nguon="derived")
E("KN:khung_hinh_phat", "khung hình phạt", ["khung hình phạt"], ["khung", "mức án", "bị phạt bao nhiêu năm", "đi tù bao lâu"])
E("KN:hinh_phat_duoi_muc_thap_nhat", "quyết định hình phạt dưới mức thấp nhất của khung", ["dưới mức thấp nhất của khung hình phạt"], ["xử dưới khung", "giảm xuống khung dưới"])
E("KN:tong_hop_hinh_phat", "tổng hợp hình phạt", ["hình phạt chung", "tổng hợp hình phạt"], ["cộng án", "tổng hợp án", "phạm nhiều tội"])
E("KN:an_treo", "án treo", ["án treo"], ["án treo", "tù treo", "được hưởng án treo", "không phải đi tù"])
E("KN:an_tich", "án tích", ["án tích"], ["tiền án", "án tích", "lý lịch tư pháp"])
E("KN:xoa_an_tich", "xóa án tích", ["xóa án tích"], ["xóa án", "xóa tiền án", "xóa án tích"])
E("KN:hinh_phat_chinh_da_tuyen", "hình phạt chính đã tuyên", ["hình phạt chính đã tuyên"], ["mức án đã tuyên"])
E("KN:khoi_to_theo_yeu_cau_bi_hai", "khởi tố vụ án hình sự theo yêu cầu của bị hại", ["Chỉ được khởi tố vụ án hình sự"], ["bãi nại", "rút đơn", "khởi tố theo yêu cầu"])
E("KN:nhom_toi_pham", "nhóm tội phạm", ["nhóm tội phạm"], ["băng nhóm", "lập nhóm"])

ENT = {e["id"]: e for e in THUC_THE}

# ---------------------------------------------------------- quan hệ thực thể → thực thể / node
# (nguồn, quan hệ, đích, căn cứ = node có nguyên văn ủng hộ)
QUAN_HE = [
    ("HV:trom_cap", "la_dang_cua", "HV:chiem_doat_tai_san", "BLHS.173.k2.c"),
    ("HV:cuop_giat", "la_dang_cua", "HV:chiem_doat_tai_san", "BLHS.171.k2.c"),
    ("HV:cong_nhien_chiem_doat", "la_dang_cua", "HV:chiem_doat_tai_san", "BLHS.172.k1"),
    ("HV:dung_thu_doan_gian_doi", "la_dang_cua", "HV:chiem_doat_tai_san", "BLHS.174.k1"),
    ("HV:bo_tron", "la_dang_cua", "HV:chiem_doat_tai_san", "BLHS.175.k1.a"),
    ("HV:co_tinh_khong_tra", "la_dang_cua", "HV:chiem_doat_tai_san", "BLHS.175.k1"),
    ("HV:su_dung_tai_san_vao_muc_dich_bat_hop_phap", "la_dang_cua", "HV:chiem_doat_tai_san", "BLHS.175.k1"),
    ("HV:de_doa_se_dung_vu_luc_uy_hiep_tinh_than", "la_dang_cua", "HV:chiem_doat_tai_san", "BLHS.170.k1"),
    ("HV:bat_coc_lam_con_tin", "la_dang_cua", "HV:chiem_doat_tai_san", "BLHS.169.k1"),
    ("HV:de_doa_dung_vu_luc", "la_dang_cua", "HV:dung_vu_luc", "BLHS.168.k1"),
    ("HV:cuong_ep_mien_cuong_giao_cau", "la_dang_cua", "HV:giao_cau", "BLHS.144.k1"),
    ("SK:da_bi_xu_phat_vphc", "ve_hanh_vi", "HV:chiem_doat_tai_san", "BLHS.173.k1.a"),
    ("SK:da_bi_xu_ly_ky_luat", "ve_hanh_vi", "HV:su_dung_trai_phep_tai_san", "BLHS.177.k1"),
    ("TT:chua_xoa_an_tich", "la_trang_thai_cua", "SK:da_bi_ket_an", "BLHS.53.k1"),
    ("TT:bi_kich_dong_tinh_than", "la_trang_thai_cua", "SK:hanh_vi_trai_phap_luat_cua_nan_nhan", "BLHS.51.k1.e"),
    ("TT:bi_kich_dong_manh", "la_trang_thai_cua", "SK:hanh_vi_trai_phap_luat_cua_nan_nhan", "BLHS.135.k1"),
    ("DT:phuong_tien_kiem_song_chinh", "thuoc_ve", "CT:nguoi_bi_hai", "BLHS.173.k1.d"),
    ("DT:tai_san_cua_nguoi_khac", "thuoc_ve", "CT:nguoi_bi_hai", "BLHS.173.k1"),
    ("DT:mt_nhua_thuoc_phien_can_sa_coca", "la_loai_cua", "DT:chat_ma_tuy", "BLHS.249.k1.b"),
    ("DT:mt_heroine_cocaine_nhom", "la_loai_cua", "DT:chat_ma_tuy", "BLHS.249.k1.c"),
    ("DT:mt_la_coca_can_sa", "la_loai_cua", "DT:chat_ma_tuy", "BLHS.249.k1.d"),
    ("DT:mt_qua_thuoc_phien_kho", "la_loai_cua", "DT:chat_ma_tuy", "BLHS.249.k1.đ"),
    ("DT:mt_qua_thuoc_phien_tuoi", "la_loai_cua", "DT:chat_ma_tuy", "BLHS.249.k1.e"),
    ("DT:mt_khac_the_ran", "la_loai_cua", "DT:chat_ma_tuy", "BLHS.249.k1.g"),
    ("DT:mt_khac_the_long", "la_loai_cua", "DT:chat_ma_tuy", "BLHS.249.k1.h"),
    ("DT:mt_nhieu_chat", "la_loai_cua", "DT:chat_ma_tuy", "BLHS.249.k1.i"),
    ("CT:nguoi_duoi_13_tuoi", "la_loai_cua", "CT:nguoi_duoi_16_tuoi", "BLHS.142.k1.b"),
    ("CT:nguoi_duoi_10_tuoi", "la_loai_cua", "CT:nguoi_duoi_16_tuoi", "BLHS.142.k3.c"),
    ("CT:nguoi_tu_du_13_den_duoi_16_tuoi", "la_loai_cua", "CT:nguoi_duoi_16_tuoi", "BLHS.142.k1.a"),
    ("KN:tai_pham_nguy_hiem", "la_loai_cua", "KN:tai_pham", "BLHS.53.k2"),
    ("TC:loi_co_y", "dinh_nghia_tai", "BLHS.10", None),
    ("TC:loi_vo_y", "dinh_nghia_tai", "BLHS.11", None),
    ("KN:toi_pham", "dinh_nghia_tai", "BLHS.8.k1", None),
    ("KN:toi_it_nghiem_trong", "dinh_nghia_tai", "BLHS.9.k1.a", None),
    ("KN:toi_nghiem_trong", "dinh_nghia_tai", "BLHS.9.k1.b", None),
    ("KN:toi_rat_nghiem_trong", "dinh_nghia_tai", "BLHS.9.k1.c", None),
    ("KN:toi_dac_biet_nghiem_trong", "dinh_nghia_tai", "BLHS.9.k1.d", None),
    ("KN:tuoi_chiu_tnhs", "dinh_nghia_tai", "BLHS.12", None),
    ("KN:chuan_bi_pham_toi", "dinh_nghia_tai", "BLHS.14.k1", None),
    ("KN:pham_toi_chua_dat", "dinh_nghia_tai", "BLHS.15.p1", None),
    ("KN:tu_y_nua_chung_cham_dut", "dinh_nghia_tai", "BLHS.16.p1", None),
    ("KN:dong_pham", "dinh_nghia_tai", "BLHS.17.k1", None),
    ("TC:co_to_chuc", "dinh_nghia_tai", "BLHS.17.k2", None),
    ("TC:co_to_chuc", "dinh_nghia_tai", "NQ04.4.k1", None),
    ("CT:nguoi_to_chuc", "dinh_nghia_tai", "BLHS.17.k3", None),
    ("CT:nguoi_thuc_hanh", "dinh_nghia_tai", "BLHS.17.k3", None),
    ("CT:nguoi_xui_giuc", "dinh_nghia_tai", "BLHS.17.k3", None),
    ("CT:nguoi_giup_suc", "dinh_nghia_tai", "BLHS.17.k3", None),
    ("KN:che_giau_toi_pham", "dinh_nghia_tai", "BLHS.18.k1", None),
    ("KN:khong_to_giac_toi_pham", "dinh_nghia_tai", "BLHS.19.k1", None),
    ("KN:tai_pham", "dinh_nghia_tai", "BLHS.53.k1", None),
    ("KN:tai_pham_nguy_hiem", "dinh_nghia_tai", "BLHS.53.k2", None),
    ("KN:an_treo", "dinh_nghia_tai", "BLHS.65.k1", None),
    ("KN:xoa_an_tich", "dinh_nghia_tai", "BLHS.69.k1", None),
    ("TT:chua_xoa_an_tich", "dinh_nghia_tai", "BLHS.70.k2", None),
    ("TT:chua_xoa_an_tich", "dinh_nghia_tai", "BLHS.71.k2", None),
    ("TT:chua_xoa_an_tich", "dinh_nghia_tai", "BLHS.73", None),
    ("KN:an_tich", "dinh_nghia_tai", "BLHS.69.k2", None),
    ("KN:tong_hop_hinh_phat", "dinh_nghia_tai", "BLHS.55", None),
    ("KN:hinh_phat_duoi_muc_thap_nhat", "dinh_nghia_tai", "BLHS.54", None),
    ("KN:khoi_to_theo_yeu_cau_bi_hai", "dinh_nghia_tai", "BLTTHS.155", None),
    ("KN:hinh_phat_chinh_da_tuyen", "dinh_nghia_tai", "BLHS.73.k1", None),
    # NQ04 định nghĩa tình tiết
    ("TC:ngan_chan_giam_tac_hai", "dinh_nghia_tai", "NQ04.2.k1", None),
    ("TC:tu_nguyen_boi_thuong_khac_phuc", "dinh_nghia_tai", "NQ04.2.k2", None),
    ("TC:vuot_qua_gioi_han_phong_ve_chinh_dang", "dinh_nghia_tai", "NQ04.2.k3", None),
    ("TC:vuot_qua_yeu_cau_tinh_the_cap_thiet", "dinh_nghia_tai", "NQ04.2.k4", None),
    ("TC:vuot_qua_muc_can_thiet_khi_bat_giu", "dinh_nghia_tai", "NQ04.2.k5", None),
    ("TT:bi_kich_dong_tinh_than", "dinh_nghia_tai", "NQ04.2.k6", None),
    ("TC:hoan_canh_dac_biet_kho_khan", "dinh_nghia_tai", "NQ04.2.k7", None),
    ("TC:chua_gay_thiet_hai_hoac_khong_lon", "dinh_nghia_tai", "NQ04.2.k8", None),
    ("TC:pham_toi_lan_dau", "dinh_nghia_tai", "NQ04.2.k9", None),
    ("TC:bi_de_doa_cuong_buc", "dinh_nghia_tai", "NQ04.2.k10", None),
    ("TC:han_che_nhan_thuc_khong_do_loi_minh", "dinh_nghia_tai", "NQ04.2.k11", None),
    ("TC:lac_hau", "dinh_nghia_tai", "NQ04.2.k12", None),
    ("CT:phu_nu_co_thai", "dinh_nghia_tai", "NQ04.2.k13", None),
    ("CT:nguoi_du_70_tuoi", "dinh_nghia_tai", "NQ04.2.k13", None),
    ("CT:nguoi_khuyet_tat_nang", "dinh_nghia_tai", "NQ04.2.k14", None),
    ("TC:co_benh_han_che_nhan_thuc_dieu_khien", "dinh_nghia_tai", "NQ04.2.k15", None),
    ("TC:tu_thu", "dinh_nghia_tai", "NQ04.2.k16", None),
    ("TC:thanh_khan_khai_bao_an_nan", "dinh_nghia_tai", "NQ04.2.k17", None),
    ("TC:tich_cuc_hop_tac", "dinh_nghia_tai", "NQ04.2.k18", None),
    ("TC:lap_cong_chuoc_toi", "dinh_nghia_tai", "NQ04.2.k19", None),
    ("TC:thanh_tich_xuat_sac", "dinh_nghia_tai", "NQ04.2.k20", None),
    ("CT:nguoi_co_cong_cach_mang_than_nhan_liet_si", "dinh_nghia_tai", "NQ04.2.k21", None),
    ("TC:dau_thu", "dinh_nghia_tai", "NQ04.3.k1", None),
    ("TC:tu_nguyen_nop_lai_thu_loi", "dinh_nghia_tai", "NQ04.3.k2", None),
    ("TC:co_tinh_chat_chuyen_nghiep", "dinh_nghia_tai", "NQ04.4.k2", None),
    ("TC:loi_dung_chuc_vu_quyen_han", "dinh_nghia_tai", "NQ04.4.k3", None),
    ("TC:co_tinh_chat_con_do", "dinh_nghia_tai", "NQ04.4.k4", None),
    ("TC:dong_co_de_hen", "dinh_nghia_tai", "NQ04.4.k5", None),
    ("TC:co_tinh_thuc_hien_den_cung", "dinh_nghia_tai", "NQ04.4.k6", None),
    ("TC:pham_toi_02_lan_tro_len", "dinh_nghia_tai", "NQ04.4.k7", None),
    ("CT:nguoi_khong_the_tu_ve", "dinh_nghia_tai", "NQ04.4.k10.a", None),
    ("CT:nguoi_le_thuoc", "dinh_nghia_tai", "NQ04.4.k10.c", None),
    ("TC:loi_dung_thien_tai_dich_benh", "dinh_nghia_tai", "NQ04.4.k11", None),
    ("TC:loi_dung_chien_tranh_khan_cap", "dinh_nghia_tai", "NQ04.4.k11", None),
    ("TC:dung_thu_doan_tinh_vi", "dinh_nghia_tai", "NQ04.4.k12.a", None),
    ("TC:dung_thu_doan_xao_quyet", "dinh_nghia_tai", "NQ04.4.k12.b", None),
    ("TC:dung_thu_doan_tan_ac", "dinh_nghia_tai", "NQ04.4.k12.c", None),
    ("TC:thu_doan_gay_nguy_hai_cho_nhieu_nguoi", "dinh_nghia_tai", "NQ04.4.k13", None),
    ("TC:xui_giuc_nguoi_duoi_18", "dinh_nghia_tai", "NQ04.4.k14", None),
    ("TC:hanh_dong_xao_quyet_hung_han_tron_tranh", "dinh_nghia_tai", "NQ04.4.k15", None),
]

# Thực thể có thể suy ra bằng định nghĩa ở một node (khi phiếu sự kiện không ghi):
# code chạy biểu thức của node đó (H4: vẫn là input, nhưng có dự phòng suy ra).
SUY_RA_THEO_NODE = {
    "KN:tai_pham": "BLHS.53.k1",
    "KN:tai_pham_nguy_hiem": "BLHS.53.k2",
    "TC:co_tinh_chat_chuyen_nghiep": "NQ04.4.k2",
    "TC:pham_toi_02_lan_tro_len": "NQ04.4.k7",
    "TC:pham_toi_lan_dau": "NQ04.2.k9.a",
    "CT:nguoi_khuyet_tat_nang": "NQ04.2.k14",
}
