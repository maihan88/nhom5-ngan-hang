import pandas as pd
import streamlit as st
from scipy import stats

from src import config as cf
from web import bieu_do as bd
from web import du_lieu as dl
from web import giao_dien as gd
from web.giao_dien import e, so

ds = dl.tat_ca()
b4 = ds["tong_hop"]
dg = ds["dinh_gia"]

gd.dau_trang("Định giá", "Giá có xứng với chất lượng?",
             "P/B, P/E cuối quý theo giá thực tế trên bảng điện, so với ROE 4 quý gần nhất")
if dg is None:
    gd.canh_bao("Chưa có kết quả định giá (outputs/dinh_gia.csv). Chạy lại py chay_tat_ca.py.")
    gd.chan_trang()
    st.stop()

nhq = dg[dg["cap_do"] == "ngan_hang_quy"].copy()
nhq["ma_nh"] = nhq["ma_nh"].astype(str)
nhq["ky"] = nhq["nam"].astype(int).astype(str) + nhq["quy"]
ds_ky = [k for k in dl.ds_ky() if k in set(nhq["ky"])]

c1, c2 = st.columns([5, 1.2], vertical_alignment="bottom")
ky = c2.selectbox("Kỳ", ds_ky[::-1], format_func=lambda k: f"Quý {k[-1]}/{k[:4]}", key="dg_ky",
                  label_visibility="collapsed")
nhan_ky = f"Q{ky[-1]}/{ky[:4]}"
d = nhq[nhq["ky"] == ky].copy()
q = b4[b4["ky"] == ky].set_index("ma_nh")
vt = ds_ky.index(ky)
q_truoc = b4[b4["ky"] == ds_ky[vt - 1]].set_index("ma_nh") if vt else None


def _ten(ds_ma):
    return ", ".join(ds_ma)


# ---- Nhận định ---------------------------------------------------------------------------------------------------
re_ = d[d["danh_gia"] == "Rẻ so với ROE"].sort_values("roe_4_quy", ascending=False)["ma_nh"].tolist()
dat = d[d["danh_gia"] == "Đắt so với ROE"].sort_values("pb", ascending=False)["ma_nh"].tolist()
if re_ and dat:
    cau = f"{_ten(re_)} đang rẻ so với ROE; {_ten(dat)} được định giá cao so với ROE."
elif re_:
    cau = f"{_ten(re_)} đang rẻ so với ROE."
elif dat:
    cau = f"{_ten(dat)} được định giá cao so với ROE."
else:
    cau = "Quý này P/B của 8 ngân hàng tương xứng với ROE."
gd.nhan_dinh(cau, f"Nhận định · Quý {ky[-1]}/{ky[:4]}",
             phu="“Rẻ so với ROE”: ROE cao hơn trung vị 8 ngân hàng nhưng P/B thấp hơn trung vị – một gợi ý để xem kỹ, "
                 "không phải khuyến nghị mua bán.")

cao_nhat, thap_nhat = q["pb"].idxmax(), q["pb"].idxmin()
gd.the_so([
    {"nhan": "P/B trung vị 8 NH", "so": so(q["pb"].median(), 2, " lần"),
     "phu": gd.bien_dong(q["pb"].median() - q_truoc["pb"].median(), 0, 2, " lần") if q_truoc is not None else "",
     "ghi": "so với quý trước"},
    {"nhan": "P/E trung vị 8 NH", "so": so(q["pe"].median(), 1, " lần"),
     "phu": gd.bien_dong(q["pe"].median() - q_truoc["pe"].median(), 0, 1, " lần") if q_truoc is not None else "",
     "ghi": "so với quý trước"},
    {"nhan": "P/B cao nhất", "so": so(q.loc[cao_nhat, "pb"], 2, " lần"), "ghi": cf.TEN_DAY_DU[cao_nhat]},
    {"nhan": "P/B thấp nhất", "so": so(q.loc[thap_nhat, "pb"], 2, " lần"), "ghi": cf.TEN_DAY_DU[thap_nhat]},
], rong=200)

