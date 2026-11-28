"""
bieu_do.py – Biểu đồ Plotly cho dashboard.

Quy tắc chung:
  • Màu chỉ dành cho đối tượng đang được nói tới (màu ngân hàng theo src/config.py của Nghi);
    phần còn lại xám làm nền để so sánh.
  • Nhãn ghi thẳng ở cuối đường thay cho hộp chú giải; đơn vị nằm trên vạch trục.
  • Lưới ngang mảnh, không lưới dọc, không tiêu đề trong hình (tiêu đề nằm trên thẻ chứa hình).
  • Mọi màu lấy qua M() / gd.mau_nh() để đổi theo giao diện sáng/tối.
  • Số kiểu Việt (dấu phẩy thập phân).
"""
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from src import config as cf
from web import giao_dien as gd
from web.giao_dien import CHU, so


def M():
    """Bảng màu theo giao diện sáng/tối hiện tại."""
    return gd.mau()


def nen(fig, cao=360, hover="x unified", chu_giai=False, phai=12, tren=None):
    fig.update_layout(
        height=cao, margin=dict(l=4, r=phai, t=tren if tren is not None else (34 if chu_giai else 10), b=4),
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", separators=",.",
        font=dict(family=CHU, size=12.5, color=M()["muc2"]), hovermode=hover, showlegend=chu_giai,
        legend=dict(orientation="h", yanchor="bottom", y=1.0, x=0, title=None, font=dict(size=12, color=M()["muc2"])),
        hoverlabel=dict(bgcolor=M()["mat"], bordercolor=M()["ke"], font=dict(family=CHU, size=12.5, color=M()["muc"])),
        barcornerradius=2,
    )
    fig.update_xaxes(showgrid=False, showline=True, linecolor=M()["ke2"], linewidth=1, ticks="outside",
                     tickcolor=M()["ke"], ticklen=4, automargin=True, title=None, tickfont=dict(color=M()["muc2"]))
    fig.update_yaxes(gridcolor=M()["luoi"], zeroline=False, showline=False, ticks="", automargin=True, title=None,
                     tickfont=dict(color=M()["muc2"]))
    return fig


def ve(fig, key=None):
    st.plotly_chart(fig, theme=None, width="stretch", key=key, config={"displayModeBar": False})


def _nhan_cuoi(fig, nhan, x, khoang):
    """Nhãn cuối đường, tự giãn để không đè nhau. nhan = list (y, chữ, đậm?)."""
    nhan = sorted(nhan, key=lambda t: -t[0])
    y_dat = []
    for y, *_ in nhan:
        y_dat.append(min(y, y_dat[-1] - khoang) if y_dat else y)
    for (y, chu, dam), yd in zip(nhan, y_dat):
        fig.add_annotation(x=x, y=yd, text=f"<b>{chu}</b>" if dam else chu, showarrow=False, xanchor="left",
                           xshift=8, font=dict(size=12, color=M()["muc"] if dam else M()["nhat"]))


# ============================================================================
# Đường theo thời gian
# ============================================================================
def duong(df, x, y, noi_bat, don_vi="%", trung_vi=True, cao=380, le=2, nhan_tat_ca=False, dau=False):
    """Mỗi ngân hàng một đường; ngân hàng trong noi_bat có màu + nhãn cuối, còn lại xám.
    df dạng dài với cột ma_nh, x, y."""
    fig = go.Figure()
    thu_tu = sorted(df[x].unique())
    for ma in cf.DS_NGAN_HANG:
        if ma in noi_bat:
            continue
        s = df[df["ma_nh"] == ma].sort_values(x)
        fig.add_trace(go.Scatter(x=s[x], y=s[y], mode="lines", line=dict(color=M()["nen_xam"], width=1.2), name=ma,
                                 hovertemplate=f"{ma}: %{{y:,.{le}f}}{don_vi}<extra></extra>"))
    if trung_vi:
        tv = df.groupby(x)[y].median().reindex(thu_tu)
        fig.add_trace(go.Scatter(x=tv.index, y=tv.values, mode="lines", name="Trung vị 8 NH",
                                 line=dict(color=M()["muc2"], width=1.3, dash="dot"),
                                 hovertemplate=f"Trung vị: %{{y:,.{le}f}}{don_vi}<extra></extra>"))
    nhan = []
    for ma in noi_bat:
        s = df[df["ma_nh"] == ma].sort_values(x).dropna(subset=[y])
        if s.empty:
            continue
        fig.add_trace(go.Scatter(x=s[x], y=s[y], mode="lines", name=ma, line=dict(color=gd.mau_nh(ma), width=2.6),
                                 hovertemplate=f"<b>{ma}</b>: %{{y:,.{le}f}}{don_vi}<extra></extra>"))
        fig.add_trace(go.Scatter(x=[s[x].iloc[-1]], y=[s[y].iloc[-1]], mode="markers", hoverinfo="skip",
                                 marker=dict(size=8, color=gd.mau_nh(ma), line=dict(color=M()["mat"], width=2))))
        nhan.append((s[y].iloc[-1], f"{ma} {so(s[y].iloc[-1], le, don_vi, dau=dau)}", True))
    if nhan_tat_ca:
        for ma in [m for m in cf.DS_NGAN_HANG if m not in noi_bat]:
            s = df[df["ma_nh"] == ma].sort_values(x).dropna(subset=[y])
            if len(s):
                nhan.append((s[y].iloc[-1], ma, False))
    pham_vi = df[y].max() - df[y].min()
    _nhan_cuoi(fig, nhan, df[x].max() if not isinstance(df[x].iloc[0], str) else thu_tu[-1], pham_vi * 0.055)
    nen(fig, cao, phai=96)
    fig.update_yaxes(ticksuffix=don_vi if don_vi.strip() == "%" else "")
    if pd.api.types.is_datetime64_any_dtype(df[x]):
        fig.update_xaxes(tickformat="%m/%Y", hoverformat="%d/%m/%Y", range=[df[x].min(), df[x].max()])
    elif isinstance(thu_tu[0], str) and len(thu_tu) > 8:
        q1 = [k for k in thu_tu if str(k).endswith("Q1")]
        fig.update_xaxes(tickvals=q1, ticktext=[k[:4] for k in q1], tickangle=0)
    return fig


