import streamlit as st

from src import config as cf
from web import bieu_do as bd
from web import du_lieu as dl
from web import giao_dien as gd
from web import mo_hinh as mh
from web.giao_dien import e, so

ds = dl.tat_ca()
pn = dl.phan_nhom()
d = pn["du_lieu"]
ho_so = pn["ho_so"]
ds_ky = [k for k in dl.ds_ky() if k in set(d["ky"])]

# Thành viên chính của mỗi nhóm: ngân hàng có quá nửa số quý thuộc nhóm đó
ty_le = d.groupby("ma_nh")["nhom"].value_counts(normalize=True).rename("tl").reset_index()
thanh_vien = {n: [m for m in cf.DS_NGAN_HANG if ((ty_le["ma_nh"] == m) & (ty_le["nhom"] == n) & (ty_le["tl"] > 0.5)).any()]
              for n in ho_so["nhom"]}
nho = ho_so.sort_values("so_quan_sat").iloc[0]
tv_nho = thanh_vien[nho["nhom"]]

gd.dau_trang("Phân nhóm", "Nhóm theo đặc điểm tài chính",
             f"8 ngân hàng qua {len(ds_ky)} quý, xếp theo mức tương đồng của 6 chỉ số: ROA, ROE, NIM, nợ xấu, CAR, LDR")
gd.nhan_dinh(f"{' và '.join(cf.TEN_DAY_DU[m] for m in tv_nho)} đứng riêng một nhóm: {e(nho['ten_nhom'].lower())}."
             if tv_nho and len(tv_nho) <= 3 else f"Tám ngân hàng chia thành {pn['k']} nhóm đặc điểm tài chính.")

with gd.the("ban-do"):
    gd.tieu_the("Bản đồ đặc điểm tài chính", "Mỗi chấm là một ngân hàng trong một quý; chấm càng gần nhau, cơ cấu tài chính "
                "càng giống")
    noi_bat = st.pills("Vẽ đường đi của", ["Không"] + cf.DS_NGAN_HANG, default="Không", key="pn_nb") or "Không"
    bd.ve(bd.ban_do(pn, None if noi_bat == "Không" else noi_bat, cao=500), key="pn_bd")
    dem = d.groupby(["ma_nh", "nhom"]).size().unstack(fill_value=0).reindex(cf.DS_NGAN_HANG)
    dem.columns = [f"Số quý ở nhóm {c}" for c in dem.columns]
    dem["Nhóm chính"] = d.groupby("ma_nh")["nhom"].agg(lambda s: s.mode().iloc[0]).reindex(cf.DS_NGAN_HANG)
    gd.bang_so(dem.rename_axis("Ngân hàng"), "Xem bảng số: mỗi ngân hàng thuộc nhóm nào", an_chi_so=False)
    tt = pn["tai_trong"]
    truc = {pc: ", ".join(mh.TEN_BIEN[b] for b in tt[pc].abs().nlargest(3).index) for pc in ["PC1", "PC2"]}
    gd.nguon(f"Trục ngang chủ yếu phản ánh {truc['PC1']}; trục dọc phản ánh {truc['PC2']}. Bản đồ hai chiều giữ được "
             f"khoảng {so(pn['phuong_sai'].sum() * 100, 0)} khác biệt giữa các ngân hàng.")

for c, (_, r) in zip(st.columns(len(ho_so), gap="medium"), ho_so.iterrows()):
    tv = " ".join(gd.chip(m) for m in thanh_vien[r["nhom"]]) or "<span class='nguon'>–</span>"
    with c, gd.the(f"nhom-{r['nhom']}"):
        st.html(
            f"<div style='display:flex;align-items:center;gap:12px'><span style='width:40px;height:40px;border-radius:10px;"
            f"background:{gd.mau_nhom(r['nhom'])};color:#FFFFFF;display:flex;align-items:center;justify-content:center;"
            f"font-weight:700;font-size:1.05rem;flex:none'>{r['nhom']}</span><div><b style='font-size:.98rem;line-height:1.3'>"
            f"{e(r['ten_nhom'])}</b><div class='nguon'>Bình quân của nhóm</div></div></div>"
            f"<div style='display:flex;gap:12px;flex-wrap:wrap;margin:12px 0'>{tv}</div>"
            "<div style='display:grid;grid-template-columns:repeat(auto-fill,minmax(64px,1fr));gap:8px 10px;padding-top:10px;"
            "border-top:1px solid var(--ke)'>"
            + "".join(f"<div><div class='nguon'>{mh.TEN_BIEN[b]}</div><b class='num'>{so(r[b])}</b></div>" for b in mh.FIN)
            + "</div>")