# ---- Bản đồ P/B – ROE -----------------------------------------------------------------------------------------------
with gd.the("pb-roe"):
    gd.tieu_the("P/B so với ROE", f"8 ngân hàng · {nhan_ky} · vạch chấm: trung vị 8 ngân hàng trong quý; chấm xám: "
                f"các quý khác; nét đứt: xu hướng chung {ds_ky[0][:4]}–{ds_ky[-1][:4]}",
                "Rê chuột vào chấm để xem P/E")
    che_do = st.segmented_control("Chế độ xem", ["Một quý", "Chạy qua các quý"], default="Một quý", key="dg_che_do",
                                  label_visibility="collapsed") or "Một quý"
    if che_do == "Một quý":
        xem = st.pills("Xem đường đi qua các quý của", ["Không"] + cf.DS_NGAN_HANG, default="Không", key="dg_nb") or "Không"
        ls = nhq[(nhq["ma_nh"] == xem) & (nhq["ky"] <= ky)] if xem != "Không" else None
        bd.ve(bd.pb_roe(d, nhq, ls), key="dg_pb_roe")
    else:
        gd.nguon(f"Bấm ▶ Chạy để xem 8 ngân hàng di chuyển từ Q{ds_ky[0][-1]}/{ds_ky[0][:4]} đến "
                 f"Q{ds_ky[-1][-1]}/{ds_ky[-1][:4]}, hoặc kéo thanh trượt để dừng ở một quý.")
        bd.ve(bd.pb_roe_chay(nhq, ds_ky), key="dg_pb_roe_chay")
    doc_chung = stats.theilslopes(nhq["pb"], nhq["roe_4_quy"]).slope
    gd.nguon("ROE 4 quý = tổng LNST 4 quý gần nhất / bình quân vốn chủ sở hữu. P/B = giá cuối quý / giá trị sổ sách "
             "mỗi cổ phiếu (vốn chủ sở hữu của cổ đông công ty mẹ). Đường xu hướng tính trên mọi ngân hàng–quý (Theil–Sen, "
             f"ít bị điểm cá biệt kéo lệch): ROE cao hơn 10 điểm % đi kèm P/B {'cao' if doc_chung >= 0 else 'thấp'} hơn "
             f"khoảng {so(abs(doc_chung) * 10, 2, ' lần')}.")

# ---- Bảng định giá ---------------------------------------------------------------------------------------------------
LOP = {"Rẻ so với ROE": "tot", "Đắt so với ROE": "xau", "Tương xứng": ""}
dd = d.set_index("ma_nh")
hang = "".join(
    f"<tr><td class='trai'>{gd.chip(m)}</td><td>{so(q.loc[m, 'gia_thuc_te_cuoi_quy'], 2, '')}</td>"
    f"<td>{so(q.loc[m, 'eps_4_quy'], 0, '')}</td><td>{so(q.loc[m, 'bvps'], 0, '')}</td>"
    f"<td><b>{so(q.loc[m, 'pe'], 1, '')}</b></td><td><b>{so(q.loc[m, 'pb'], 2, '')}</b></td>"
    f"<td>{so(q.loc[m, 'roe_4_quy'])}</td><td>{so(q.loc[m, 'npl'])}</td>"
    f"<td class='trai'>{gd.vien(dd.loc[m, 'danh_gia'], LOP[dd.loc[m, 'danh_gia']])}</td></tr>"
    for m in q.sort_values("pb").index)