def bump(xh, noi_bat, cao=400):
    """Thứ hạng qua các năm (1 ở trên). Ngân hàng nổi bật có màu, số hạng trong chấm; còn lại xám."""
    fig = go.Figure()
    nam_cuoi = xh["nam"].max()
    for ma in sorted(cf.DS_NGAN_HANG, key=lambda m: m in noi_bat):
        s = xh[xh["ma_nh"] == ma].sort_values("nam")
        if s.empty:
            continue
        sang = ma in noi_bat
        mau = gd.mau_nh(ma) if sang else M()["nen_xam"]
        fig.add_trace(go.Scatter(
            x=s["nam"], y=s["hang"], mode="lines+markers+text" if sang else "lines+markers", name=ma,
            line=dict(color=mau, width=3 if sang else 1.4),
            marker=dict(size=22 if sang else 7, color=mau, line=dict(color=M()["mat"], width=2)),
            text=s["hang"], textfont=dict(color=M()["giay"] if gd.loai_giao_dien() == "dark" else "#FFFFFF", size=11, family=CHU),
            customdata=s["gia_tri"],
            hovertemplate=f"<b>{ma}</b> %{{x}}: hạng %{{y}} · %{{customdata:,.2f}}%<extra></extra>"))
        cuoi = s[s["nam"] == nam_cuoi]
        if len(cuoi):
            fig.add_annotation(x=nam_cuoi, y=int(cuoi["hang"].iloc[0]), text=f"<b>{ma}</b>" if sang else ma,
                               showarrow=False, xanchor="left", xshift=18 if sang else 10,
                               font=dict(size=12.5, color=M()["muc"] if sang else M()["nhat"]))
    n = xh["ma_nh"].nunique()
    nen(fig, cao, hover="closest", phai=60)
    fig.update_yaxes(autorange=False, range=[n + 0.6, 0.25], tickvals=list(range(1, n + 1)), showgrid=False,
                     ticktext=[f"#{i}" for i in range(1, n + 1)])
    fig.update_xaxes(dtick=1, showline=False, ticks="")
    return fig


def dai_nganh(b4, ma, chi_so, ds_ky, ky_chon=None, cao=170, don_vi="%"):
    """Hình nhỏ: dải xám = khoảng 8 ngân hàng (thấp nhất–cao nhất), chấm = trung vị, đường màu = ngân hàng chọn."""
    p = b4.pivot_table(index="ky", columns="ma_nh", values=chi_so).reindex(ds_ky)
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=ds_ky, y=p.max(axis=1), mode="lines", line=dict(width=0), hoverinfo="skip"))
    fig.add_trace(go.Scatter(x=ds_ky, y=p.min(axis=1), mode="lines", line=dict(width=0), fill="tonexty",
                             fillcolor=M()["vung"], hoverinfo="skip"))
    fig.add_trace(go.Scatter(x=ds_ky, y=p.median(axis=1), mode="lines", line=dict(color=M()["nhat"], width=1, dash="dot"),
                             hovertemplate=f"Trung vị: %{{y:,.2f}}{don_vi}<extra></extra>"))
    fig.add_trace(go.Scatter(x=ds_ky, y=p[ma], mode="lines", line=dict(color=gd.mau_nh(ma), width=2.2),
                             hovertemplate=f"<b>{ma}</b> %{{x}}: %{{y:,.2f}}{don_vi}<extra></extra>"))
    k = ky_chon or ds_ky[-1]
    fig.add_trace(go.Scatter(x=[k], y=[p.loc[k, ma]], mode="markers", hoverinfo="skip",
                             marker=dict(size=7, color=gd.mau_nh(ma), line=dict(color=M()["mat"], width=1.5))))
    nen(fig, cao, hover="closest")
    q1 = [x for x in ds_ky if x.endswith("Q1")]
    fig.update_xaxes(tickvals=q1, ticktext=[x[:4] for x in q1], tickfont=dict(size=11))
    fig.update_yaxes(ticksuffix="%" if don_vi == "%" else "", tickfont=dict(size=11), nticks=4)
    return fig


