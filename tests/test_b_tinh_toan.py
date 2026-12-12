"""Nhóm B – Kiểm thử tính đúng của phép tính (chỉ số tài chính, giá, nhãn, kiểm định)."""
import numpy as np
import pandas as pd
from scipy import stats

NHOM = "B. Tính đúng phép tính"


def test_tc06_chi_so_tai_chinh(bang, ghi):
    from crawler.financials import _avg_with_prev
    # (1) Hàm bình quân đầu – cuối kỳ trên dữ liệu tính tay
    bq = _avg_with_prev(pd.Series([100.0, 200.0, 400.0])).tolist()
    # (2) Tính lại độc lập ROA, ROE, NIM, LDR từ số gốc của Bảng 1 (quý có số dư đầu kỳ trong bảng)
    b1 = bang["bang1_tai_chinh_quy"].sort_values(["ma_nh", "nam", "quy"]).copy()
    g = b1.groupby("ma_nh")
    tb = lambda c: (b1[c] + g[c].shift(1)) / 2
    tinh = pd.DataFrame({
        "roa": b1.loi_nhuan_sau_thue * 4 / tb("tong_tai_san") * 100,
        "roe": b1.loi_nhuan_sau_thue * 4 / tb("von_chu_so_huu") * 100,
        "nim": b1.thu_nhap_lai_thuan * 4 / tb("tai_san_sinh_lai") * 100,
        "ldr": b1.tong_du_no / b1.tien_gui_khach_hang * 100,
    })
    co = tinh.roa.notna()
    lech = {c: float(np.nanmax(np.abs(tinh.loc[co, c] - b1.loc[co, c]))) for c in tinh}
    dat = np.allclose(bq, [100, 150, 300]) and all(v < 1e-3 for v in lech.values())
    ghi("TC06", NHOM, "ROA, ROE, NIM (năm hóa ×4, bình quân đầu–cuối quý) và LDR tính đúng công thức",
        f"Chuỗi tính tay [100, 200, 400]; {int(co.sum())} ngân hàng–quý thật của Bảng 1 (từ Q2/2021)",
        "Bình quân = [100, 150, 300]; tính lại độc lập lệch < 0,001 điểm % so với Bảng 1",
        f"Bình quân = {bq}; lệch lớn nhất " + ", ".join(f"{k.upper()} {v:.1e}" for k, v in lech.items()), dat)
    assert dat


def test_tc07_loi_suat_va_nhan(ghi):
    from crawler import prices
    ngay = pd.bdate_range("2020-12-01", "2021-12-31")
    muc = {2020: {4: 10.0}, 2021: {1: 12.0, 2: 15.0, 3: 18.0, 4: 16.0}}
    gia = [muc[d.year][d.quarter] for d in ngay]
    daily = pd.DataFrame({"ma_nh": "TST", "ngay": ngay, "gia_dong_cua_dieu_chinh": gia, "gia_dong_cua": gia,
                          "gia_cao_nhat_dieu_chinh": gia, "gia_thap_nhat_dieu_chinh": gia})
    q = prices.aggregate_quarterly(daily).set_index("quy")
    loi_suat = q.ty_suat_sinh_loi_quy.round(4).to_dict()
    nhan = q.xu_huong_quy_sau.to_dict()
    mong_ls = {"Q1": 20.0, "Q2": 25.0, "Q3": 20.0, "Q4": round((16 / 18 - 1) * 100, 4)}
    mong_nhan = {"Q1": 1.0, "Q2": 0.0, "Q3": np.nan, "Q4": np.nan}
    dat = loi_suat == mong_ls and all((pd.isna(nhan[k]) and pd.isna(v)) or nhan[k] == v for k, v in mong_nhan.items())
    ghi("TC07", NHOM, "Lợi suất quý dùng giá cuối quý trước; nhãn đo từ mốc cuối quý + 45 ngày; chưa có giá thì để trống",
        "Giá ngày giả lập mã TST: Q4/2020 = 10; 2021: Q1 = 12, Q2 = 15, Q3 = 18, Q4 = 16 (dữ liệu dừng 31/12/2021)",
        f"Lợi suất {mong_ls}; nhãn Q1 = 1 (15→18), Q2 = 0 (18→16), Q3 và Q4 trống (mốc 14/02/2022 vượt dữ liệu)",
        f"Lợi suất {loi_suat}; nhãn {nhan}", dat)
    assert dat