with gd.the("bang-dg"):
    gd.tieu_the("Bảng định giá", f"{nhan_ky} · xếp theo P/B từ thấp đến cao")
    st.html("<div class='cuon'><table class='bang' style='min-width:760px'><thead><tr><th class='trai'>Ngân hàng</th>"
            "<th>Giá (nghìn đ)</th><th>EPS 4 quý (đ)</th><th>BVPS (đ)</th><th>P/E</th><th>P/B</th><th>ROE 4 quý</th>"
            "<th>Nợ xấu</th><th class='trai'>So với ROE</th></tr></thead><tbody>" + hang + "</tbody></table></div>")
    gd.nguon("EPS, BVPS tính trên số cổ phiếu cuối quý (vốn góp / mệnh giá 10.000 đ) và lợi nhuận, vốn của cổ đông công ty "
             "mẹ. Giá là giá thực tế chưa điều chỉnh, cùng thời điểm với số cổ phiếu.")

# ---- Giá sẽ là bao nhiêu nếu… -----------------------------------------------------------------------------------------
with gd.the("gia-theo-pb"):
    gd.tieu_the("Giá sẽ là bao nhiêu nếu P/B về một mức khác?",
                "Giá = P/B × giá trị sổ sách mỗi cổ phiếu (BVPS) · công cụ minh họa cách định giá theo P/B")
    a, b = st.columns([2.2, 1.4], vertical_alignment="bottom")
    MOC = {"Trung vị ngành": "trung vị 8 ngân hàng trong quý",
           "Bình quân 3 năm của chính ngân hàng": "P/B bình quân 12 quý gần nhất của từng ngân hàng",
           "Tự chọn": "một mức P/B bạn chọn cho cả 8 ngân hàng"}
    moc = a.segmented_control("Mốc P/B", list(MOC), default="Trung vị ngành", key="dg_moc",
                              label_visibility="collapsed") or "Trung vị ngành"
    tu_chon = b.slider("P/B tự chọn", 0.5, 3.0, 1.5, 0.05, key="dg_pb_tu_chon", disabled=moc != "Tự chọn",
                       format="%.2f lần")
    ky12 = ds_ky[max(0, vt - 11): vt + 1]
    if moc == "Trung vị ngành":
        pb_moc = pd.Series(q["pb"].median(), index=q.index)
    elif moc == "Bình quân 3 năm của chính ngân hàng":
        pb_moc = b4[b4["ky"].isin(ky12)].groupby("ma_nh")["pb"].mean().reindex(q.index)
    else:
        pb_moc = pd.Series(tu_chon, index=q.index)
    gt = pd.DataFrame({"ma_nh": q.index, "pb_moc": pb_moc.values, "bvps": q["bvps"].values,
                       "gia": q["gia_thuc_te_cuoi_quy"].values})
    gt["gia_moc"] = gt["pb_moc"] * gt["bvps"] / 1000
    gt["chenh_lech"] = (gt["gia_moc"] / gt["gia"] - 1) * 100
    cao_nhat = gt.loc[gt["chenh_lech"].idxmax()]
    st.html(f"<div class='nguon' style='margin:2px 0 4px 0'>Mốc: {MOC[moc]}. Với mốc này, "
            f"<b style='color:var(--muc)'>{cao_nhat['ma_nh']}</b> cách giá hiện tại xa nhất "
            f"({so(cao_nhat['chenh_lech'], 0, '%', dau=True)}).</div>")
    bd.ve(bd.loi_suat_quy(gt, cot="chenh_lech", cao=330), key="dg_gia_moc")
    gd.bang_so(gt.sort_values("chenh_lech", ascending=False).rename(columns={
        "ma_nh": "Ngân hàng", "pb_moc": "P/B mốc", "bvps": "BVPS (đ)", "gia": f"Giá {nhan_ky} (nghìn đ)",
        "gia_moc": "Giá theo mốc (nghìn đ)", "chenh_lech": "Chênh lệch"}),
               dinh_dang={"P/B mốc": "%.2f", "BVPS (đ)": "%.0f", f"Giá {nhan_ky} (nghìn đ)": "%.2f",
                          "Giá theo mốc (nghìn đ)": "%.2f", "Chênh lệch": "%+.1f%%"})
    gd.canh_bao("Đây là phép tính minh họa, không phải giá mục tiêu: P/B “đúng” của mỗi ngân hàng còn tùy chất lượng tài "
                "sản, tốc độ tăng trưởng và rủi ro – chính vì vậy P/B các ngân hàng mới khác nhau.")

