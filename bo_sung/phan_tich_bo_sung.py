"""
phan_tich_bo_sung.py – Các phân tích bổ sung cho báo cáo cuối kỳ (Nhóm 5).

1. Kiểm định chéo theo thời gian (walk-forward, cửa sổ mở rộng) trên tập huấn luyện 2021–2024
   để chọn bộ biến và tham số C của hồi quy logistic. Tập kiểm tra 2025 chỉ được dùng MỘT lần,
   sau khi đã chốt cấu hình.
2. Kiểm định Chi-bình phương về tính độc lập trên các quan sát đã có nhãn:
   (a) quý có sự kiện phi tài chính  <->  giá cổ phiếu quý sau tăng;
   (b) nhóm sở hữu (quốc doanh / tư nhân)  <->  giá cổ phiếu quý sau tăng.
3. Phân tích sai số của mô hình trên năm kiểm tra theo ngân hàng và theo quý.

Chạy ở thư mục gốc dự án:   py bo_sung/phan_tich_bo_sung.py
Đầu ra: bo_sung/ket_qua/*.csv và bo_sung/ket_qua/hinh_*.png
Dữ liệu đầu vào: Han/PTDL_3/data/output/bang4_tong_hop.csv (bộ dữ liệu Q1/2021–Q3/2026 của báo cáo).
random_state = 42 ở mọi mô hình.
"""
from pathlib import Path
import sys

import numpy as np
import pandas as pd
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy import stats
from sklearn.compose import ColumnTransformer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, f1_score, roc_auc_score
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

GOC = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(GOC / "Quan" / "dataset_nhom5" / "src"))
from utils import FIN, CAT, TARGET, prediction_data, test_year  # noqa: E402  (dùng đúng quy tắc của Quân)

DU_LIEU = GOC / "Han" / "PTDL_3" / "data" / "output" / "bang4_tong_hop.csv"
DU_DOAN_TEST = GOC / "Quan" / "dataset_nhom5" / "outputs" / "tables" / "test_predictions.csv"
RA = Path(__file__).resolve().parent / "ket_qua"
RA.mkdir(parents=True, exist_ok=True)

BO_BIEN = {
    "M1: Chỉ tài chính": FIN,
    "M2: Tài chính + cờ sự kiện": FIN + ["co_su_kien"],
    "M3: Tài chính + loại sự kiện": FIN + CAT,
}
LUOI_C = [0.01, 0.1, 1.0, 10.0]
NGUONG_HOA = 0.005   # chênh AUC nhỏ hơn mức này coi như bằng nhau -> ưu tiên mô hình đơn giản hơn


def mo_hinh(bien, C):
    """Cùng thiết kế với Quan/dataset_nhom5/src/logistic_model.py, chỉ thêm tham số C."""
    su_kien = [c for c in bien if c not in FIN]
    xu_ly = ColumnTransformer([("financial", StandardScaler(), FIN), ("events", "passthrough", su_kien)],
                              verbose_feature_names_out=False)
    return Pipeline([("preprocess", xu_ly),
                     ("model", LogisticRegression(C=C, max_iter=1000, random_state=42))])


def danh_gia(y, p):
    du_doan = (p >= 0.5).astype(int)
    return {"accuracy": accuracy_score(y, du_doan), "f1": f1_score(y, du_doan, zero_division=0),
            "auc": roc_auc_score(y, p) if y.nunique() > 1 else np.nan}