def gia_su_kien(gia, sk, ma, cao=360):
    """Giá điều chỉnh của 1 ngân hàng + chấm đánh dấu ngày có tin doanh nghiệp (rê chuột đọc tiêu đề)."""
    g = gia[gia["ma_nh"] == ma].sort_values("ngay")
    s = sk[sk["ma_nh"] == ma].copy()
    s["ngay_phien"] = s["ngay_cong_bo"].dt.normalize()
    s = pd.merge_asof(s.sort_values("ngay_phien"), g[["ngay", "gia_dong_cua_dieu_chinh"]].rename(columns={"ngay": "ngay_phien"}),
                      on="ngay_phien", direction="backward").dropna(subset=["gia_dong_cua_dieu_chinh"])
    s["tieu"] = s["mo_ta_ngan"].fillna("").str.slice(0, 110)
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=g["ngay"], y=g["gia_dong_cua_dieu_chinh"], mode="lines",
                             line=dict(color=gd.mau_nh(ma), width=1.8),
                             hovertemplate="%{x|%d/%m/%Y}: %{y:,.2f} nghìn đ<extra></extra>"))
    fig.add_trace(go.Scatter(x=s["ngay_phien"], y=s["gia_dong_cua_dieu_chinh"], mode="markers",
                             marker=dict(size=9, color=M()["muc"], symbol="circle", line=dict(color=M()["mat"], width=2)),
                             customdata=np.c_[s["loai_su_kien_nhan"], s["tieu"]],
                             hovertemplate="<b>%{customdata[0]}</b> · %{x|%d/%m/%Y}<br>%{customdata[1]}<extra></extra>"))
    nen(fig, cao, hover="closest")
    fig.update_xaxes(tickformat="%m/%Y")
    return fig


def loi_suat_quy(q, cot="ty_suat_sinh_loi_quy", cao=320):
    """Cột ngang: lợi suất cổ phiếu trong quý của từng ngân hàng, xanh khi tăng / đỏ khi giảm."""
    d = q.sort_values(cot)
    fig = go.Figure(go.Bar(
        x=d[cot], y=d["ma_nh"], orientation="h", marker_color=np.where(d[cot] >= 0, M()["tang"], M()["giam"]),
        text=[so(v, 1, "%", dau=True) for v in d[cot]], textposition="outside", cliponaxis=False,
        textfont=dict(size=12, color=M()["muc2"]), customdata=d["ma_nh"].map(cf.TEN_DAY_DU),
        hovertemplate="%{customdata}: %{x:+,.2f}%<extra></extra>"))
    fig.add_vline(x=0, line=dict(color=M()["ke2"], width=1))
    nen(fig, cao, hover="closest", phai=40)
    lo, hi = min(0, d[cot].min()), max(0, d[cot].max())
    dem = (hi - lo) * 0.22   # chừa chỗ cho nhãn số ở hai đầu
    fig.update_xaxes(ticksuffix="%", showgrid=True, gridcolor=M()["luoi"], showline=False, ticks="", zeroline=False,
                     range=[lo - (2 * dem if lo < 0 else 0), hi + dem])
    fig.update_yaxes(showgrid=False, tickfont=dict(size=12.5, color=M()["muc"]))
    fig.update_layout(bargap=0.35)
    return fig


# ============================================================================
# So sánh nhóm, tương quan
# ============================================================================
def tuong_quan(tq, cao=280):
    """Chấm hệ số tương quan Spearman trên thang −1..1, dải xám = liên hệ yếu (|ρ| < 0,3)."""
    d = tq.sort_values("spearman_rho")
    fig = go.Figure()
    fig.add_vrect(x0=-0.3, x1=0.3, fillcolor=M()["vung"], line_width=0, layer="below")
    fig.add_vline(x=0, line=dict(color=M()["muc2"], width=1))
    from web.mo_hinh import TEN_BIEN
    fig.add_trace(go.Scatter(x=d["spearman_rho"], y=d["chi_so"].map(TEN_BIEN), mode="markers+text",
                             marker=dict(size=12, color=M()["muc"], line=dict(color=M()["mat"], width=2)),
                             text=[so(v, 2, "", dau=True) for v in d["spearman_rho"]], textposition="middle right",
                             textfont=dict(size=11.5, color=M()["muc2"]),
                             hovertemplate="%{y}: %{x:+,.2f}<extra></extra>"))
    for x, chu, neo in [(-1, "← ngược chiều", "left"), (0, "vùng xám: gần như không liên hệ", "center"), (1, "cùng chiều →", "right")]:
        fig.add_annotation(x=x, y=1.0, yref="paper", yanchor="bottom", xanchor=neo, text=chu, showarrow=False,
                           font=dict(size=11, color=M()["nhat"]))
    nen(fig, cao, hover="closest", tren=28)
    fig.update_xaxes(range=[-1, 1], dtick=0.5, showline=False, ticks="", showgrid=True, gridcolor=M()["luoi"])
    fig.update_yaxes(showgrid=False)
    return fig


