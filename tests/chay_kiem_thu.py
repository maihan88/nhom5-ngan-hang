"""
chay_kiem_thu.py – Chạy bộ kiểm thử, lưu kết quả và vẽ biểu đồ phân tích kiểm thử / lỗi.

    py tests/chay_kiem_thu.py --lan 1      # lần chạy đầu
    py tests/chay_kiem_thu.py --lan 2      # chạy lại sau khi sửa lỗi (kiểm thử hồi quy)
    py tests/chay_kiem_thu.py --chi-ve     # không chạy pytest, chỉ tổng hợp và vẽ lại từ các file đã có

Đầu ra trong tests/ket_qua/:
    ket_qua_kiem_thu_lan<N>.csv   – từng ca: dữ liệu kiểm thử, mong đợi, thực tế, trạng thái (do conftest.py ghi)
    tong_hop_kiem_thu.csv         – số ca đạt/không đạt theo nhóm và lần chạy
    tong_hop_loi.csv              – số lỗi theo loại và mức độ
    hinh_ket_qua_kiem_thu.png     – biểu đồ kết quả theo nhóm ca kiểm thử, lần 1 và lần 2
    hinh_tinh_trang_loi.png       – biểu đồ lỗi theo loại và mức độ
Nhật ký lỗi (nhập tay, có nguồn minh chứng): tests/nhat_ky_loi.csv
"""
from pathlib import Path
import argparse
import os
import subprocess
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

THU_MUC = Path(__file__).resolve().parent
KQ = THU_MUC / "ket_qua"


def chay_pytest(lan):
    moi_truong = {**os.environ, "LAN_CHAY": str(lan), "PYTHONUTF8": "1", "MPLBACKEND": "Agg"}
    lenh = [sys.executable, "-m", "pytest", str(THU_MUC), "-q", "-p", "no:cacheprovider",
            f"--junitxml={KQ / f'junit_lan{lan}.xml'}"]
    print("$", " ".join(lenh))
    return subprocess.run(lenh, cwd=THU_MUC.parent, env=moi_truong).returncode


def tong_hop():
    files = sorted(KQ.glob("ket_qua_kiem_thu_lan*.csv"))
    if not files:
        print("Chưa có kết quả kiểm thử.")
        return
    kq = pd.concat([pd.read_csv(f) for f in files], ignore_index=True)
    bang = (kq.groupby(["lan_chay", "nhom", "trang_thai"]).size().unstack(fill_value=0)
              .reindex(columns=["ĐẠT", "KHÔNG ĐẠT"], fill_value=0).reset_index())
    bang.to_csv(KQ / "tong_hop_kiem_thu.csv", index=False, encoding="utf-8-sig")
    print(bang.to_string(index=False))

    lans = sorted(kq.lan_chay.unique())
    nhom = sorted(kq.nhom.unique())
    fig, axes = plt.subplots(1, len(lans), figsize=(4.2 * len(lans), 3.8), dpi=200, sharey=True, squeeze=False)
    for ax, lan in zip(axes[0], lans):
        s = bang[bang.lan_chay == lan].set_index("nhom").reindex(nhom, fill_value=0)
        ten = [n.split(". ")[1] for n in nhom]
        ax.bar(ten, s["ĐẠT"], color="#548235", label="Đạt")
        ax.bar(ten, s["KHÔNG ĐẠT"], bottom=s["ĐẠT"], color="#c00000", label="Không đạt")
        for i, (d, k) in enumerate(zip(s["ĐẠT"], s["KHÔNG ĐẠT"])):
            ax.text(i, d + k + 0.1, f"{d}/{d + k}", ha="center", fontsize=8)
        tong = int(s[["ĐẠT", "KHÔNG ĐẠT"]].to_numpy().sum())
        ax.set_title(f"Lần chạy {lan}: {int(s['ĐẠT'].sum())}/{tong} lượt đạt", fontsize=10)
        ax.set_ylim(0, s[["ĐẠT", "KHÔNG ĐẠT"]].sum(axis=1).max() + 1.2)
        ax.tick_params(axis="x", labelsize=7.5, rotation=12)
        ax.set_xlabel("Nhóm ca kiểm thử")
    axes[0][0].set_ylabel("Số lượt kiểm thử (lượt)")
    axes[0][0].legend(fontsize=8, loc="upper left")
    fig.suptitle("Kết quả kiểm thử theo nhóm ca, trước và sau khi sửa lỗi", fontsize=11)
    fig.tight_layout(); fig.savefig(KQ / "hinh_ket_qua_kiem_thu.png"); plt.close(fig)

    nk = THU_MUC / "nhat_ky_loi.csv"
    if nk.exists():
        loi = pd.read_csv(nk)
        muc = ["Nghiêm trọng", "Trung bình", "Thấp"]
        th = (loi.groupby(["loai_loi", "muc_do"]).size().unstack(fill_value=0).reindex(columns=muc, fill_value=0))
        th.reset_index().to_csv(KQ / "tong_hop_loi.csv", index=False, encoding="utf-8-sig")
        print(th.to_string())
        print(loi.groupby(["cach_phat_hien"]).size().to_string())
        print(loi.groupby(["trang_thai"]).size().to_string())
        fig, ax = plt.subplots(figsize=(7.6, 3.2), dpi=200)
        mau = {"Nghiêm trọng": "#c00000", "Trung bình": "#ed7d31", "Thấp": "#a5a5a5"}
        trai = pd.Series(0, index=th.index)
        for m in muc:
            ax.barh(th.index, th[m], left=trai, color=mau[m], label=m)
            trai = trai + th[m]
        for y, v in zip(th.index, trai):
            ax.text(v + 0.05, y, str(int(v)), va="center", fontsize=8)
        ax.set_xlabel("Số lỗi ghi nhận (lỗi)"); ax.set_ylabel("Loại lỗi")
        ax.set_title(f"{len(loi)} lỗi ghi nhận theo loại và mức độ; "
                     f"{int((loi.trang_thai == 'Đã sửa, kiểm thử lại đạt').sum())} lỗi đã sửa và kiểm thử lại đạt",
                     fontsize=10)
        ax.set_xlim(0, trai.max() + 1.2)
        ax.legend(fontsize=8, loc="upper left", bbox_to_anchor=(1.01, 1.0), title="Mức độ", title_fontsize=8)
        fig.tight_layout(); fig.savefig(KQ / "hinh_tinh_trang_loi.png"); plt.close(fig)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--lan", type=int, default=1)
    ap.add_argument("--chi-ve", action="store_true")
    a = ap.parse_args()
    KQ.mkdir(parents=True, exist_ok=True)
    ma = 0 if a.chi_ve else chay_pytest(a.lan)
    tong_hop()
    sys.exit(ma)
