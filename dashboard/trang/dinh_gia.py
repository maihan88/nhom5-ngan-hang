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


def _rho(ten):
    r = tong.loc[ten]
    return f"ρ = {so(r['spearman_rho'], 2, '')} ({'có ý nghĩa' if r['spearman_p'] < 0.05 else 'không có ý nghĩa'}, " \
           f"p = {so(r['spearman_p'], 3, '')})"


with gd.the("roe-gia"):
    gd.tieu_the("Thị trường có trả giá theo ROE không?",
                "Chỉ một phần: P/B đi cùng ROE rất yếu, khoảng cách lớn nhất đến từ nhóm sở hữu")
    o = [
        ("Trong từng quý (8 ngân hàng)",
         f"{int((quy_kd['spearman_p'] < 0.05).sum())}/{len(quy_kd)} quý có tương quan rõ giữa ROE và P/B; "
         f"hệ số trung vị ρ = {so(quy_kd['spearman_rho'].median(), 2, '')}."),
        ("Gộp mọi quý, bỏ biến động chung của thị trường",
         f"{_rho('loai_bien_dong_chung')} – cùng một quý, ngân hàng ROE cao hơn chỉ nhỉnh hơn chút ít về P/B."),
        ("Bình quân cả giai đoạn từng ngân hàng", f"{_rho('cap_ngan_hang')} – không có quan hệ."),
        ("Quốc doanh và tư nhân",
         f"P/B bình quân {qd.lower()} {so(nhom.loc[qd, 'pb'], 2, ' lần')}, {tn.lower()} {so(nhom.loc[tn, 'pb'], 2, ' lần')} "
         f"trong khi ROE 4 quý tương đương ({so(nhom.loc[qd, 'roe_4_quy'], 1)} và {so(nhom.loc[tn, 'roe_4_quy'], 1)}) – "
         "thị trường trả thêm cho quy mô, vị thế và sự hậu thuẫn của Nhà nước."),
    ]
    st.html("<div style='display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:10px;margin-top:4px'>"
            + "".join(f"<div style='padding:12px 14px;border-radius:10px;background:var(--mat2)'><b style='font-size:.9rem'>"
                      f"{e(t)}</b><div style='font-size:.85rem;color:var(--muc2);margin-top:4px;line-height:1.5'>{mt}</div></div>"
                      for t, mt in o) + "</div>")
    gd.canh_bao("P/E, P/B dùng báo cáo tài chính của chính quý đó, công bố khoảng một tháng sau khi quý kết thúc, nên không "
                "phải con số nhà đầu tư thấy được ngay ngày cuối quý. Chỉ để tham khảo, không phải khuyến nghị đầu tư.")

gd.chan_trang()