# ============================================================================
# Dự báo
# ============================================================================
def xac_suat(df, cao=330):
    """Que kẹo: từ mốc 50% đến xác suất dự báo của từng ngân hàng (đậm: nghiêng về tăng)."""
    d = df.sort_values("xac_suat")
    fig = go.Figure()
    for r in d.itertuples():
        tang = r.xac_suat >= 0.5
        fig.add_trace(go.Scatter(x=[0.5, r.xac_suat], y=[r.ma_nh, r.ma_nh], mode="lines", hoverinfo="skip",
                                 line=dict(color=M()["muc"] if tang else M()["nen_xam"], width=2.5)))
        fig.add_trace(go.Scatter(x=[r.xac_suat], y=[r.ma_nh], mode="markers+text", text=[f"{r.xac_suat:.0%}"],
                                 textposition="middle right" if tang else "middle left",
                                 textfont=dict(size=12, color=M()["muc"] if tang else M()["nhat"]),
                                 marker=dict(size=13, color=gd.mau_nh(r.ma_nh), line=dict(color=M()["mat"], width=2)),
                                 hovertemplate=f"{cf.TEN_DAY_DU[r.ma_nh]}: {r.xac_suat:.0%}<extra></extra>"))
    fig.add_vline(x=0.5, line=dict(color=M()["muc2"], width=1))
    fig.add_annotation(x=0.5, y=1.0, yref="paper", yanchor="bottom", text="50% – không nghiêng bên nào", showarrow=False,
                       font=dict(size=11, color=M()["nhat"]))
    nen(fig, cao, hover="closest", tren=28)
    fig.update_xaxes(range=[0.2, 0.8], tickformat=".0%", showgrid=True, gridcolor=M()["luoi"], showline=False, ticks="")
    fig.update_yaxes(showgrid=False)
    return fig


def dong_gop(dg, cao=300):
    d = dg[(dg["dong_gop"].abs() > 1e-9) | dg["bien"].isin(["roa", "roe", "nim", "npl", "car", "ldr"])].sort_values("dong_gop")
    fig = go.Figure(go.Bar(
        x=d["dong_gop"], y=d["ten"], orientation="h",
        marker_color=np.where(d["dong_gop"] > 0, M()["tang"], M()["giam"]),   # cùng nghĩa tăng/giảm giá như cả web
        customdata=d["gia_tri"], hovertemplate="%{y} = %{customdata:,.2f} · tác động %{x:+,.2f}<extra></extra>"))
    fig.add_vline(x=0, line=dict(color=M()["muc2"], width=1))
    lim = max(0.3, d["dong_gop"].abs().max() * 1.15)
    fig.add_annotation(x=-lim, y=1.0, yref="paper", yanchor="bottom", xanchor="left", text="← về “không tăng”",
                       showarrow=False, font=dict(size=11, color=M()["nhat"]))
    fig.add_annotation(x=lim, y=1.0, yref="paper", yanchor="bottom", xanchor="right", text="về “tăng” →",
                       showarrow=False, font=dict(size=11, color=M()["nhat"]))
    nen(fig, cao, hover="closest", tren=28)
    fig.update_xaxes(range=[-lim, lim], showgrid=True, gridcolor=M()["luoi"], showline=False, ticks="")
    fig.update_yaxes(showgrid=False)
    return fig


def lich_su_tin_hieu(ls, ma, nam_test, nhan, cao=280):
    fig = go.Figure()
    test = [k for k in ls["ky"] if int(k[:4]) == nam_test]
    if test:
        fig.add_vrect(x0=test[0], x1=test[-1], fillcolor=M()["vung"], line_width=0, layer="below")
        fig.add_annotation(x=test[0], y=1.0, yref="paper", yanchor="bottom", xanchor="left", showarrow=False,
                           text=f"năm kiểm chứng {nam_test}", font=dict(size=11, color=M()["nhat"]))
    fig.add_hline(y=0.5, line=dict(color=M()["muc2"], width=1))
    fig.add_trace(go.Scatter(x=ls["ky"], y=ls["p"], mode="lines", line=dict(color=gd.mau_nh(ma), width=2),
                             hovertemplate="%{x}: %{y:.0%}<extra></extra>"))
    co = ls.dropna(subset=[nhan])
    dung = (co["p"] >= 0.5) == (co[nhan] == 1)
    fig.add_trace(go.Scatter(x=co["ky"], y=co["p"], mode="markers",
                             marker=dict(size=9, symbol=np.where(dung, "circle", "x-thin-open"),
                                         color=np.where(dung, M()["tang"], M()["giam"]),
                                         line=dict(color=np.where(dung, M()["mat"], M()["giam"]), width=2)),
                             customdata=np.c_[np.where(co[nhan] == 1, "tăng", "không tăng"), co["ty_suat_sinh_loi_quy_sau"]],
                             hovertemplate="%{x}: dự báo %{y:.0%} · thực tế %{customdata[0]} (%{customdata[1]:+,.1f}%)<extra></extra>"))
    nen(fig, cao, hover="closest", tren=26)
    q1 = [k for k in ls["ky"] if k.endswith("Q1")]
    fig.update_xaxes(tickvals=q1, ticktext=[k[:4] for k in q1])
    fig.update_yaxes(range=[0, 1], tickformat=".0%", dtick=0.25)
    return fig


