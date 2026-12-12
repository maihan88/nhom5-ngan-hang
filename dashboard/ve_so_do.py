"""
ve_so_do.py – Vẽ sơ đồ QUY TRÌNH PHÂN TÍCH DỮ LIỆU (khác sơ đồ kiến trúc phân tầng: so_do_kien_truc.png).

Bám đúng mã nguồn, không ghi tên thành viên:
  • luồng xử lý: nguồn → 01 thu thập & làm sạch → bộ dữ liệu chuẩn → 02 thống kê ‖ 03 học máy → 04 web UpBank!
    (chay_tat_ca.py chạy thống kê rồi mới tới học máy, nhưng hai bước chỉ cùng đọc một bộ dữ liệu nên vẽ song song)
  • hai cổng kiểm tra: notebook 01 dừng nếu kiem_tra_du_lieu() có mục LỖI; Quan/.../run_pipeline.py dừng nếu
    dữ liệu không READY FOR ML – khi đó chay_tat_ca.py dừng cả chuỗi, web giữ bản cũ
  • lưới 4 hàng cho mỗi bước: đầu vào · phương pháp · công nghệ · đầu ra
Có hai bản, vẽ cùng lúc:
  • bản đầy đủ (svg_so_do, 1280×720): luồng xử lý + lưới 4 hàng cho mỗi bước – web dùng bản này
  • bản gọn (svg_so_do_gon, 1280×504): chỉ luồng xử lý + chú giải, công nghệ ghi trong từng khối – cho báo cáo, slide
Đổi bước / phương pháp / thư viện ở mã nguồn thì sửa INPUTS, METHODS, TECH, OUTPUTS (bản đầy đủ) và các lời gọi
step_node(..., tech) / chips(...) (bản gọn) rồi chạy lại:

    py ve_so_do.py          (trong thư mục dashboard/)

Xuất (bản PNG cần Chrome hoặc Edge để chụp; phông Inter, JetBrains Mono, Merriweather tải từ Google Fonts):
  assets/so_do_quy_trinh.png      1280×720 ×3 = 3840×2160 (16:9) – chèn báo cáo Word, PowerPoint
  assets/so_do_quy_trinh_web.png  1280×720 ×2 = 2560×1440 – trang Phương pháp
  assets/so_do_quy_trinh.svg      bản vector – để sửa/in; web không nhúng được vì st.html lọc bỏ <svg>
  assets/so_do_quy_trinh_gon.png  bản gọn 1280×504 ×3 = 3840×1512 – báo cáo Word, PowerPoint
  assets/so_do_quy_trinh_gon.svg  bản gọn dạng vector
Màu lấy từ bảng màu sáng của web (web/giao_dien.py, .streamlit/config.toml).
"""
from pathlib import Path
import math
import shutil
import subprocess
import tempfile
from xml.sax.saxutils import escape

from web.giao_dien import MAU

GOC = Path(__file__).resolve().parent
SLUG = "so_do_quy_trinh"
W, H = 1280, 720

PAPER, CARD, INK, MUTED, SOFT = MAU["giay"], MAU["mat"], MAU["muc"], MAU["muc2"], MAU["nhat"]
RULE, RULE2, CAP = MAU["ke"], MAU["ke2"], MAU["ke"]
ACC_TXT, ACC_TINT, RED = MAU["nhan_chu"], MAU["nhan_nhat"], MAU["giam"]
CARD2 = "#ECE9E3"      # secondaryBackgroundColor (config.toml) – bộ dữ liệu chung
STROKE = "#8C877E"     # viền nút, đậm hơn ke2 để đạt tương phản 3:1 trên nền trắng
ACC = "#9A6F1E"        # primaryColor (config.toml) – viền khối web
GOLD, DARK = "#E2B65A", "#16181D"   # màu logo (assets/icon.svg)
CHIP = MAU["mat2"]                  # nền nhãn công nghệ

SANS = "Inter, 'Segoe UI', Arial, sans-serif"
MONO = "'JetBrains Mono', Consolas, 'Courier New', monospace"
SERIF = "Merriweather, Georgia, serif"
FONT_URL = ("https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700"
            "&family=JetBrains+Mono:wght@400;500;600&family=Merriweather:ital,wght@0,700;1,400&display=block")


