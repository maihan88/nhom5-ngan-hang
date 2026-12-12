"""Nhóm A – Kiểm thử xử lý dữ liệu (thu thập, làm sạch, tích hợp)."""
import numpy as np
import pandas as pd

from conftest import KEY, THU_MUC_DU_LIEU

NHOM = "A. Xử lý dữ liệu"
FIN = ["roa", "roe", "nim", "npl", "car", "ldr"]
SU_KIEN = ["co_su_kien", "so_luong_su_kien", "sk_tang_von", "sk_chuyen_doi_so", "sk_hop_tac_trung_thau",
           "sk_doi_lanh_dao", "sk_chinh_sach_nhnn", "sk_khac"]


def test_tc01_luoi_du_lieu(bang, ghi):
    kq = {}
    for ten in ["bang1_tai_chinh_quy", "bang2b_gia_quy", "bang3b_su_kien_quy", "bang4_tong_hop"]:
        d = bang[ten]
        kq[ten.split("_")[0]] = (len(d), int(d.duplicated(KEY).sum()), d.ma_nh.nunique(),
                                 sorted(d.groupby("ma_nh").size().unique().tolist()))
    dat = all(v == (184, 0, 8, [23]) for v in kq.values())
    ghi("TC01", NHOM, "Bảng theo quý đủ lưới 8 ngân hàng × 23 quý, không trùng khóa ma_nh+quy+nam",
        "4 bảng CSV đầu ra: Bảng 1, 2b, 3b, 4 (Q1/2021–Q3/2026)",
        "Mỗi bảng 184 dòng; 0 dòng trùng khóa; 8 ngân hàng, mỗi ngân hàng 23 quý",
        "; ".join(f"{k}: {v[0]} dòng, {v[1]} trùng, {v[2]} NH × {v[3]} quý" for k, v in kq.items()), dat)
    assert dat


def test_tc02_gia_tri_thieu(bang, ghi):
    b4 = bang["bang4_tong_hop"]
    thieu_bien = int(b4[FIN + SU_KIEN].isna().sum().sum())
    thieu_nhan = b4[b4.xu_huong_quy_sau.isna()]
    ky = sorted(set(thieu_nhan.quy + "/" + thieu_nhan.nam.astype(str)))
    dat = thieu_bien == 0 and len(thieu_nhan) == 16 and ky == ["Q2/2026", "Q3/2026"]
    ghi("TC02", NHOM, "Không thiếu dữ liệu ở biến phân tích; nhãn chỉ trống ở các quý chưa tới mốc giá",
        "Bảng 4: 6 biến tài chính, 8 biến sự kiện, cột xu_huong_quy_sau",
        "0 ô trống ở 14 biến; đúng 16 nhãn trống, chỉ thuộc Q2/2026 và Q3/2026",
        f"{thieu_bien} ô trống ở 14 biến; {len(thieu_nhan)} nhãn trống thuộc {', '.join(ky)}", dat)
    assert dat


def test_tc03_nhat_quan_giua_cac_bang(bang, ghi):
    b4 = bang["bang4_tong_hop"].set_index(KEY)
    lech = {}
    for ten in ["bang1_tai_chinh_quy", "bang2b_gia_quy", "bang3b_su_kien_quy"]:
        nguon = bang[ten].set_index(KEY)
        for c in nguon.columns.intersection(b4.columns):
            a, b = nguon[c].reindex(b4.index), b4[c]
            if pd.api.types.is_numeric_dtype(a):
                bang_nhau = np.isclose(a, b, rtol=1e-9, atol=1e-8, equal_nan=True)
            else:
                bang_nhau = a.fillna("").astype(str).eq(b.fillna("").astype(str)).to_numpy()
            if (~bang_nhau).sum():
                lech[f"{ten.split('_')[0]}.{c}"] = int((~bang_nhau).sum())
    dem_3a = bang["bang3a_su_kien_chi_tiet"].groupby(KEY).size()
    dem = bang["bang3b_su_kien_quy"].set_index(KEY).so_luong_su_kien
    lech_su_kien = int((dem_3a.reindex(dem.index, fill_value=0) != dem).sum())
    dat = not lech and lech_su_kien == 0
    ghi("TC03", NHOM, "Bảng tổng hợp khớp các bảng nguồn; số sự kiện theo quý khớp bảng chi tiết",
        "Mọi cột chung giữa Bảng 4 và Bảng 1, 2b, 3b; đếm sự kiện từ Bảng 3a",
        "0 ô lệch ở mọi cột chung; 0 quý lệch số sự kiện",
        f"{sum(lech.values())} ô lệch {lech if lech else ''}; {lech_su_kien} quý lệch số sự kiện "
        f"(tổng {int(dem.sum())} sự kiện)", dat)
    assert dat