def so_sanh_mo_hinh(dg, cao=230):
    """Tỷ lệ đoán đúng của từng phiên bản; vạch dọc 50% = đoán bừa."""
    d = dg.iloc[::-1]
    # Tên dài xuống dòng ở dấu "+" để khung hẹp (2 cột) không cắt chữ
    ten = [t.replace(" + ", " +<br>") if len(t) > 18 else t for t in d["ten"]]
    fig = go.Figure()
    fig.add_vline(x=50, line=dict(color=M()["muc2"], width=1, dash="dot"))
    fig.add_trace(go.Bar(x=d["Accuracy"] * 100, y=ten, orientation="h", marker_color=M()["nhan"],
                         text=[so(v * 100, 0) for v in d["Accuracy"]], textposition="outside", cliponaxis=False,
                         hovertemplate="%{y}: đúng %{x:,.1f}%<extra></extra>"))
    nen(fig, cao, hover="closest", phai=36)
    fig.update_xaxes(range=[0, 80], dtick=50, ticksuffix="%", tickangle=0, showgrid=True, gridcolor=M()["luoi"],
                     showline=False, ticks="")
    fig.update_yaxes(showgrid=False)
    return fig


# ============================================================================
# Phân nhóm
# ============================================================================
def ban_do(pn, noi_bat=None, cao=480):
    d = pn["du_lieu"]
    fig = go.Figure()
    for nhom in sorted(d["nhom"].unique()):
        s = d[d["nhom"] == nhom]
        fig.add_trace(go.Scatter(x=s["PC1"], y=s["PC2"], mode="markers", name=f"Nhóm {nhom}: {s['ten_nhom'].iloc[0]}",
                                 marker=dict(size=9, color=gd.mau_nhom(nhom), opacity=0.55, line=dict(color=M()["mat"], width=1)),
                                 customdata=np.c_[s["ma_nh"], s["ky"]],
                                 hovertemplate="%{customdata[0]} %{customdata[1]}<extra></extra>"))
    tam = d.groupby("ma_nh")[["PC1", "PC2"]].mean().sort_values("PC2", ascending=False)
    khoang_y = (d["PC2"].max() - d["PC2"].min()) * 0.05
    khoang_x = (d["PC1"].max() - d["PC1"].min()) * 0.08
    da_dat = []
    for ma, r in tam.iterrows():          # đẩy nhãn xuống nếu trùng chỗ nhãn đã đặt
        y = r["PC2"]
        while any(abs(r["PC1"] - x0) < khoang_x and abs(y - y0) < khoang_y for x0, y0 in da_dat):
            y -= khoang_y * 0.6
        da_dat.append((r["PC1"], y))
        tam.loc[ma, "PC2"] = y
    for ma, r in tam.iterrows():
        fig.add_annotation(x=r["PC1"], y=r["PC2"], text=f"<b>{ma}</b>", showarrow=False,
                           font=dict(size=12.5, color=M()["muc"]), bgcolor=M()["mat"], borderpad=2)
    if noi_bat:
        s = d[d["ma_nh"] == noi_bat].sort_values("ky_so")
        fig.add_trace(go.Scatter(x=s["PC1"], y=s["PC2"], mode="lines+markers", name=f"Hành trình {noi_bat}",
                                 line=dict(color=gd.mau_nh(noi_bat), width=1.6),
                                 marker=dict(size=6, color=gd.mau_nh(noi_bat)), text=s["ky"],
                                 hovertemplate="%{text}<extra>" + noi_bat + "</extra>"))
    nen(fig, cao, hover="closest", chu_giai=True)
    # Tọa độ PCA không có đơn vị dễ hiểu – chỉ giữ vị trí tương đối, ẩn số trên trục
    fig.update_xaxes(showgrid=True, gridcolor=M()["luoi"], showline=False, ticks="", zeroline=False, showticklabels=False)
    fig.update_yaxes(showticklabels=False)
    return fig


def luoi_nhom(d, ds_ky, cao=290):
    b = d.pivot(index="ma_nh", columns="ky", values="nhom").reindex(index=cf.DS_NGAN_HANG, columns=ds_ky)
    nhom = sorted(d["nhom"].unique())
    z = b.apply(lambda c: c.map({n: i for i, n in enumerate(nhom)}))
    fig = go.Figure(go.Heatmap(
        z=z.values, x=ds_ky, y=b.index, text=b.values, zmin=0, zmax=max(1, len(nhom) - 1), showscale=False,
        colorscale=[[i / max(1, len(nhom) - 1), gd.mau_nhom(n)] for i, n in enumerate(nhom)], xgap=2, ygap=2,
        hovertemplate="%{y} %{x}: nhóm %{text}<extra></extra>"))
    nen(fig, cao, hover="closest")
    q1 = [k for k in ds_ky if k.endswith("Q1")]
    fig.update_xaxes(tickvals=q1, ticktext=[k[:4] for k in q1], showline=False, ticks="")
    fig.update_yaxes(autorange="reversed", showgrid=False)
    return fig