# ---- Khác biệt giữa các nhóm ----------------------------------------------------------------------------------
z = pn["z"]
lech = z.loc[nho["nhom"]].abs().nlargest(2)
with gd.the("lech"):
    gd.tieu_the("Khác biệt giữa các nhóm",
                f"Nhóm {nho['nhom']} lệch nhiều nhất ở {mh.TEN_DE_HIEU[lech.index[0]]} và {mh.TEN_DE_HIEU[lech.index[1]]}",
                "0 = mức trung bình chung; thanh càng dài, nhóm càng khác biệt")
    bd.ve(bd.lech_nhom(z), key="pn_lech")
    gd.bang_so(z.rename(columns=mh.TEN_BIEN).rename_axis("Nhóm"), "Xem bảng số: lệch so với trung bình chung "
               "(đơn vị độ lệch chuẩn)", an_chi_so=False, dinh_dang={mh.TEN_BIEN[c]: "%+.2f" for c in z.columns})

# ---- Theo thời gian --------------------------------------------------------------------------------------------
o = d.sort_values(["ma_nh", "ky_so"])
truoc = o.groupby("ma_nh")["nhom"].shift()
so_doi = int((truoc.notna() & (truoc != o["nhom"])).sum())
with gd.the("luoi"):
    gd.tieu_the("Qua từng quý",
                ("Không ngân hàng nào đổi nhóm" if so_doi == 0 else f"{so_doi} lần đổi nhóm") + f" trong {len(ds_ky)} quý"
                + (" – nhóm phản ánh đặc điểm bền vững của mỗi ngân hàng" if so_doi <= 3 else ""),
                "Mỗi ô là một quý của một ngân hàng, tô theo nhóm")
    bd.ve(bd.luoi_nhom(d, ds_ky), key="pn_luoi")
    luoi = d.pivot(index="ky", columns="ma_nh", values="nhom").reindex(index=ds_ky, columns=cf.DS_NGAN_HANG)
    luoi.index = [f"Q{k[-1]}/{k[:4]}" for k in luoi.index]
    gd.bang_so(luoi.iloc[::-1].rename_axis("Quý"), "Xem bảng số: nhóm của từng ngân hàng mỗi quý", an_chi_so=False, cao=320)
    with st.expander(f"Vì sao chia {pn['k']} nhóm"):
        ck = ds["chon_k_quan"] if ds["chon_k_quan"] is not None else pn["chon_k"].rename(columns={"Nhóm nhỏ nhất": "smallest_cluster"})
        st.markdown(f"Thử chia từ 2 đến 6 nhóm và giữ cách chia có ranh giới giữa các nhóm rõ nhất: **{pn['k']} nhóm**. "
                    "Chia 5–6 nhóm sinh ra những nhóm chỉ vài quan sát, quá nhỏ để có ý nghĩa.")
        bd.ve(bd.duong_nho(ck["K"], ck["Silhouette"], "Độ rõ ranh giới giữa các nhóm (cao là rõ) theo số nhóm"), key="pn_sil")
        st.dataframe(ck[["K", "Silhouette"]].rename(columns={"K": "Số nhóm", "Silhouette": "Độ rõ ranh giới"}),
                     hide_index=True, width="stretch",
                     column_config={"Độ rõ ranh giới": st.column_config.NumberColumn(format="%.3f")})

gd.chan_trang()
