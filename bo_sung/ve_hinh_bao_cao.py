"""
ve_hinh_bao_cao.py – Vẽ lại các hình của báo cáo cuối kỳ từ bảng kết quả của nhóm (không tính toán lại mô hình).

    py bo_sung/ve_hinh_bao_cao.py        (chạy ở thư mục gốc, sau chay_tat_ca.py và bo_sung/phan_tich_bo_sung.py)

Đầu vào: Nghi/Nhóm5-PTDL/outputs/{tang_truong,dinh_gia}.csv; Quan/dataset_nhom5/outputs/tables/
{confusion_matrices,k_selection,cluster_assignments}.csv.  Đầu ra: bo_sung/ket_qua/hinh_bc_*.png
Màu ngân hàng lấy theo quy ước chung của nhóm (Nghi/Nhóm5-PTDL/src/config.py: MAU_NGAN_HANG).
"""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

GOC = Path(__file__).resolve().parents[1]
KQ_NGHI = GOC / "Nghi" / "Nhóm5-PTDL" / "outputs"
KQ_QUAN = GOC / "Quan" / "dataset_nhom5" / "outputs" / "tables"
RA = Path(__file__).resolve().parent / "ket_qua"
RA.mkdir(parents=True, exist_ok=True)

MAU = {"VCB": "#0B3C6E", "BID": "#2F6DB5", "CTG": "#7CB3E6", "TCB": "#C8323C",
       "MBB": "#E69F00", "ACB": "#009E73", "STB": "#7B4EA3", "VPB": "#8C6D31"}
plt.rcParams.update({"font.size": 9, "axes.titlesize": 10.5, "axes.spines.top": False,
                     "axes.spines.right": False, "axes.grid": True, "grid.alpha": .25})


def luu(fig, ten):
    fig.tight_layout()
    fig.savefig(RA / f"hinh_bc_{ten}.png", dpi=220)
    plt.close(fig)


def tang_truong():
    t = pd.read_csv(KQ_NGHI / "tang_truong.csv")
    s = t[(t.chi_so == "tin_dung") & (t.cap_do == "tom_tat")].set_index("ma_nh")
    fig, ax = plt.subplots(figsize=(7.0, 3.9))
    lech = {"BID": (-26, -12), "CTG": (6, 6), "STB": (6, -10)}   # tránh chồng nhãn
    for nh, r in s.iterrows():
        ax.scatter(r.do_lech_chuan, r.gia_tri, s=90, color=MAU[nh], edgecolor="white", zorder=3)
        ax.annotate(nh, (r.do_lech_chuan, r.gia_tri), xytext=lech.get(nh, (6, 4)), textcoords="offset points",
                    fontsize=9, color=MAU[nh], fontweight="bold")
    mx, my = s.do_lech_chuan.median(), s.gia_tri.median()
    ax.axvline(mx, ls=":", color="grey"); ax.axhline(my, ls=":", color="grey")
    kw = dict(fontsize=8, color="#555555", style="italic")
    ax.text(s.do_lech_chuan.min(), s.gia_tri.max() + .6, "Nhanh và đều", **kw)
    ax.text(s.do_lech_chuan.max(), s.gia_tri.max() + .6, "Nhanh nhưng thất thường", ha="right", **kw)
    ax.text(s.do_lech_chuan.max(), s.gia_tri.min() - 1.6, "Chậm và thất thường", ha="right", **kw)
    ax.text(s.do_lech_chuan.min(), s.gia_tri.min() - 2.4, "Chậm nhưng đều", **kw)
    ax.set_xlabel("Độ lệch chuẩn tăng trưởng tín dụng qua 5 năm (điểm %) – càng nhỏ càng đều")
    ax.set_ylabel("Tăng trưởng tín dụng bình quân (%/năm)")
    ax.set_title("Tăng trưởng dư nợ cho vay so cùng kỳ, 2021–2025 (đường chấm: trung vị 8 ngân hàng)")
    ax.set_ylim(s.gia_tri.min() - 3, s.gia_tri.max() + 3)
    luu(fig, "tang_truong_nhanh_deu")