def lech_nhom(z, cao=260):
    from web.mo_hinh import TEN_BIEN
    fig = go.Figure()
    for nhom, r in z.iterrows():
        fig.add_trace(go.Bar(y=[TEN_BIEN[b] for b in r.index], x=r.values, orientation="h", name=f"Nhóm {nhom}",
                             marker_color=gd.mau_nhom(nhom), hovertemplate="%{y}: %{x:+,.2f} độ lệch chuẩn<extra>Nhóm " + nhom + "</extra>"))
    fig.add_vline(x=0, line=dict(color=M()["muc2"], width=1))
    nen(fig, cao, hover="closest", chu_giai=True)
    fig.update_layout(barmode="group", bargap=0.35, bargroupgap=0.1)
    fig.update_xaxes(showgrid=True, gridcolor=M()["luoi"], showline=False, ticks="")
    fig.update_yaxes(autorange="reversed", showgrid=False)
    return fig


def duong_nho(x, y, ten_y, cao=200, mau=None):
    fig = go.Figure(go.Scatter(x=x, y=y, mode="lines+markers", line=dict(color=mau or M()["muc"], width=2),
                               marker=dict(size=7), hovertemplate="%{x} nhóm: %{y:,.2f}<extra></extra>"))
    nen(fig, cao, hover="closest")
    fig.update_xaxes(dtick=1)
    fig.add_annotation(x=0, y=1.0, xref="paper", yref="paper", yanchor="bottom", xanchor="left", text=ten_y,
                       showarrow=False, font=dict(size=11.5, color=M()["muc2"]))
    return fig


# ============================================================================
# Định giá, tăng trưởng
# ============================================================================
def _bon_o(fig, x_tv, y_tv, nhan):
    """Vạch trung vị chia 4 ô + nhãn ở 4 góc. nhan = (trên-trái, trên-phải, dưới-trái, dưới-phải)."""
    fig.add_vline(x=x_tv, line=dict(color=M()["ke2"], width=1, dash="dot"))
    fig.add_hline(y=y_tv, line=dict(color=M()["ke2"], width=1, dash="dot"))
    for (xa, ya, xan, yan), chu in zip([(0, 1, "left", "top"), (1, 1, "right", "top"),
                                        (0, 0, "left", "bottom"), (1, 0, "right", "bottom")], nhan):
        if chu:
            fig.add_annotation(x=xa, y=ya, xref="paper", yref="paper", xanchor=xan, yanchor=yan, text=chu,
                               showarrow=False, font=dict(size=11.5, color=M()["nhat"]))


