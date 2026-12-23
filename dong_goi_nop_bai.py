"""
dong_goi_nop_bai.py – Đóng gói bài nộp theo mục 2.4 của đề.

    py dong_goi_nop_bai.py

Tạo 71DAEE10012_<MaLop>_<MaNhom>.zip ở thư mục gốc, gồm:
    BaoCao/          71DAEE10012_Nhom05_BaoCao.docx, .pdf
    Slides/          71DAEE10012_Nhom05_Slides.pptx, .pdf
    Video/           *Video*.mp4 (đặt file video vào thư mục Video/ ở gốc dự án rồi chạy lại;
                     nếu có bản nén trong Video/nen/ thì dùng bản nén)
    MaNguon_DuLieu/  toàn bộ mã nguồn, dữ liệu, kết quả, kiểm thử (bỏ .git, cache, cấu hình cá nhân,
                     PDF báo cáo CAR – tải lại được, chạy --offline không cần)
    71DAEE10012_Nhom05_DanhSachNhom.docx

Trang nộp bài giới hạn 50 MB: ảnh PNG trong MaNguon_DuLieu được nén còn 256 màu khi đưa vào zip
(file gốc trên máy giữ nguyên).
"""
from pathlib import Path
import io
import sys
import zipfile

GOC = Path(__file__).resolve().parent
MA_HP, MA_LOP, MA_NHOM = "71DAEE10012", "261_71DAEE10012_01", "Nhom05"
TEN_ZIP = f"{MA_HP}_{MA_LOP}_{MA_NHOM}.zip"
TIEN_TO = f"{MA_HP}_{MA_NHOM}"
GIOI_HAN_MB = 50

BAO_CAO = [f"BaoCao/{TIEN_TO}_BaoCao.docx", f"BaoCao/{TIEN_TO}_BaoCao.pdf"]
SLIDES = [f"Slides/{TIEN_TO}_Slides.pptx", f"Slides/{TIEN_TO}_Slides.pdf"]
DANH_SACH = f"{TIEN_TO}_DanhSachNhom.docx"

# Thư mục bỏ qua ở mọi cấp
BO_QUA_TEN = {".git", ".claude", "__pycache__", ".ipynb_checkpoints", ".cache", ".venv"}
# Thư mục cấp gốc đã có chỗ riêng trong gói
BO_QUA_GOC = {"BaoCao", "Slides", "Video", "Claude outputs"}
# Đường dẫn bỏ qua (giống .gitignore: PDF nặng, tải lại được từ link trong data/raw/car_bao_cao/*.json)
BO_QUA_DUONG_DAN = ("Han/PTDL_3/data/raw/car_bao_cao/pdf/",)


def bo_qua(rel: Path) -> bool:
    if rel.parts[0] in BO_QUA_GOC or any(p in BO_QUA_TEN for p in rel.parts):
        return True
    s = rel.as_posix()
    if s.startswith(BO_QUA_DUONG_DAN) or s.endswith(".pyc") or rel.name.startswith("~$"):
        return True
    return len(rel.parts) == 1 and (rel.suffix == ".zip" or rel.name == DANH_SACH)


def nen_png(f: Path) -> bytes:
    """Nội dung PNG rút còn 256 màu; trả về bản gốc nếu nén không nhỏ hơn."""
    from PIL import Image

    goc = f.read_bytes()
    with Image.open(io.BytesIO(goc)) as im:
        khong_dither = Image.Dither.NONE
        if im.mode in ("RGBA", "LA", "P"):
            nho = im.convert("RGBA").quantize(256, method=Image.Quantize.FASTOCTREE, dither=khong_dither)
        else:
            nho = im.convert("RGB").quantize(256, dither=khong_dither)
        ra = io.BytesIO()
        nho.save(ra, "PNG", optimize=True)
    return min(goc, ra.getvalue(), key=len)


def main():
    thieu = []
    with zipfile.ZipFile(GOC / TEN_ZIP, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as z:
        for f in BAO_CAO + SLIDES + [DANH_SACH]:
            if (GOC / f).exists():
                z.write(GOC / f, f)
            else:
                thieu.append(f)
        videos = sorted((GOC / "Video" / "nen").glob("*Video*.mp4")) or sorted((GOC / "Video").glob("*Video*.mp4"))
        for v in videos:
            z.write(v, f"Video/{v.name}")
        if not videos:
            thieu.append(f"Video/{TIEN_TO}_Video.mp4")
        so_file = 0
        for f in sorted(GOC.rglob("*")):
            rel = f.relative_to(GOC)
            if f.is_file() and not bo_qua(rel):
                ten = f"MaNguon_DuLieu/{rel.as_posix()}"
                if f.suffix.lower() == ".png":
                    z.writestr(ten, nen_png(f), zipfile.ZIP_DEFLATED)
                else:
                    z.write(f, ten)
                so_file += 1
    mb = (GOC / TEN_ZIP).stat().st_size / 1e6
    print(f"Đã tạo {TEN_ZIP} ({mb:.1f} MB); MaNguon_DuLieu: {so_file} file.")
    if mb >= GIOI_HAN_MB:
        print(f"CẢNH BÁO: vượt giới hạn {GIOI_HAN_MB} MB của trang nộp bài.")
    if thieu:
        print("THIẾU (thêm vào rồi chạy lại):\n  " + "\n  ".join(thieu))
        sys.exit(1)


if __name__ == "__main__":
    main()