def kiem_dinh_cheo(data, nam_test):
    """Walk-forward theo năm: huấn luyện các năm <= t, xác thực năm t+1, t chạy trong tập huấn luyện."""
    nam_train = sorted(data.loc[data.nam < nam_test, "nam"].unique())
    folds = [(nam_train[: i + 1], nam_train[i + 1]) for i in range(len(nam_train) - 1)]
    dong = []
    for ten, bien in BO_BIEN.items():
        for C in LUOI_C:
            for nam_hl, nam_xt in folds:
                tr, xt = data[data.nam.isin(nam_hl)], data[data.nam == nam_xt]
                m = mo_hinh(bien, C).fit(tr[bien], tr[TARGET])
                dong.append({"mo_hinh": ten, "C": C, "nam_huan_luyen": f"{nam_hl[0]}–{nam_hl[-1]}",
                             "nam_xac_thuc": nam_xt, "n_huan_luyen": len(tr), "n_xac_thuc": len(xt),
                             **danh_gia(xt[TARGET], m.predict_proba(xt[bien])[:, 1])})
    # Mốc so sánh: luôn đoán lớp đa số của phần huấn luyện
    for nam_hl, nam_xt in folds:
        tr, xt = data[data.nam.isin(nam_hl)], data[data.nam == nam_xt]
        lop = int(tr[TARGET].mean() >= 0.5)
        du_doan = pd.Series(lop, index=xt.index)
        dong.append({"mo_hinh": "Mốc so sánh (lớp đa số)", "C": np.nan, "nam_huan_luyen": f"{nam_hl[0]}–{nam_hl[-1]}",
                     "nam_xac_thuc": nam_xt, "n_huan_luyen": len(tr), "n_xac_thuc": len(xt),
                     "accuracy": accuracy_score(xt[TARGET], du_doan),
                     "f1": f1_score(xt[TARGET], du_doan, zero_division=0), "auc": 0.5})
    chi_tiet = pd.DataFrame(dong)
    tom_tat = (chi_tiet.groupby(["mo_hinh", "C"], dropna=False)
               .agg(auc_tb=("auc", "mean"), auc_dlc=("auc", "std"), accuracy_tb=("accuracy", "mean"),
                    f1_tb=("f1", "mean"), so_fold=("auc", "size")).reset_index())
    return chi_tiet, tom_tat


def chon_cau_hinh(tom_tat):
    """Quy tắc chốt TRƯỚC khi xem tập kiểm tra: AUC xác thực trung bình cao nhất; nếu chênh < NGUONG_HOA
    thì chọn mô hình ít biến hơn, rồi C nhỏ hơn (chính quy hóa mạnh hơn)."""
    ung_vien = tom_tat[tom_tat.mo_hinh.isin(BO_BIEN)].copy()
    ung_vien["so_bien"] = ung_vien.mo_hinh.map(lambda t: len(BO_BIEN[t]))
    tot_nhat = ung_vien.auc_tb.max()
    gan = ung_vien[ung_vien.auc_tb >= tot_nhat - NGUONG_HOA].sort_values(["so_bien", "C"])
    return gan.iloc[0]


def cau_hinh_auc_cao_nhat(tom_tat):
    """Để đối chiếu: cấu hình có AUC xác thực trung bình cao nhất (không áp dụng quy tắc hòa)."""
    ung_vien = tom_tat[tom_tat.mo_hinh.isin(BO_BIEN)]
    return ung_vien.loc[ung_vien.auc_tb.idxmax()]


def danh_gia_tap_kiem_tra(data, nam_test, cau_hinh):
    tr, te = data[data.nam < nam_test], data[data.nam == nam_test]
    dong = []
    for ten, bien in BO_BIEN.items():
        for C, ghi_chu in [(1.0, "C = 1 (chốt từ đầu, như bản của Quân)"),
                           (float(cau_hinh.C), "C chọn bằng kiểm định chéo")]:
            if ghi_chu.startswith("C chọn") and ten != cau_hinh.mo_hinh:
                continue
            m = mo_hinh(bien, C).fit(tr[bien], tr[TARGET])
            dong.append({"mo_hinh": ten, "C": C, "cach_chon": ghi_chu,
                         **danh_gia(te[TARGET], m.predict_proba(te[bien])[:, 1])})
    return pd.DataFrame(dong).drop_duplicates(["mo_hinh", "C"])