# ---- Lịch sử --------------------------------------------------------------------------------------------------------
with gd.the("lich-su"):
    chi_so = st.session_state.get("dg_cs") or "pb"
    noi_bat = [m for m in cf.DS_NGAN_HANG if m in (st.session_state.get("dg_ls") or [st.session_state.get("ma", "VCB")])]
    h = b4[b4["ky"].isin(ds_ky)]
    s = h[h["ma_nh"].isin(noi_bat)].sort_values("ky")
    phu = ""
    if len(noi_bat) == 1 and len(s.dropna(subset=[chi_so])) > 1:
        s = s.dropna(subset=[chi_so])
        phu = (f"{noi_bat[0]}: {so(s[chi_so].iloc[0], 2, ' lần')} ({s['ky'].iloc[0][:4]}) → "
               f"{so(s[chi_so].iloc[-1], 2, ' lần')} ({nhan_ky if s['ky'].iloc[-1] == ky else s['ky'].iloc[-1]})")
    gd.tieu_the("Lịch sử định giá", phu or "P/B, P/E cuối mỗi quý")
    a, b = st.columns([1, 3], vertical_alignment="center")
    a.segmented_control("Chỉ số", ["pb", "pe"], default="pb", format_func={"pb": "P/B", "pe": "P/E"}.get, key="dg_cs",
                        label_visibility="collapsed")
    b.pills("Ngân hàng", cf.DS_NGAN_HANG, selection_mode="multi", default=noi_bat, key="dg_ls",
            label_visibility="collapsed")
    fig = bd.duong(h, "ky", chi_so, noi_bat, don_vi="", le=2 if chi_so == "pb" else 1)
    TRAN_PE = 30   # P/E vọt lên vài chục lần khi lợi nhuận 4 quý sụt (STB 2026) làm dẹt mọi đường khác
    vuot = h[h["pe"] > TRAN_PE] if chi_so == "pe" else h.iloc[0:0]
    if len(vuot):
        fig.update_yaxes(range=[0, TRAN_PE])
    bd.ve(fig, key="dg_duong")
    bang = h.pivot_table(index="ky", columns="ma_nh", values=chi_so)
    bang = bang[[m for m in noi_bat if m in bang]].assign(**{"Trung vị 8 NH": h.groupby("ky")[chi_so].median()})
    bang.index = [f"Q{k[-1]}/{k[:4]}" for k in bang.index]
    gd.bang_so(bang.iloc[::-1].rename_axis("Quý"), f"Xem bảng số: {cf.NHAN_CHI_SO[chi_so]}", an_chi_so=False, cao=320,
               dinh_dang={c: "%.2f" for c in bang.columns})
    gd.nguon(f"{cf.NHAN_CHI_SO[chi_so]} cuối quý · nét chấm: trung vị 8 ngân hàng"
             + ("" if not len(vuot) else " · trục dừng ở 30 lần; nằm ngoài khung: " + ", ".join(
                 f"{r.ma_nh} Q{r.ky[-1]}/{r.ky[:4]} ({so(r.pe, 0, ' lần')})" for r in vuot.itertuples())
                + " – lợi nhuận 4 quý giảm mạnh nên P/E vọt lên"))

# ---- Thị trường có trả giá theo ROE? ------------------------------------------------------------------------------------
quy_kd = dg[dg["cap_do"] == "quy"]
tong = dg[dg["cap_do"].isin(["toan_bo", "loai_bien_dong_chung", "cap_ngan_hang"])].set_index("cap_do")
nhom = b4[b4["ky"].isin(ds_ky)].groupby("loai_hinh_so_huu")[["pb", "roe_4_quy"]].mean()
qd, tn = cf.NHOM_QUOC_DOANH, cf.NHOM_TU_NHAN