def svg_so_do():
    """Toàn bộ sơ đồ dạng chuỗi <svg> 1280×720."""
    out = []


    def a(s):
        out.append(s)


    def text(x, y, s, size, fill, family=SANS, weight=None, anchor=None, ls=None, style=None):
        attrs = [f'x="{x}"', f'y="{y}"', f'fill="{fill}"', f'font-size="{size}"', f'font-family="{family}"']
        if weight:
            attrs.append(f'font-weight="{weight}"')
        if anchor:
            attrs.append(f'text-anchor="{anchor}"')
        if ls:
            attrs.append(f'letter-spacing="{ls}"')
        if style:
            attrs.append(f'font-style="{style}"')
        a(f'<text {" ".join(attrs)}>{escape(s)}</text>')


    def mono_w(s, size=12, ls=0.0):
        return len(s) * size * 0.62 + len(s) * size * ls


    def up4(v):
        return int(math.ceil(v / 4) * 4)


    # ---------------------------------------------------------------- lưới
    COL_X = [236, 500, 764, 1028]          # mép trái nút / ô của 4 bước
    COL_W = 216
    ROWS = [348, 392, 456, 520, 584]        # biên các hàng của lưới
    ROW_NAMES = ["ĐẦU VÀO", "PHƯƠNG PHÁP", "CÔNG NGHỆ", "ĐẦU RA"]

    INPUTS = ["BCTC · giá · tin · PDF CAR", "6 bảng CSV + từ điển",
              "Bảng 4 tổng hợp (NH × quý)", "Dữ liệu + kết quả 3 bước"]
    METHODS = [("Crawl + cache · phân loại tin", "Tính 6 chỉ số · nhãn +45 ngày"),
               ("Mô tả · xếp hạng · Kendall W", "t-test, Mann-Whitney · Spearman"),
               ("Hồi quy Logistic · 4 mô hình", "K-Means (silhouette) · PCA"),
               ("Đồng bộ file · xuất mô hình", "Lệch dữ liệu → tự huấn luyện")]
    TECH = [["requests", "BeautifulSoup", "PyMuPDF", "pandas"],
            ["pandas", "SciPy", "statsmodels", "Plotly"],
            ["scikit-learn", "pandas", "matplotlib"],
            ["Streamlit", "Plotly", "joblib"]]
    OUTPUTS = [("6 bảng CSV", "từ điển + báo cáo kiểm tra"),
               ("6 bảng kết quả", "biểu đồ cho báo cáo"),
               ("Accuracy · F1 · ROC-AUC", "nhãn cụm · tọa độ PCA"),
               ("Bản tin UpBank!", "3 mô hình .pkl")]

    # ---------------------------------------------------------------- tiêu đề SVG
    a(f'<svg viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg" role="img" '
      f'aria-labelledby="{SLUG}-title {SLUG}-desc">')
    a(f'<title id="{SLUG}-title">Quy trình phân tích dữ liệu UpBank!</title>')
    a(f'<desc id="{SLUG}-desc">Dữ liệu từ VNDirect, CafeF, Vietstock và file rà soát tay được thu thập, '
      'làm sạch thành bộ dữ liệu chung, phân tích thống kê và học máy song song (mỗi nhánh chỉ chạy khi dữ liệu '
      'qua kiểm tra), rồi đồng bộ lên web UpBank!; mỗi bước kèm đầu vào, phương pháp, công nghệ và đầu ra.</desc>')
    a('<defs>')
    a(f'<marker id="{SLUG}-arrow" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto">'
      f'<polygon points="0 0, 8 3, 0 6" fill="{SOFT}"/></marker>')
    a('</defs>')
    a(f'<rect width="{W}" height="{H}" fill="{PAPER}"/>')

    # ---------------------------------------------------------------- lưới (vẽ trước)
    a(f'<line x1="24" y1="{ROWS[0]}" x2="1256" y2="{ROWS[0]}" stroke="{RULE2}" stroke-width="1"/>')
    for y in ROWS[1:]:
        a(f'<line x1="24" y1="{y}" x2="1256" y2="{y}" stroke="{RULE}" stroke-width="1"/>')
    for x in (212, 476, 740, 1004):
        a(f'<line x1="{x}" y1="{ROWS[0]}" x2="{x}" y2="{ROWS[-1]}" stroke="{RULE}" stroke-width="1"/>')
    for i, name in enumerate(ROW_NAMES):
        cy = (ROWS[i] + ROWS[i + 1]) / 2
        text(24, int(cy + 5), name, 14, MUTED, weight=600, ls="0.04em")

    # ---------------------------------------------------------------- mũi tên (trước nút)
    ARW = f'fill="none" stroke="{SOFT}" stroke-width="1.2" marker-end="url(#{SLUG}-arrow)"'
    a(f'<line x1="200" y1="120" x2="236" y2="120" {ARW}/>')            # nguồn -> thu thập
    a(f'<line x1="344" y1="164" x2="344" y2="268" {ARW}/>')            # thu thập -> dữ liệu chung
    a(f'<line x1="608" y1="268" x2="608" y2="232" {ARW}/>')            # dữ liệu -> cổng thống kê
    a(f'<line x1="608" y1="192" x2="608" y2="164" {ARW}/>')            # cổng -> thống kê
    a(f'<line x1="872" y1="268" x2="872" y2="232" {ARW}/>')            # dữ liệu -> cổng ML
    a(f'<line x1="872" y1="192" x2="872" y2="164" {ARW}/>')            # cổng -> học máy
    a(f'<line x1="980" y1="120" x2="1028" y2="120" {ARW}/>')           # học máy -> web
    a(f'<path d="M608,76 V56 Q608,48 616,48 H1128 Q1136,48 1136,56 V76" {ARW}/>')   # thống kê -> web
    a(f'<line x1="1136" y1="268" x2="1136" y2="228" {ARW}/>')          # dữ liệu -> web
    # hai nhánh "không đạt" cùng về một điểm dừng ở giữa
    a(f'<line x1="628" y1="212" x2="732" y2="212" stroke="{RED}" stroke-width="1.2"/>')
    a(f'<line x1="852" y1="212" x2="748" y2="212" stroke="{RED}" stroke-width="1.2"/>')

    # ---------------------------------------------------------------- nhãn mũi tên
    def label(x, y, s, fill=SOFT, anchor="start"):
        w = up4(mono_w(s, 12, 0.06) + 8)
        mx = {"start": x - 4, "end": x - w + 4, "middle": x - w / 2}[anchor]
        a(f'<rect x="{mx}" y="{y - 11}" width="{w}" height="14" rx="2" fill="{PAPER}"/>')
        text(x, y, s, 12, fill, family=MONO, anchor=anchor, ls="0.06em")


    label(620, 182, "CÓ")
    label(884, 182, "CÓ")
    label(576, 216, "DỮ LIỆU ĐẠT?", anchor="end")
    label(904, 216, "SẴN SÀNG ML?")
    label(740, 240, "KHÔNG → DỪNG", fill=RED, anchor="middle")

    # ---------------------------------------------------------------- nút
    # Nguồn dữ liệu (bên ngoài: viền đứt)
    a(f'<rect x="24" y="76" width="176" height="240" rx="6" fill="{PAPER}"/>')
    a(f'<rect x="24" y="76" width="176" height="240" rx="6" fill="rgba(23,24,28,0.025)" stroke="{STROKE}" '
      f'stroke-width="1" stroke-dasharray="4,3"/>')
    text(36, 100, "Nguồn dữ liệu", 14, INK, weight=600)
    SOURCES = [("VNDirect API", "BCTC, giá, sự kiện"), ("CafeF", "tin công bố"),
               ("Vietstock", "PDF CAR 31/12"), ("Rà soát tay", "CSV sửa tin, CAR")]
    for k, (name, sub) in enumerate(SOURCES):
        top = 112 + k * 48
        if k:
            a(f'<line x1="36" y1="{top}" x2="188" y2="{top}" stroke="{RULE2}" stroke-width="0.8"/>')
        text(36, top + 22, name, 16, INK, weight=600)
        text(36, top + 40, sub, 12, SOFT, family=MONO)


    def step_node(x, num, name, sub, icon):
        y, w, h = 76, COL_W, 88
        a(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{PAPER}"/>')
        a(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{CARD}" stroke="{STROKE}" stroke-width="1"/>')
        a(f'<rect x="{x + 12}" y="{y + 12}" width="28" height="16" rx="2" fill="none" stroke="{STROKE}" stroke-width="0.8"/>')
        text(x + 26, y + 24, num, 11, MUTED, family=MONO, weight=600, anchor="middle")
        icon(x + w - 32, y + 10)
        text(x + 12, y + 56, name, 16, INK, weight=600)
        text(x + 12, y + 75, sub, 12, SOFT, family=MONO)


    IC = f'fill="none" stroke="{SOFT}" stroke-width="1.5" stroke-linejoin="round" stroke-linecap="round"'


    def icon_funnel(x, y):      # lọc / làm sạch
        a(f'<path d="M{x},{y + 2} H{x + 20} L{x + 12},{y + 11} V{y + 19} L{x + 8},{y + 17} V{y + 11} Z" {IC}/>')


    def icon_bars(x, y):        # thống kê
        a(f'<path d="M{x + 1},{y + 20} H{x + 21}" {IC}/>')
        for dx, hh in ((3, 7), (9, 13), (15, 18)):
            a(f'<rect x="{x + dx}" y="{y + 20 - hh}" width="4" height="{hh}" rx="1" {IC}/>')


    def icon_graph(x, y):       # học máy
        pts = [(x + 4, y + 16), (x + 18, y + 16), (x + 11, y + 4)]
        a(f'<path d="M{pts[0][0]},{pts[0][1]} L{pts[1][0]},{pts[1][1]} L{pts[2][0]},{pts[2][1]} Z" {IC}/>')
        for px, py in pts:
            a(f'<circle cx="{px}" cy="{py}" r="3" fill="{CARD}" stroke="{SOFT}" stroke-width="1.5"/>')


    step_node(236, "01", "Thu thập & làm sạch", "8 NH · từ Q1/2021", icon_funnel)
    step_node(500, "02", "Phân tích thống kê", "7 notebook Python", icon_bars)
    step_node(764, "03", "Học máy", "dự báo · phân nhóm", icon_graph)

    # Cổng kiểm tra dữ liệu trước học máy
    for gx in (608, 872):
        a(f'<polygon points="{gx},192 {gx + 20},212 {gx},232 {gx - 20},212" fill="{CARD}" stroke="{MUTED}" stroke-width="1.2"/>')
    # Điểm dừng
    a(f'<circle cx="740" cy="212" r="8" fill="{CARD}" stroke="{RED}" stroke-width="1.2"/>')
    a(f'<path d="M736,208 L744,216 M744,208 L736,216" stroke="{RED}" stroke-width="1.4" stroke-linecap="round"/>')

    # Bộ dữ liệu chung: hình trụ nằm ngang
    a(f'<path d="M236,268 H1244 A10,24 0 0 1 1244,316 H236 Z" fill="{CARD2}" stroke="{STROKE}" stroke-width="1"/>')
    a(f'<ellipse cx="236" cy="292" rx="10" ry="24" fill="{CAP}" stroke="{STROKE}" stroke-width="1"/>')
    text(264, 298, "Bộ dữ liệu chuẩn", 16, INK, weight=600)
    text(436, 298, "6 bảng CSV · 1 dòng = 1 ngân hàng × 1 quý · từ điển dữ liệu", 12, MUTED, family=MONO)

    # Web UpBank! – sản phẩm cuối (điểm nhấn duy nhất)
    a(f'<rect x="1028" y="76" width="216" height="152" rx="8" fill="{PAPER}"/>')
    a(f'<rect x="1028" y="76" width="216" height="152" rx="8" fill="{ACC_TINT}" stroke="{ACC}" stroke-width="1.4"/>')
    a(f'<line x1="1028" y1="100" x2="1244" y2="100" stroke="{ACC}" stroke-opacity="0.45" stroke-width="1"/>')
    for cx in (1042, 1054, 1066):
        a(f'<circle cx="{cx}" cy="88" r="3.5" fill="{ACC}" fill-opacity="0.45"/>')
    a(f'<rect x="1204" y="80" width="28" height="16" rx="2" fill="none" stroke="{ACC}" stroke-width="0.8"/>')
    text(1218, 92, "04", 11, ACC_TXT, family=MONO, weight=600, anchor="middle")
    a(f'<rect x="1040" y="112" width="32" height="32" rx="8" fill="{GOLD}"/>')
    a(f'<polyline points="1046.5,134 1052.5,128 1056.5,131 1065,122.5" fill="none" stroke="{DARK}" stroke-width="2.75" '
      'stroke-linecap="round" stroke-linejoin="round"/>')
    a(f'<polyline points="1060,122.5 1065,122.5 1065,127.5" fill="none" stroke="{DARK}" stroke-width="2.75" '
      'stroke-linecap="round" stroke-linejoin="round"/>')
    a(f'<text x="1084" y="127" fill="{INK}" font-size="16" font-family="{SANS}" font-weight="700">UpBank'
      f'<tspan fill="{ACC_TXT}">!</tspan></text>')
    text(1084, 143, "7 trang · Streamlit", 12, SOFT, family=MONO)
    a(f'<line x1="1040" y1="160" x2="1232" y2="160" stroke="{ACC}" stroke-opacity="0.3" stroke-width="0.8"/>')
    for k, line in enumerate(["Bản tin · Ngân hàng", "So sánh · Định giá · Dự báo", "Phân nhóm · Phương pháp"]):
        text(1040, 179 + k * 17, line, 11, MUTED)

    # ---------------------------------------------------------------- nội dung lưới
    for i, x in enumerate(COL_X):
        text(x, 375, INPUTS[i], 12, INK, weight=500)
        l1, l2 = METHODS[i]
        text(x, 419, l1, 12, MUTED)
        text(x, 439, l2, 12, MUTED)
        # chip công nghệ, xếp dòng trong 216 px
        rows, cur, cur_w = [], [], 0
        for t in TECH[i]:
            cw = up4(mono_w(t) + 12)
            if cur and cur_w + 8 + cw > COL_W:
                rows.append(cur)
                cur, cur_w = [], 0
            cur.append((t, cw))
            cur_w += (8 if cur_w else 0) + cw
        rows.append(cur)
        y0 = 478 if len(rows) == 1 else 465
        for r, row in enumerate(rows):
            cx = x
            for t, cw in row:
                yy = y0 + r * 26
                a(f'<rect x="{cx}" y="{yy}" width="{cw}" height="20" rx="4" fill="#EFEDE8" stroke="{RULE2}" stroke-width="0.8"/>')
                text(cx + cw / 2, yy + 14, t, 12, MUTED, family=MONO, anchor="middle")
                cx += cw + 8
        o1, o2 = OUTPUTS[i]
        text(x, 547, o1, 12, INK, weight=600)
        text(x, 567, o2, 12, MUTED)

    # ---------------------------------------------------------------- chú giải (dải dưới)
    a(f'<line x1="24" y1="604" x2="1256" y2="604" stroke="{RULE2}" stroke-width="1"/>')
    text(24, 632, "CHÚ GIẢI", 11, SOFT, family=MONO, ls="0.12em")
    lx = 120
    LG = 11


    def legend_item(glyph_w, draw, label_txt):
        nonlocal lx
        draw(lx)
        text(lx + glyph_w + 8, 632, label_txt, LG, MUTED)
        lx += glyph_w + 8 + int(len(label_txt) * LG * 0.6) + 32


    legend_item(28, lambda x: a(f'<rect x="{x}" y="620" width="28" height="16" rx="3" fill="{CARD}" stroke="{STROKE}" stroke-width="1"/>'),
                "Bước xử lý")
    legend_item(28, lambda x: a(f'<rect x="{x}" y="620" width="28" height="16" rx="3" fill="rgba(23,24,28,0.025)" stroke="{STROKE}" '
                                'stroke-width="1" stroke-dasharray="4,3"/>'), "Nguồn bên ngoài")


    def _rail(x):
        a(f'<path d="M{x + 4},620 H{x + 24} A4,8 0 0 1 {x + 24},636 H{x + 4} Z" fill="{CARD2}" stroke="{STROKE}" stroke-width="1"/>')
        a(f'<ellipse cx="{x + 4}" cy="628" rx="4" ry="8" fill="{CAP}" stroke="{STROKE}" stroke-width="1"/>')


    legend_item(28, _rail, "Dữ liệu dùng chung")
    legend_item(16, lambda x: a(f'<polygon points="{x + 8},620 {x + 16},628 {x + 8},636 {x},628" fill="{CARD}" stroke="{MUTED}" stroke-width="1.2"/>'),
                "Cổng kiểm tra")
    legend_item(28, lambda x: a(f'<rect x="{x}" y="620" width="28" height="16" rx="3" fill="{ACC_TINT}" stroke="{ACC}" stroke-width="1.4"/>'),
                "Sản phẩm cuối")
    legend_item(32, lambda x: a(f'<line x1="{x}" y1="628" x2="{x + 30}" y2="628" stroke="{SOFT}" stroke-width="1.2" '
                                f'marker-end="url(#{SLUG}-arrow)"/>'), "Luồng dữ liệu")


    def _stop(x):
        a(f'<circle cx="{x + 8}" cy="628" r="7" fill="{CARD}" stroke="{RED}" stroke-width="1.2"/>')
        a(f'<path d="M{x + 5},625 L{x + 11},631 M{x + 11},625 L{x + 5},631" stroke="{RED}" stroke-width="1.3" stroke-linecap="round"/>')


    legend_item(16, _stop, "Dừng")

    # Chú thích biên (callout) – hành vi chung của cả chuỗi
    a(f'<text x="24" y="676" fill="{MUTED}" font-size="14" font-family="{SERIF}" font-style="italic">'
      f'Một lệnh chạy cả chuỗi: <tspan font-family="{MONO}" font-style="normal" font-size="12" fill="{INK}">'
      'py chay_tat_ca.py</tspan> — bước nào lỗi thì dừng tại đó, web giữ nguyên bản cũ.</text>')

    a('</svg>')

    return "\n".join(out)


def svg_so_do_gon():
    """Bản GỌN 1280×504: chỉ luồng xử lý + chú giải, công nghệ nằm trong từng khối (không có lưới 4 hàng)."""
    SLUG = "so_do_quy_trinh_gon"
    W, H = 1280, 504
    NODE_Y, NODE_H = 76, 156          # khối bước: 76..232
    RAIL_Y, RAIL_H = 328, 48          # bộ dữ liệu chung: 328..376
    GATE_CY = 280                     # cổng kiểm tra trước thống kê và học máy
    CHIP_FS, CHIP_H, CHIP_GAP = 11, 18, 6

    out = []


    def a(s):
        out.append(s)


    def text(x, y, s, size, fill, family=SANS, weight=None, anchor=None, ls=None):
        attrs = [f'x="{x}"', f'y="{y}"', f'fill="{fill}"', f'font-size="{size}"', f'font-family="{family}"']
        if weight:
            attrs.append(f'font-weight="{weight}"')
        if anchor:
            attrs.append(f'text-anchor="{anchor}"')
        if ls:
            attrs.append(f'letter-spacing="{ls}"')
        a(f'<text {" ".join(attrs)}>{escape(s)}</text>')


    def mono_w(s, size=12, ls=0.0):
        return len(s) * size * (0.62 + ls)


    def up4(v):
        return int(math.ceil(v / 4) * 4)


    def chips(x, y, items, max_w, fill=CHIP, stroke=RULE2):
        """Nhãn công nghệ, tự xuống dòng trong max_w px."""
        rows, cur, cur_w = [], [], 0
        for t in items:
            cw = up4(mono_w(t, CHIP_FS) + 10)
            if cur and cur_w + CHIP_GAP + cw > max_w:
                rows.append(cur)
                cur, cur_w = [], 0
            cur.append((t, cw))
            cur_w += (CHIP_GAP if cur_w else 0) + cw
        rows.append(cur)
        for r, row in enumerate(rows):
            cx, yy = x, y + r * (CHIP_H + 6)
            for t, cw in row:
                a(f'<rect x="{cx}" y="{yy}" width="{cw}" height="{CHIP_H}" rx="4" fill="{fill}" stroke="{stroke}" stroke-width="0.8"/>')
                text(cx + cw / 2, yy + 13, t, CHIP_FS, MUTED, family=MONO, anchor="middle")
                cx += cw + CHIP_GAP


    a(f'<svg viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg" role="img" '
      f'aria-labelledby="{SLUG}-title {SLUG}-desc">')
    a(f'<title id="{SLUG}-title">Quy trình phân tích dữ liệu UpBank!</title>')
    a(f'<desc id="{SLUG}-desc">Dữ liệu từ VNDirect, CafeF, Vietstock và file rà soát tay được thu thập, làm sạch '
      'thành bộ dữ liệu chung, phân tích thống kê và học máy song song (mỗi nhánh chỉ chạy khi dữ liệu qua kiểm tra), '
      'rồi đồng bộ lên web UpBank!; mỗi bước ghi công nghệ sử dụng.</desc>')
    a('<defs>')
    a(f'<marker id="{SLUG}-arrow" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto">'
      f'<polygon points="0 0, 8 3, 0 6" fill="{SOFT}"/></marker>')
    a('</defs>')
    a(f'<rect width="{W}" height="{H}" fill="{PAPER}"/>')

    NB = NODE_Y + NODE_H       # đáy khối: 232
    GT, GB = GATE_CY - 20, GATE_CY + 20

    # ---------------------------------------------------------------- mũi tên (trước nút)
    ARW = f'fill="none" stroke="{SOFT}" stroke-width="1.2" marker-end="url(#{SLUG}-arrow)"'
    a(f'<line x1="200" y1="120" x2="236" y2="120" {ARW}/>')                 # nguồn -> thu thập
    a(f'<line x1="344" y1="{NB}" x2="344" y2="{RAIL_Y}" {ARW}/>')           # thu thập -> dữ liệu chung
    a(f'<line x1="608" y1="{RAIL_Y}" x2="608" y2="{GB}" {ARW}/>')           # dữ liệu -> cổng thống kê
    a(f'<line x1="608" y1="{GT}" x2="608" y2="{NB}" {ARW}/>')               # cổng -> thống kê
    a(f'<line x1="872" y1="{RAIL_Y}" x2="872" y2="{GB}" {ARW}/>')           # dữ liệu -> cổng
    a(f'<line x1="872" y1="{GT}" x2="872" y2="{NB}" {ARW}/>')               # cổng -> học máy
    a(f'<line x1="980" y1="120" x2="1028" y2="120" {ARW}/>')                # học máy -> web
    a(f'<path d="M608,76 V56 Q608,48 616,48 H1128 Q1136,48 1136,56 V76" {ARW}/>')   # thống kê -> web
    a(f'<line x1="1136" y1="{RAIL_Y}" x2="1136" y2="{NB}" {ARW}/>')         # dữ liệu -> web
    # hai nhánh "không đạt" cùng về một điểm dừng ở giữa
    a(f'<line x1="628" y1="{GATE_CY}" x2="732" y2="{GATE_CY}" stroke="{RED}" stroke-width="1.2"/>')
    a(f'<line x1="852" y1="{GATE_CY}" x2="748" y2="{GATE_CY}" stroke="{RED}" stroke-width="1.2"/>')


    def label(x, y, s, fill=SOFT, anchor="start"):
        w = up4(mono_w(s, 12, 0.06) + 8)
        mx = {"start": x - 4, "end": x - w + 4, "middle": x - w / 2}[anchor]
        a(f'<rect x="{mx}" y="{y - 11}" width="{w}" height="14" rx="2" fill="{PAPER}"/>')
        text(x, y, s, 12, fill, family=MONO, anchor=anchor, ls="0.06em")


    label(620, NB + 18, "CÓ")
    label(884, NB + 18, "CÓ")
    label(576, GATE_CY + 4, "DỮ LIỆU ĐẠT?", anchor="end")
    label(904, GATE_CY + 4, "SẴN SÀNG ML?")
    label(740, GATE_CY + 32, "KHÔNG → DỪNG", fill=RED, anchor="middle")

    # ---------------------------------------------------------------- nguồn dữ liệu
    a(f'<rect x="24" y="76" width="176" height="300" rx="6" fill="{PAPER}"/>')
    a(f'<rect x="24" y="76" width="176" height="300" rx="6" fill="rgba(23,24,28,0.025)" stroke="{STROKE}" '
      f'stroke-width="1" stroke-dasharray="4,3"/>')
    text(36, 100, "Nguồn dữ liệu", 14, INK, weight=600)
    SOURCES = [("VNDirect API", "BCTC, giá, sự kiện"), ("CafeF", "tin công bố"),
               ("Vietstock", "PDF CAR 31/12"), ("Rà soát tay", "CSV sửa tin, CAR")]
    for k, (name, sub) in enumerate(SOURCES):
        top = 116 + k * 64
        if k:
            a(f'<line x1="36" y1="{top - 4}" x2="188" y2="{top - 4}" stroke="{RULE2}" stroke-width="0.8"/>')
        text(36, top + 26, name, 16, INK, weight=600)
        text(36, top + 44, sub, 12, SOFT, family=MONO)

    # ---------------------------------------------------------------- 3 khối bước
    IC = f'fill="none" stroke="{SOFT}" stroke-width="1.5" stroke-linejoin="round" stroke-linecap="round"'


    def icon_funnel(x, y):
        a(f'<path d="M{x},{y + 2} H{x + 20} L{x + 12},{y + 11} V{y + 19} L{x + 8},{y + 17} V{y + 11} Z" {IC}/>')


    def icon_bars(x, y):
        a(f'<path d="M{x + 1},{y + 20} H{x + 21}" {IC}/>')
        for dx, hh in ((3, 7), (9, 13), (15, 18)):
            a(f'<rect x="{x + dx}" y="{y + 20 - hh}" width="4" height="{hh}" rx="1" {IC}/>')


    def icon_graph(x, y):
        pts = [(x + 4, y + 16), (x + 18, y + 16), (x + 11, y + 4)]
        a(f'<path d="M{pts[0][0]},{pts[0][1]} L{pts[1][0]},{pts[1][1]} L{pts[2][0]},{pts[2][1]} Z" {IC}/>')
        for px, py in pts:
            a(f'<circle cx="{px}" cy="{py}" r="3" fill="{CARD}" stroke="{SOFT}" stroke-width="1.5"/>')


    def step_node(x, num, name, sub, icon, tech):
        y, w, h = NODE_Y, 216, NODE_H
        a(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{PAPER}"/>')
        a(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{CARD}" stroke="{STROKE}" stroke-width="1"/>')
        a(f'<rect x="{x + 12}" y="{y + 12}" width="28" height="16" rx="2" fill="none" stroke="{STROKE}" stroke-width="0.8"/>')
        text(x + 26, y + 24, num, 11, MUTED, family=MONO, weight=600, anchor="middle")
        icon(x + w - 32, y + 10)
        text(x + 12, y + 56, name, 16, INK, weight=600)
        text(x + 12, y + 75, sub, 12, SOFT, family=MONO)
        a(f'<line x1="{x + 12}" y1="{y + 88}" x2="{x + w - 12}" y2="{y + 88}" stroke="{RULE}" stroke-width="1"/>')
        chips(x + 12, y + 100, tech, w - 24)


    step_node(236, "01", "Thu thập & làm sạch", "8 NH · từ Q1/2021", icon_funnel,
              ["requests", "BeautifulSoup", "PyMuPDF", "pandas"])
    step_node(500, "02", "Phân tích thống kê", "7 notebook Python", icon_bars,
              ["pandas", "SciPy", "statsmodels", "Plotly"])
    step_node(764, "03", "Học máy", "dự báo · phân nhóm", icon_graph,
              ["scikit-learn", "pandas", "matplotlib"])

    # cổng kiểm tra + điểm dừng
    for gx in (608, 872):
        a(f'<polygon points="{gx},{GT} {gx + 20},{GATE_CY} {gx},{GB} {gx - 20},{GATE_CY}" fill="{CARD}" stroke="{MUTED}" stroke-width="1.2"/>')
    a(f'<circle cx="740" cy="{GATE_CY}" r="8" fill="{CARD}" stroke="{RED}" stroke-width="1.2"/>')
    a(f'<path d="M736,{GATE_CY - 4} L744,{GATE_CY + 4} M744,{GATE_CY - 4} L736,{GATE_CY + 4}" stroke="{RED}" '
      'stroke-width="1.4" stroke-linecap="round"/>')

    # bộ dữ liệu chung: hình trụ nằm ngang
    RM = RAIL_Y + RAIL_H // 2
    a(f'<path d="M236,{RAIL_Y} H1244 A10,24 0 0 1 1244,{RAIL_Y + RAIL_H} H236 Z" fill="{CARD2}" stroke="{STROKE}" stroke-width="1"/>')
    a(f'<ellipse cx="236" cy="{RM}" rx="10" ry="24" fill="{CAP}" stroke="{STROKE}" stroke-width="1"/>')
    text(264, RM + 6, "Bộ dữ liệu chuẩn", 16, INK, weight=600)
    text(436, RM + 6, "6 bảng CSV · 1 dòng = 1 ngân hàng × 1 quý · từ điển dữ liệu", 12, MUTED, family=MONO)

    # ---------------------------------------------------------------- web UpBank! (điểm nhấn duy nhất)
    a(f'<rect x="1028" y="{NODE_Y}" width="216" height="{NODE_H}" rx="8" fill="{PAPER}"/>')
    a(f'<rect x="1028" y="{NODE_Y}" width="216" height="{NODE_H}" rx="8" fill="{ACC_TINT}" stroke="{ACC}" stroke-width="1.4"/>')
    a(f'<line x1="1028" y1="100" x2="1244" y2="100" stroke="{ACC}" stroke-opacity="0.45" stroke-width="1"/>')
    for cx in (1042, 1054, 1066):
        a(f'<circle cx="{cx}" cy="88" r="3.5" fill="{ACC}" fill-opacity="0.45"/>')
    a(f'<rect x="1204" y="80" width="28" height="16" rx="2" fill="none" stroke="{ACC}" stroke-width="0.8"/>')
    text(1218, 92, "04", 11, ACC_TXT, family=MONO, weight=600, anchor="middle")
    a(f'<rect x="1040" y="112" width="32" height="32" rx="8" fill="{GOLD}"/>')
    a(f'<polyline points="1046.5,134 1052.5,128 1056.5,131 1065,122.5" fill="none" stroke="{DARK}" stroke-width="2.75" '
      'stroke-linecap="round" stroke-linejoin="round"/>')
    a(f'<polyline points="1060,122.5 1065,122.5 1065,127.5" fill="none" stroke="{DARK}" stroke-width="2.75" '
      'stroke-linecap="round" stroke-linejoin="round"/>')
    a(f'<text x="1084" y="127" fill="{INK}" font-size="16" font-family="{SANS}" font-weight="700">UpBank'
      f'<tspan fill="{ACC_TXT}">!</tspan></text>')
    text(1084, 143, "bản tin 7 trang", 12, SOFT, family=MONO)
    a(f'<line x1="1040" y1="{NODE_Y + 88}" x2="1232" y2="{NODE_Y + 88}" stroke="{ACC}" stroke-opacity="0.3" stroke-width="1"/>')
    chips(1040, NODE_Y + 100, ["Streamlit", "Plotly", "joblib"], 192, fill="#FBF6EA", stroke="#DCC9A0")

    # ---------------------------------------------------------------- chú giải
    LY = 432
    a(f'<line x1="24" y1="{LY - 28}" x2="1256" y2="{LY - 28}" stroke="{RULE2}" stroke-width="1"/>')
    text(24, LY, "CHÚ GIẢI", 11, SOFT, family=MONO, ls="0.12em")
    lx = 112
    LG = 11
    GY = LY - 12          # đỉnh hình mẫu


    def legend_item(glyph_w, draw, label_txt):
        nonlocal lx
        draw(lx)
        text(lx + glyph_w + 8, LY, label_txt, LG, MUTED)
        lx += glyph_w + 8 + int(len(label_txt) * LG * 0.6) + 26


    legend_item(28, lambda x: a(f'<rect x="{x}" y="{GY}" width="28" height="16" rx="3" fill="{CARD}" stroke="{STROKE}" stroke-width="1"/>'),
                "Bước xử lý")
    legend_item(28, lambda x: a(f'<rect x="{x}" y="{GY}" width="28" height="16" rx="3" fill="rgba(23,24,28,0.025)" '
                                f'stroke="{STROKE}" stroke-width="1" stroke-dasharray="4,3"/>'), "Nguồn bên ngoài")


    def _rail(x):
        a(f'<path d="M{x + 4},{GY} H{x + 24} A4,8 0 0 1 {x + 24},{GY + 16} H{x + 4} Z" fill="{CARD2}" stroke="{STROKE}" stroke-width="1"/>')
        a(f'<ellipse cx="{x + 4}" cy="{GY + 8}" rx="4" ry="8" fill="{CAP}" stroke="{STROKE}" stroke-width="1"/>')


    legend_item(28, _rail, "Dữ liệu dùng chung")
    legend_item(16, lambda x: a(f'<polygon points="{x + 8},{GY} {x + 16},{GY + 8} {x + 8},{GY + 16} {x},{GY + 8}" '
                                f'fill="{CARD}" stroke="{MUTED}" stroke-width="1.2"/>'), "Cổng kiểm tra")
    legend_item(28, lambda x: a(f'<rect x="{x}" y="{GY}" width="28" height="16" rx="3" fill="{ACC_TINT}" stroke="{ACC}" stroke-width="1.4"/>'),
                "Sản phẩm cuối")


    def _chip(x):
        a(f'<rect x="{x}" y="{GY + 1}" width="28" height="14" rx="3" fill="{CHIP}" stroke="{RULE2}" stroke-width="0.8"/>')
        text(x + 14, GY + 11, "py", 9, MUTED, family=MONO, anchor="middle")


    legend_item(28, _chip, "Công nghệ")
    legend_item(32, lambda x: a(f'<line x1="{x}" y1="{GY + 8}" x2="{x + 30}" y2="{GY + 8}" stroke="{SOFT}" stroke-width="1.2" '
                                f'marker-end="url(#{SLUG}-arrow)"/>'), "Luồng dữ liệu")


    def _stop(x):
        a(f'<circle cx="{x + 8}" cy="{GY + 8}" r="7" fill="{CARD}" stroke="{RED}" stroke-width="1.2"/>')
        a(f'<path d="M{x + 5},{GY + 5} L{x + 11},{GY + 11} M{x + 11},{GY + 5} L{x + 5},{GY + 11}" stroke="{RED}" '
          'stroke-width="1.3" stroke-linecap="round"/>')


    legend_item(16, _stop, "Dừng")

    a(f'<text x="24" y="{LY + 44}" fill="{MUTED}" font-size="14" font-family="{SERIF}" font-style="italic">'
      f'Một lệnh chạy cả chuỗi: <tspan font-family="{MONO}" font-style="normal" font-size="12" fill="{INK}">'
      'py chay_tat_ca.py</tspan> — bước nào lỗi thì dừng tại đó, web giữ nguyên bản cũ.</text>')
    a('</svg>')
    return "\n".join(out)


def _trinh_duyet():
    for p in [shutil.which("chrome"), shutil.which("msedge"), shutil.which("google-chrome"),
              r"C:\Program Files\Google\Chrome\Application\chrome.exe",
              r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"]:
        if p and Path(p).exists():
            return p
    return None


def main():
    ban = [("so_do_quy_trinh", svg_so_do(), 720, [("so_do_quy_trinh", 3), ("so_do_quy_trinh_web", 2)]),
           ("so_do_quy_trinh_gon", svg_so_do_gon(), 504, [("so_do_quy_trinh_gon", 3)])]
    font = FONT_URL.replace("&", "&amp;")
    for ten_svg, svg, _cao, _png in ban:
        # bản SVG rời: nhúng @import phông để trình duyệt hiện đúng; Word/PowerPoint sẽ dùng phông dự phòng
        svg_roi = svg.replace("<defs>", f"<defs>\n<style>@import url('{font}');</style>", 1)
        (GOC / "assets" / f"{ten_svg}.svg").write_text(svg_roi, encoding="utf-8")
        print(f"Đã ghi assets/{ten_svg}.svg")
    tr = _trinh_duyet()
    if not tr:
        print("Không thấy Chrome/Edge – bỏ qua bản PNG.")
        return
    for _ten_svg, svg, cao, ds_png in ban:
        trang_html = (f'<!doctype html><meta charset="utf-8"><link rel="stylesheet" href="{font}">'
                      f'<style>html,body{{margin:0;overflow:hidden;background:{PAPER}}}'
                      f'svg{{display:block;width:{W}px;height:{cao}px}}</style>{svg}')
        for ten, ti_le in ds_png:
            with tempfile.TemporaryDirectory() as tmp:
                trang = Path(tmp) / "so_do.html"
                trang.write_text(trang_html, encoding="utf-8")
                png = GOC / "assets" / f"{ten}.png"
                subprocess.run([tr, "--headless=new", "--disable-gpu", "--hide-scrollbars",
                                f"--force-device-scale-factor={ti_le}", f"--user-data-dir={Path(tmp) / 'hs'}",
                                "--virtual-time-budget=10000", f"--window-size={W},{cao}", f"--screenshot={png}",
                                trang.as_uri()], check=True, capture_output=True, timeout=120)
            print(f"Đã ghi assets/{ten}.png ({W * ti_le}×{cao * ti_le})")


if __name__ == "__main__":
    main()