def _vi_tri_nhan(x, y):
    """Nhãn trên chấm; chấm nào sát chấm khác (đã đặt nhãn trên) thì đưa nhãn xuống dưới để khỏi đè nhau."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    kx, ky = (np.nanmax(x) - np.nanmin(x)) or 1, (np.nanmax(y) - np.nanmin(y)) or 1
    vt, da_dat = [], []
    for i in np.argsort(-y):
        sat = any(abs(x[i] - x[j]) < kx * 0.07 and abs(y[i] - y[j]) < ky * 0.09 for j in da_dat)
        vt.append((i, "bottom center" if sat else "top center"))
        if not sat:
            da_dat.append(i)
    return [p for _, p in sorted(vt)]


def pb_roe(d, tat_ca, lich_su=None, cao=460):
    """P/B (dọc) theo ROE 4 quý (ngang) của 8 ngân hàng trong một quý, chia 4 ô theo trung vị của quý.
    Nền: mọi ngân hàng–quý khác (chấm xám) và đường xu hướng chung Theil–Sen tính trên toàn bộ – với 8 điểm/quý,
    độ dốc từng quý đổi dấu liên tục nên không vẽ. d: các dòng cap_do='ngan_hang_quy' của 1 quý; tat_ca: mọi quý;
    lich_su: các quý của 1 ngân hàng để vẽ đường đi."""
    from scipy import stats
    fig = go.Figure()
    nen_xam = tat_ca.drop(d.index, errors="ignore")
    fig.add_trace(go.Scatter(x=nen_xam["roe_4_quy"], y=nen_xam["pb"], mode="markers", hoverinfo="skip",
                             marker=dict(size=6, color=M()["nen_xam"], opacity=0.45)))
    s = stats.theilslopes(tat_ca["pb"], tat_ca["roe_4_quy"])
    xx = np.linspace(tat_ca["roe_4_quy"].min(), tat_ca["roe_4_quy"].max(), 2)
    fig.add_trace(go.Scatter(x=xx, y=s.intercept + s.slope * xx, mode="lines", hoverinfo="skip",
                             line=dict(color=M()["nhat"], width=1.4, dash="dash")))
    if lich_su is not None and len(lich_su) > 1:
        ma = lich_su["ma_nh"].iloc[0]
        s = lich_su.sort_values(["nam", "quy"])
        fig.add_trace(go.Scatter(x=s["roe_4_quy"], y=s["pb"], mode="lines+markers", hoverinfo="text",
                                 text=[f"{ma} Q{q[-1]}/{n}: ROE {so(r)} · P/B {so(p, 2, '')}"
                                       for n, q, r, p in zip(s["nam"], s["quy"], s["roe_4_quy"], s["pb"])],
                                 line=dict(color=gd.mau_nh(ma), width=1.2), opacity=0.55,
                                 marker=dict(size=5, color=gd.mau_nh(ma))))
    fig.add_trace(go.Scatter(
        x=d["roe_4_quy"], y=d["pb"], mode="markers+text", text=d["ma_nh"],
        textposition=_vi_tri_nhan(d["roe_4_quy"], d["pb"]), textfont=dict(size=12.5, color=M()["muc"]),
        marker=dict(size=15, color=[gd.mau_nh(m) for m in d["ma_nh"]], line=dict(color=M()["mat"], width=2)),
        customdata=np.c_[d["ma_nh"].map(cf.TEN_DAY_DU), d["pe"], d["danh_gia"]],
        hovertemplate="<b>%{customdata[0]}</b><br>ROE 4 quý %{x:,.2f}% · P/B %{y:,.2f} · P/E %{customdata[1]:,.1f}"
                      "<br>%{customdata[2]}<extra></extra>"))
    _bon_o(fig, d["roe_trung_vi"].iloc[0], d["pb_trung_vi"].iloc[0],
           ("Đắt so với ROE", "ROE cao · P/B cao", "ROE thấp · P/B thấp", "Rẻ so với ROE"))
    nen(fig, cao, hover="closest")
    _truc(fig, tat_ca["roe_4_quy"], tat_ca["pb"], "ROE 4 quý gần nhất (%)", "P/B (lần)")
    fig.update_xaxes(ticksuffix="%", showgrid=True, gridcolor=M()["luoi"])
    fig.update_yaxes(tickformat=",.1f")
    return fig


def _truc(fig, x, y, ten_x, ten_y):
    """Chừa lề quanh các chấm (trên rộng hơn để đặt nhãn 4 góc) và ghi tên trục."""
    kx, ky = (x.max() - x.min()) or 1, (y.max() - y.min()) or 1
    fig.update_xaxes(range=[x.min() - kx * 0.08, x.max() + kx * 0.08],
                     title=dict(text=ten_x, font=dict(size=11.5, color=M()["muc2"])))
    fig.update_yaxes(range=[y.min() - ky * 0.16, y.max() + ky * 0.24],
                     title=dict(text=ten_y, font=dict(size=11.5, color=M()["muc2"])))


def tang_truong_deu(tom, noi_bat=(), cao=400):
    """Mỗi ngân hàng một chấm: ngang = độ lệch chuẩn tăng trưởng năm (trái = đều), dọc = trung bình (trên = nhanh).
    tom: các dòng cap_do='tom_tat' của 1 chỉ số (outputs/tang_truong.csv)."""
    fig = go.Figure(go.Scatter(
        x=tom["do_lech_chuan"], y=tom["gia_tri"], mode="markers+text", text=tom["ma_nh"],
        textposition=_vi_tri_nhan(tom["do_lech_chuan"], tom["gia_tri"]),
        textfont=dict(size=12.5, color=M()["muc"]),
        marker=dict(size=[16 if m in noi_bat else 12 for m in tom["ma_nh"]],
                    color=[gd.mau_nh(m) if (m in noi_bat or not noi_bat) else M()["nen_xam"] for m in tom["ma_nh"]],
                    line=dict(color=M()["mat"], width=2)),
        customdata=np.c_[tom["ma_nh"].map(cf.TEN_DAY_DU), tom["danh_gia"], tom["so_nam_am"]],
        hovertemplate="<b>%{customdata[0]}</b><br>Bình quân %{y:,.1f}%/năm · độ lệch %{x:,.1f} điểm"
                      "<br>%{customdata[1]} · %{customdata[2]} năm giảm<extra></extra>"))
    _bon_o(fig, tom["do_lech_chuan"].median(), tom["gia_tri"].median(),
           ("Nhanh và đều", "Nhanh nhưng thất thường", "Chậm nhưng đều", "Chậm và thất thường"))
    nen(fig, cao, hover="closest")
    _truc(fig, tom["do_lech_chuan"], tom["gia_tri"], "Độ lệch chuẩn giữa các năm (điểm %) – càng trái càng đều",
          "Tăng trưởng bình quân (%/năm)")
    fig.update_xaxes(showgrid=True, gridcolor=M()["luoi"])
    fig.update_yaxes(ticksuffix="%")
    return fig


def pb_roe_chay(nhq, ds_ky, cao=520):
    """P/B–ROE chạy qua các quý (Plotly frames): mỗi ngân hàng giữ id nên chấm trượt mượt sang vị trí quý sau.
    Trục cố định theo toàn bộ dữ liệu để so được giữa các quý; vạch trung vị và nhãn 4 góc đổi theo từng quý."""
    from scipy import stats
    s = stats.theilslopes(nhq["pb"], nhq["roe_4_quy"])
    xx = np.linspace(nhq["roe_4_quy"].min(), nhq["roe_4_quy"].max(), 2)

    def diem(k):
        d = nhq[nhq["ky"] == k].set_index("ma_nh").reindex(cf.DS_NGAN_HANG).reset_index()
        return go.Scatter(
            x=d["roe_4_quy"], y=d["pb"], ids=d["ma_nh"], mode="markers+text", text=d["ma_nh"],
            textposition=_vi_tri_nhan(d["roe_4_quy"].fillna(0), d["pb"].fillna(0)),
            textfont=dict(size=12.5, color=M()["muc"]),
            marker=dict(size=16, color=[gd.mau_nh(m) for m in d["ma_nh"]], line=dict(color=M()["mat"], width=2)),
            customdata=np.c_[d["ma_nh"].map(cf.TEN_DAY_DU), d["pe"], d["danh_gia"]],
            hovertemplate="<b>%{customdata[0]}</b><br>ROE 4 quý %{x:,.2f}% · P/B %{y:,.2f} · P/E %{customdata[1]:,.1f}"
                          "<br>%{customdata[2]}<extra></extra>")

    def khung(k):
        d = nhq[nhq["ky"] == k]
        tv_x, tv_y = d["roe_trung_vi"].iloc[0], d["pb_trung_vi"].iloc[0]
        vach = [dict(type="line", xref="x", yref="paper", x0=tv_x, x1=tv_x, y0=0, y1=1,
                     line=dict(color=M()["ke2"], width=1, dash="dot")),
                dict(type="line", xref="paper", yref="y", x0=0, x1=1, y0=tv_y, y1=tv_y,
                     line=dict(color=M()["ke2"], width=1, dash="dot"))]
        chu = [dict(x=xa, y=ya, xref="paper", yref="paper", xanchor=xan, yanchor=yan, text=t, showarrow=False,
                    font=dict(size=11.5, color=M()["nhat"]))
               for (xa, ya, xan, yan), t in zip([(0, 1, "left", "top"), (1, 1, "right", "top"), (0, 0, "left", "bottom"),
                                                 (1, 0, "right", "bottom")],
                                                ["Đắt so với ROE", "ROE cao · P/B cao", "ROE thấp · P/B thấp", "Rẻ so với ROE"])]
        # Tên quý in mờ, cỡ lớn giữa nền – người xem biết đang ở quý nào khi hình đang chạy
        chu.append(dict(x=0.5, y=0.5, xref="paper", yref="paper", text=f"Q{k[-1]}/{k[:4]}", showarrow=False,
                        font=dict(size=64, color=M()["luoi"], family=CHU), opacity=0.9))
        return dict(shapes=vach, annotations=chu)

    fig = go.Figure(
        data=[go.Scatter(x=xx, y=s.intercept + s.slope * xx, mode="lines", hoverinfo="skip",
                         line=dict(color=M()["nhat"], width=1.4, dash="dash")), diem(ds_ky[0])],
        frames=[go.Frame(data=[diem(k)], traces=[1], name=k, layout=khung(k)) for k in ds_ky])
    nen(fig, cao, hover="closest")
    fig.update_layout(**khung(ds_ky[0]))
    _truc(fig, nhq["roe_4_quy"], nhq["pb"], "ROE 4 quý gần nhất (%)", "P/B (lần)")
    fig.update_xaxes(ticksuffix="%", showgrid=True, gridcolor=M()["luoi"])
    fig.update_yaxes(tickformat=",.1f")
    chay = dict(frame=dict(duration=650, redraw=True), transition=dict(duration=450, easing="cubic-in-out"),
                fromcurrent=True, mode="immediate")
    nut = dict(bgcolor=M()["mat2"], bordercolor=M()["ke"], font=dict(color=M()["muc"], size=12))
    fig.update_layout(
        margin=dict(l=4, r=12, t=10, b=104),
        updatemenus=[dict(type="buttons", direction="left", x=0, y=-0.21, xanchor="left", yanchor="top", showactive=False,
                          pad=dict(t=0, r=8), **nut,
                          buttons=[dict(label="▶ Chạy", method="animate", args=[None, chay]),
                                   dict(label="❚❚ Dừng", method="animate",
                                        args=[[None], dict(frame=dict(duration=0, redraw=False), mode="immediate")])])],
        # Nhãn vạch bị Plotly ẩn bớt khi dày -> giấu hẳn, dùng dòng "Đang xem" phía trên thanh trượt
        sliders=[dict(active=0, x=0.18, len=0.82, y=-0.13, yanchor="top", pad=dict(t=0),
                      currentvalue=dict(visible=True, prefix="Đang xem: ", xanchor="left",
                                        font=dict(size=12, color=M()["muc2"])),
                      font=dict(size=1, color="rgba(0,0,0,0)"), ticklen=3,
                      bgcolor=M()["mat2"], bordercolor=M()["ke"], activebgcolor=M()["nhan"], tickcolor=M()["ke2"],
                      steps=[dict(method="animate", label=f"Q{k[-1]}/{k[:4]}",
                                  args=[[k], dict(frame=dict(duration=0, redraw=True), mode="immediate",
                                                  transition=dict(duration=0))]) for k in ds_ky])])
    return fig