def test_tc08_kiem_dinh_hai_nhom(bang, ghi):
    from src.thong_ke import kiem_dinh_hai_nhom
    p = np.linspace(0.01, 0.99, 40)
    chuan = stats.norm.ppf(p)
    tinh_huong = {
        "chuẩn, cùng phương sai": (chuan + 1, chuan, "Student t"),
        "chuẩn, khác phương sai": (4 * chuan + 1, chuan, "Welch t"),
        "lệch phải (mũ)": (stats.expon.ppf(p) + 0.5, stats.expon.ppf(p), "Mann-Whitney U"),
    }
    chon = {k: kiem_dinh_hai_nhom(a, b)["kiem_dinh"] for k, (a, b, _) in tinh_huong.items()}
    # Tái lập kết quả NIM quốc doanh – tư nhân (ngân hàng–năm) trong báo cáo
    b4 = bang["bang4_tong_hop"]
    nh_nam = b4.groupby(["loai_hinh_so_huu", "ma_nh", "nam"], as_index=False)["nim"].mean()
    qd = nh_nam[nh_nam.loai_hinh_so_huu.str.contains("Quốc")].nim
    tn = nh_nam[~nh_nam.loai_hinh_so_huu.str.contains("Quốc")].nim
    kq = kiem_dinh_hai_nhom(qd, tn)
    dat = all(chon[k] == v[2] for k, v in tinh_huong.items()) and kq["kiem_dinh"] == "Mann-Whitney U" \
        and kq["thong_ke"] == 42 and kq["p_value"] < 0.001
    ghi("TC08", NHOM, "Hàm kiểm định chọn đúng phép kiểm theo điều kiện (Shapiro, Levene) và tái lập kết quả NIM",
        "3 cặp mẫu 40 quan sát dựng từ phân vị lý thuyết; NIM bình quân ngân hàng–năm (18 QD, 30 TN)",
        "Student t / Welch t / Mann-Whitney U; NIM: Mann-Whitney, U = 42, p < 0,001",
        f"{' / '.join(chon.values())}; NIM: {kq['kiem_dinh']}, U = {kq['thong_ke']:.0f}, p = {kq['p_value']:.2e}", dat)
    assert dat


def test_tc09_dinh_gia_va_nhan(bang, ghi):
    b4 = bang["bang4_tong_hop"]
    lech_pb = float(np.nanmax(np.abs(b4.gia_thuc_te_cuoi_quy * 1000 / b4.bvps - b4.pb)))
    lech_pe = float(np.nanmax(np.abs(b4.gia_thuc_te_cuoi_quy * 1000 / b4.eps_4_quy - b4.pe)))
    lech_ls = float(np.nanmax(np.abs((b4.gia_cuoi_quy / b4.gia_dau_quy - 1) * 100 - b4.ty_suat_sinh_loi_quy)))
    co_nhan = b4[b4.xu_huong_quy_sau.notna()]
    sai_nhan = int(((co_nhan.ty_suat_sinh_loi_quy_sau > 0).astype(int) != co_nhan.xu_huong_quy_sau).sum())
    dat = max(lech_pb, lech_pe, lech_ls) < 1e-3 and sai_nhan == 0
    ghi("TC09", NHOM, "P/B, P/E, lợi suất quý và nhãn trong Bảng 4 đúng công thức",
        f"184 dòng Bảng 4; {len(co_nhan)} dòng có nhãn",
        "Lệch < 0,001 ở P/B, P/E, lợi suất; 0 nhãn sai so với dấu của lợi suất kỳ sau",
        f"Lệch lớn nhất P/B {lech_pb:.1e}, P/E {lech_pe:.1e}, lợi suất {lech_ls:.1e}; {sai_nhan} nhãn sai", dat)
    assert dat