def pb_roe():
    d = pd.read_csv(KQ_NGHI / "dinh_gia.csv")
    d = d[d.cap_do == "ngan_hang_quy"]
    cuoi = d[(d.nam == d.nam.max()) & (d.quy == d[d.nam == d.nam.max()].quy.max())]
    nam, quy = int(cuoi.nam.iloc[0]), cuoi.quy.iloc[0]
    fig, ax = plt.subplots(figsize=(7.0, 4.0))
    truoc = d.drop(cuoi.index)
    ax.scatter(truoc.roe_4_quy, truoc.pb, s=14, color="#BBBBBB", label="Các quý trước", zorder=2)
    lech = {"TCB": (-30, 4), "ACB": (-30, -13), "MBB": (-12, 8), "CTG": (6, -11), "VPB": (6, -10)}
    for r in cuoi.itertuples():
        ax.scatter(r.roe_4_quy, r.pb, s=90, color=MAU[r.ma_nh], edgecolor="white", zorder=3)
        ax.annotate(r.ma_nh, (r.roe_4_quy, r.pb), xytext=lech.get(r.ma_nh, (6, 4)), textcoords="offset points",
                    fontsize=9, color=MAU[r.ma_nh], fontweight="bold")
    ax.axvline(cuoi.roe_4_quy.median(), ls=":", color="grey")
    ax.axhline(cuoi.pb.median(), ls=":", color="grey")
    ax.set_xlabel("ROE 4 quý gần nhất (%)"); ax.set_ylabel("P/B cuối quý (lần)")
    ax.set_title(f"P/B và ROE 4 quý của 8 ngân hàng tại {quy}/{nam} (đường chấm: trung vị của quý)")
    ax.legend(loc="upper left", fontsize=8)
    luu(fig, "pb_roe")


def ma_tran_nham_lan():
    c = pd.read_csv(KQ_QUAN / "confusion_matrices.csv").set_index("Model")
    ten = {"Baseline": "Mốc so sánh", "Financial Only": "M1: Chỉ tài chính",
           "Financial + General Event": "M2: + cờ sự kiện", "Financial + Event Categories": "M3: + loại sự kiện"}
    fig, axes = plt.subplots(1, 4, figsize=(7.2, 2.75))
    for ax, (m, r) in zip(axes, c.iterrows()):
        mt = np.array([[r.TN, r.FP], [r.FN, r.TP]])
        ax.imshow(mt, cmap="Blues", vmin=0, vmax=16)
        for i in range(2):
            for j in range(2):
                ax.text(j, i, int(mt[i, j]), ha="center", va="center", fontsize=11,
                        color="white" if mt[i, j] > 9 else "black")
        acc = (r.TN + r.TP) / mt.sum()
        ax.set_title(f"{ten[m]}\nAccuracy = {acc:.3f}".replace(".", ","), fontsize=8.5)
        ax.set_xticks([0, 1], ["Không tăng", "Tăng"], fontsize=7.5)
        ax.set_yticks([0, 1], ["Không tăng", "Tăng"] if ax is axes[0] else ["", ""], fontsize=7.5)
        ax.set_xlabel("Dự đoán", fontsize=8); ax.grid(False)
    axes[0].set_ylabel("Thực tế", fontsize=8)
    fig.suptitle("Ma trận nhầm lẫn trên tập kiểm tra năm 2025 (32 ngân hàng–quý; số ô = số quan sát)", fontsize=10)
    luu(fig, "ma_tran_nham_lan")


def phan_cum():
    k = pd.read_csv(KQ_QUAN / "k_selection.csv")
    a = pd.read_csv(KQ_QUAN / "cluster_assignments.csv")
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(7.2, 3.3), gridspec_kw={"width_ratios": [1, 1.5]})
    ax1.plot(k.K, k.Inertia, "o-", color="#1f4e79", label="Inertia")
    ax1.set_xlabel("Số cụm K"); ax1.set_ylabel("Inertia (tổng bình phương khoảng cách)", color="#1f4e79")
    ax1b = ax1.twinx()
    ax1b.plot(k.K, k.Silhouette, "s--", color="#c55a11", label="Silhouette")
    ax1b.set_ylabel("Hệ số Silhouette", color="#c55a11"); ax1b.grid(False)
    ax1b.spines["right"].set_visible(True)
    ax1.set_title("(a) Chọn số cụm K")
    ax1.set_xticks(k.K)
    nhom_lon = a.cluster.value_counts().index[0]
    for nh in MAU:
        s = a[a.ma_nh == nh]
        ax2.scatter(s.PC1, s.PC2, s=16, color=MAU[nh], label=nh,
                    marker="o" if s.cluster.iloc[0] == nhom_lon else "s", alpha=.85)
    x = a[(a.ma_nh == "STB") & (a.quy == "Q4") & (a.nam == 2025)]
    if len(x):
        ax2.annotate("STB Q4/2025", (x.PC1.iloc[0], x.PC2.iloc[0]), xytext=(8, 4),
                     textcoords="offset points", fontsize=7.5)
    ax2.set_xlabel("PC1 (47,4% phương sai)"); ax2.set_ylabel("PC2 (32,2% phương sai)")
    ax2.set_title("(b) Bản đồ PCA: tròn = nhóm A, vuông = nhóm B")
    ax2.legend(fontsize=7, ncol=2, loc="lower right", handletextpad=.2, columnspacing=.6)
    fig.suptitle("Phân cụm K-Means trên 6 chỉ số chuẩn hóa của 184 ngân hàng–quý", fontsize=10)
    luu(fig, "phan_cum_pca")


if __name__ == "__main__":
    tang_truong(); pb_roe(); ma_tran_nham_lan(); phan_cum()
    print("Đã vẽ:", ", ".join(p.name for p in sorted(RA.glob("hinh_bc_*.png"))))