gop, nh_tb = tong.loc["loai_bien_dong_chung"], tong.loc["cap_ngan_hang"]
so_quy_ro = int((quy_kd["spearman_p"] < 0.05).sum())
if gop["spearman_p"] >= 0.05:
    tra_loi, giai_thich = "Không.", "ROE cao hơn không đi kèm P/B cao hơn."
elif gop["spearman_rho"] < 0.4:
    tra_loi, giai_thich = "Chỉ một phần.", "ROE cao hơn chỉ nhích P/B lên chút ít; thứ thị trường trả thêm là nhóm sở hữu."
else:
    tra_loi, giai_thich = "Có.", "Ngân hàng ROE cao hơn thường có P/B cao hơn."

pb_qd, pb_tn = nhom.loc[qd, "pb"], nhom.loc[tn, "pb"]
cot_pb = "".join(
    f"<div style='display:flex;align-items:center;gap:8px;font-size:.8rem'><span style='width:84px;white-space:nowrap;color:var(--muc2)'>{t}</span>"
    f"<div style='flex:1;height:8px;border-radius:4px;background:var(--mat2)'><div style='width:{v / max(pb_qd, pb_tn) * 100:.0f}%;"
    f"height:100%;border-radius:4px;background:{cf.MAU_NHOM[n]}'></div></div>"
    f"<b class='num' style='width:44px;text-align:right'>{so(v, 2, '')}</b></div>"
    for n, t, v in [(qd, qd, pb_qd), (tn, tn, pb_tn)])
dong = [
    (f"{so_quy_ro}/{len(quy_kd)}", "quý thấy ROE và P/B đi cùng nhau rõ ràng", ""),
    (f"ρ {so(gop['spearman_rho'], 2, '')}", "gộp mọi quý: có liên hệ nhưng rất yếu (thang 0–1)", ""),
    ("P/B", f"Cùng ROE ≈ {so((nhom.loc[qd, 'roe_4_quy'] + nhom.loc[tn, 'roe_4_quy']) / 2, 0)}, quốc doanh vẫn được "
            "định giá cao hơn hẳn", cot_pb),
]

with gd.the("roe-gia"):
    gd.tieu_the("Thị trường có trả giá theo ROE không?")
    st.html(
        "<div style='display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,300px),1fr));gap:12px 36px;"
        "align-items:center'>"
        f"<div><div style='font-family:Merriweather,Georgia,serif;font-size:1.9rem;font-weight:700;color:var(--nhan-chu);"
        f"line-height:1.2'>{tra_loi}</div><div style='font-size:.95rem;color:var(--muc2);margin-top:6px;line-height:1.5'>"
        f"{giai_thich}</div></div><div>"
        + "".join(f"<div style='display:grid;grid-template-columns:92px 1fr;gap:14px;align-items:center;padding:11px 0;"
                  f"{'' if i == 0 else 'border-top:1px solid var(--ke)'}'><b class='num' style='font-size:1.25rem'>{s}</b>"
                  f"<div style='display:flex;flex-direction:column;gap:6px'><span style='font-size:.88rem;color:var(--muc2)'>"
                  f"{t}</span>{x}</div></div>" for i, (s, t, x) in enumerate(dong))
        + "</div></div>")
    gd.nguon(f"Tương quan hạng Spearman giữa P/B và ROE 4 quý, {ds_ky[0][:4]}–{ds_ky[-1][:4]} · bình quân cả giai đoạn "
             f"từng ngân hàng: ρ = {so(nh_tb['spearman_rho'], 2, '')}, "
             f"{'có' if nh_tb['spearman_p'] < 0.05 else 'không có'} ý nghĩa ·P/B bình quân theo nhóm · "
             "chỉ để tham khảo, không phải khuyến nghị đầu tư")

gd.chan_trang()