def test_tc04_phan_loai_tin(ghi):
    from crawler import events
    mau = {
        "ACB được chấp thuận tăng vốn điều lệ lên hơn 27.000 tỷ đồng": "tang_von",
        "BID: Bổ nhiệm ông Lê Ngọc Lâm giữ chức Tổng Giám đốc từ 12.3.2021": "doi_lanh_dao",
        "BIDV và Edmond de Rothschild hợp tác chiến lược cung cấp dịch vụ Private Banking": "hop_tac_trung_thau",
        "Vietcombank sẽ nhận chuyển giao bắt buộc 1 ngân hàng yếu kém": "khac",
        "VCB: Báo cáo tài chính hợp nhất quý 3/2024": None,                    # tin thường quy
        "Chứng khoán ACB tăng vốn điều lệ lên 10.000 tỷ đồng": None,          # công ty con, không phải ngân hàng
        "CTG: Bổ nhiệm Phó Tổng giám đốc": None,                               # không phải lãnh đạo cấp cao nhất
        "Techcombank phát hành cổ phiếu ESOP cho cán bộ nhân viên": "tang_von",
    }
    # Tiêu đề lưu kiểu NFD (chữ + dấu rời) phải được hiểu như NFC
    import unicodedata
    nfd = unicodedata.normalize("NFD", "MBB: Nghị quyết HĐQT về việc tăng vốn điều lệ năm 2024")
    mau[nfd] = "tang_von"
    thuc_te = {t: events.classify(t) for t in mau}
    sai = {t[:45]: (mau[t], thuc_te[t]) for t in mau if thuc_te[t] != mau[t]}

    # Hồi quy: phân loại lại toàn bộ tin thô CafeF chưa qua rà soát tay phải ra đúng như dữ liệu đã lưu
    tho = pd.read_csv(THU_MUC_DU_LIEU.parent / "interim" / "tin_tho_da_phan_loai.csv")
    tho = tho[tho.nguon_du_lieu.str.startswith("CafeF") & tho.ra_soat_tay.isna()]
    lai = tho.tieu_de.map(events.classify)
    khop = (lai.fillna("") == tho.loai_su_kien.fillna("")).mean()
    dat = not sai and khop == 1.0
    ghi("TC04", NHOM, "Phân loại tin theo luật từ khóa (gồm tiêu đề Unicode NFD) và tái lập trên tin thật",
        f"{len(mau)} tiêu đề mẫu (4 sự kiện, 3 tin phải loại, 1 ESOP, 1 tiêu đề NFD); "
        f"{len(tho)} tin CafeF thô chưa rà soát tay",
        f"{len(mau)}/{len(mau)} tiêu đề đúng loại; tái lập 100% loại đã lưu",
        f"{len(mau) - len(sai)}/{len(mau)} đúng {sai if sai else ''}; tái lập {khop:.2%}", dat)
    assert dat


def test_tc05_gop_tin_trung(ghi):
    from crawler import events
    t = pd.Timestamp
    tin = pd.DataFrame([
        ("ACB", "doi_lanh_dao", t("2024-03-01 09:00"), "ACB bổ nhiệm Tổng giám đốc mới", "u1"),
        ("ACB", "doi_lanh_dao", t("2024-03-03 10:00"), "ACB: Thông báo bổ nhiệm Tổng giám đốc", "u2"),
        ("ACB", "doi_lanh_dao", t("2024-03-20 10:00"), "ACB miễn nhiệm Chủ tịch HĐQT", "u3"),
        ("ACB", "tang_von", t("2024-04-02 08:00"), "ACB: Nghị quyết HĐQT về tăng vốn điều lệ", "u4"),
        ("ACB", "tang_von", t("2024-05-20 08:00"), "ACB: Kết quả phát hành cổ phiếu trả cổ tức", "u5"),
        ("ACB", "tang_von", t("2024-07-05 08:00"), "ACB: Phương án phát hành cổ phiếu ESOP", "u6"),
        ("VCB", "hop_tac_trung_thau", t("2024-06-01 08:00"), "VCB ký kết hợp tác với Tập đoàn X", "u7"),
        ("VCB", "hop_tac_trung_thau", t("2024-06-01 15:00"), "VCB ký kết hợp tác với Tập đoàn X", "u8"),
    ], columns=["ma_nh", "loai_su_kien", "ngay_cong_bo", "tieu_de", "nguon"]).assign(nguon_du_lieu="giả lập")
    kq = events._dedup(tin).sort_values(["ma_nh", "loai_su_kien", "ngay_cong_bo"])
    gop = list(zip(kq.ma_nh, kq.loai_su_kien, kq.so_tin_gop))
    mong = [("ACB", "doi_lanh_dao", 2), ("ACB", "doi_lanh_dao", 1), ("ACB", "tang_von", 2),
            ("ACB", "tang_von", 1), ("VCB", "hop_tac_trung_thau", 1)]
    giu_tin_som = kq.iloc[0].ngay_cong_bo == t("2024-03-01 09:00")
    dat = gop == mong and giu_tin_som
    ghi("TC05", NHOM, "Gộp tin trùng: cùng loại cách ≤ 3 ngày; tăng vốn tối đa 1 sự kiện/quý; tin đăng lại cùng ngày",
        "8 tin giả lập (ACB đổi lãnh đạo 3 tin, ACB tăng vốn 3 tin ở Q2 và Q3, VCB 2 tin trùng tiêu đề cùng ngày)",
        "5 sự kiện, số tin gộp [2, 1, 2, 1, 1]; giữ ngày của tin sớm nhất",
        f"{len(kq)} sự kiện, số tin gộp {[g[2] for g in gop]}; giữ tin sớm nhất: {giu_tin_som}", dat)
    assert dat