def kiem_dinh_doc_lap(data):
    """Chi-bình phương 2x2 (có hiệu chỉnh Yates) + Cramér V; kiểm tra điều kiện tần số kỳ vọng >= 5."""
    dong = []
    data = data.assign(nhom=np.where(data.loai_hinh_so_huu.astype(str).str.contains("Quốc"), "Quốc doanh", "Tư nhân"))
    for bien, ten in [("co_su_kien", "Có sự kiện trong quý"), ("nhom", "Nhóm sở hữu")]:
        bang = pd.crosstab(data[bien], data[TARGET])
        chi2, p, bac_tu_do, ky_vong = stats.chi2_contingency(bang, correction=True)
        n = int(bang.to_numpy().sum())
        ty_le = (bang[1] / bang.sum(axis=1) * 100).round(1).to_dict()
        dong.append({"bien": ten, "n": n, "bang_tan_so": bang.to_dict(), "ty_le_tang_%": ty_le,
                     "chi2": chi2, "bac_tu_do": bac_tu_do, "p_value": p,
                     "ky_vong_nho_nhat": float(ky_vong.min()), "cramer_v": float(np.sqrt(chi2 / n)),
                     "ket_luan": "Bác bỏ H0 (phụ thuộc)" if p < 0.05 else "Chưa đủ cơ sở bác bỏ H0 (độc lập)"})
    return pd.DataFrame(dong)


def phan_tich_sai_so(data, nam_test):
    du = pd.read_csv(DU_DOAN_TEST)
    du = du[du.Model.isin(["Financial Only", "Financial + General Event"])].copy()
    du["dung"] = (du.actual == du.prediction).astype(int)
    loi_suat = data[data.nam == nam_test][["ma_nh", "quy", "ty_suat_sinh_loi_quy_sau"]]
    du = du.merge(loi_suat, on=["ma_nh", "quy"], how="left")
    du["loai_ket_qua"] = np.select(
        [(du.actual == 1) & (du.prediction == 1), (du.actual == 0) & (du.prediction == 0),
         (du.actual == 0) & (du.prediction == 1)], ["Đúng tăng (TP)", "Đúng không tăng (TN)", "Báo tăng sai (FP)"],
        "Bỏ sót tăng (FN)")
    theo_nh = du.groupby(["Model", "ma_nh"]).agg(so_dung=("dung", "sum"), so_quy=("dung", "size")).reset_index()
    theo_quy = du.groupby(["Model", "quy"]).agg(so_dung=("dung", "sum"), so_nh=("dung", "size"),
                                               ty_le_tang_thuc_te=("actual", "mean"),
                                               loi_suat_tb=("ty_suat_sinh_loi_quy_sau", "mean")).reset_index()
    sai_lon = du[du.dung == 0].assign(do_lon=lambda x: x.ty_suat_sinh_loi_quy_sau.abs()).sort_values("do_lon", ascending=False)
    return du, theo_nh, theo_quy, sai_lon


def ve_hinh(tom_tat, theo_nh):
    mau = {"M1: Chỉ tài chính": "#1f4e79", "M2: Tài chính + cờ sự kiện": "#c55a11", "M3: Tài chính + loại sự kiện": "#548235"}
    fig, ax = plt.subplots(figsize=(7.2, 4.2), dpi=200)
    for ten, m in mau.items():
        s = tom_tat[tom_tat.mo_hinh == ten].sort_values("C")
        ax.errorbar(s.C, s.auc_tb, yerr=s.auc_dlc, marker="o", capsize=3, color=m, label=ten)
    ax.axhline(0.5, ls="--", color="grey", lw=1, label="Đoán ngẫu nhiên / mốc so sánh (AUC = 0,5)")
    ax.set_xscale("log"); ax.set_xticks(LUOI_C); ax.set_xticklabels(["0,01", "0,1", "1", "10"])
    ax.set_xlabel("Tham số chính quy hóa C (thang log)")
    ax.set_ylabel("ROC-AUC xác thực trung bình (3 fold)")
    ax.set_title("Kiểm định chéo theo thời gian trên tập huấn luyện 2021–2024", fontsize=11)
    ax.legend(fontsize=7.5, loc="lower right"); ax.grid(alpha=.3)
    fig.tight_layout(); fig.savefig(RA / "hinh_kiem_dinh_cheo.png"); plt.close(fig)

    s = theo_nh[theo_nh.Model == "Financial + General Event"].sort_values("so_dung")
    fig, ax = plt.subplots(figsize=(7.2, 3.4), dpi=200)
    ax.barh(s.ma_nh, s.so_dung, color="#c55a11")
    for y, v in zip(s.ma_nh, s.so_dung):
        ax.text(v + 0.05, y, f"{v}/4", va="center", fontsize=8)
    ax.axvline(2, ls="--", color="grey", lw=1, label="Mức đoán ngẫu nhiên (2/4 quý)")
    ax.set_xlim(0, 4.6); ax.set_xlabel("Số quý dự đoán đúng chiều trong năm 2025 (quý)")
    ax.set_ylabel("Ngân hàng"); ax.legend(fontsize=8, loc="lower right")
    ax.set_title("Mô hình M2 trên tập kiểm tra 2025: số quý đoán đúng theo ngân hàng", fontsize=11)
    fig.tight_layout(); fig.savefig(RA / "hinh_sai_so_theo_ngan_hang.png"); plt.close(fig)


def main():
    goc = pd.read_csv(DU_LIEU)
    data = prediction_data(goc)
    nam_test = test_year(data)
    data = data[data[TARGET].notna() & (data.nam <= nam_test)].copy()
    data[TARGET] = data[TARGET].astype(int)

    chi_tiet, tom_tat = kiem_dinh_cheo(data, nam_test)
    cau_hinh = chon_cau_hinh(tom_tat)
    kq_test = danh_gia_tap_kiem_tra(data, nam_test, cau_hinh)
    doc_lap = kiem_dinh_doc_lap(data)
    du, theo_nh, theo_quy, sai_lon = phan_tich_sai_so(goc, nam_test)

    chi_tiet.to_csv(RA / "kiem_dinh_cheo_chi_tiet.csv", index=False, encoding="utf-8-sig")
    tom_tat.to_csv(RA / "kiem_dinh_cheo_tom_tat.csv", index=False, encoding="utf-8-sig")
    cao_nhat = cau_hinh_auc_cao_nhat(tom_tat)
    pd.DataFrame([cau_hinh.drop("so_bien").to_dict() | {"quy_tac": "AUC cao nhất, hòa (< 0,005) thì chọn ít biến rồi C nhỏ"},
                  cao_nhat.to_dict() | {"quy_tac": "AUC xác thực trung bình cao nhất"}]).to_csv(
        RA / "cau_hinh_duoc_chon.csv", index=False, encoding="utf-8-sig")
    kq_test.to_csv(RA / "ket_qua_tap_kiem_tra.csv", index=False, encoding="utf-8-sig")
    doc_lap.to_csv(RA / "kiem_dinh_chi_binh_phuong.csv", index=False, encoding="utf-8-sig")
    theo_nh.to_csv(RA / "sai_so_theo_ngan_hang.csv", index=False, encoding="utf-8-sig")
    theo_quy.to_csv(RA / "sai_so_theo_quy.csv", index=False, encoding="utf-8-sig")
    sai_lon.to_csv(RA / "du_doan_sai.csv", index=False, encoding="utf-8-sig")
    ve_hinh(tom_tat, theo_nh)

    pd.set_option("display.width", 200)
    print("Năm kiểm tra:", nam_test, "| quan sát có nhãn:", len(data))
    print(tom_tat.round(3).to_string(index=False))
    print("Theo quy tắc hòa:", cau_hinh.mo_hinh, "C =", cau_hinh.C, "AUC xác thực =", round(cau_hinh.auc_tb, 3))
    print("AUC xác thực cao nhất:", cao_nhat.mo_hinh, "C =", cao_nhat.C, "AUC =", round(cao_nhat.auc_tb, 3))
    print(kq_test.round(3).to_string(index=False))
    print(doc_lap.drop(columns=["bang_tan_so"]).round(4).to_string(index=False))
    print(theo_quy.round(2).to_string(index=False))
    print(theo_nh.to_string(index=False))


if __name__ == "__main__":
    main()
