"""Nhóm D – Kiểm thử đầu vào không hợp lệ: chương trình phải báo lỗi rõ ràng hoặc xử lý an toàn,
không được âm thầm chạy tiếp với dữ liệu sai."""
import numpy as np
import pandas as pd
import pytest

NHOM = "D. Đầu vào không hợp lệ"


def _thu(ham):
    """Chạy ham(); trả về tên lỗi nếu có, hoặc giá trị trả về."""
    try:
        return ("OK", ham())
    except Exception as loi:  # noqa: BLE001 – cần biết mọi loại lỗi để ghi kết quả thực tế
        return (type(loi).__name__, str(loi)[:80])


def test_tc14_quy_chot_khong_hop_le(monkeypatch, ghi):
    from crawler import config
    ket_qua = {}
    for gia_tri in ["2026Q5", "abc", "2027Q1"]:
        monkeypatch.setenv("PTDL_DEN_QUY", gia_tri)
        ket_qua[gia_tri] = _thu(config._ky_cuoi)
    monkeypatch.setenv("PTDL_DEN_QUY", "2026Q3")
    hop_le = _thu(config._ky_cuoi)
    tu_choi = {k: v[0] != "OK" for k, v in ket_qua.items()}
    dat = all(tu_choi.values()) and hop_le == ("OK", pd.Period("2026Q3", freq="Q"))
    ghi("TC14", NHOM, "Tham số --den-quy (PTDL_DEN_QUY) sai định dạng hoặc là quý chưa công bố BCTC phải bị từ chối",
        "PTDL_DEN_QUY = '2026Q5', 'abc', '2027Q1' (quý chưa kết thúc); đối chứng '2026Q3'",
        "Cả 3 giá trị đều báo lỗi rõ ràng, không chạy tiếp; '2026Q3' được chấp nhận",
        "; ".join(f"'{k}' → {v[0] if v[0] != 'OK' else 'chấp nhận ' + str(v[1])}" for k, v in ket_qua.items())
        + f"; '2026Q3' → {hop_le[1]}", dat)
    assert dat


def test_tc15_du_lieu_hong(b4_web, mo_hinh_web, ghi):
    from src.data_loader import doc_tat_ca
    from src.kiem_tra import kiem_tra_du_lieu
    ds = doc_tat_ca(loc_giai_doan=False)
    loi_sach = int((kiem_tra_du_lieu(ds).ket_qua == "LỖI").sum())
    hong = dict(ds)
    b4 = ds["tong_hop"].copy()
    b4.loc[b4.index[5], "roa"] = np.nan                      # 1 ô thiếu ở biến chính
    hong["tong_hop"] = pd.concat([b4, b4.iloc[[0]]], ignore_index=True)   # 1 dòng trùng khóa
    bc = kiem_tra_du_lieu(hong)
    loi = bc[bc.ket_qua == "LỖI"].noi_dung.tolist()
    bat_trung = any("trùng khóa" in x for x in loi)
    bat_thieu = any("ô trống" in x for x in loi)
    thieu_cot = _thu(lambda: mo_hinh_web.huan_luyen(b4_web.drop(columns=["roa"])))
    dat = loi_sach == 0 and bat_trung and bat_thieu and thieu_cot[0] == "KeyError"
    ghi("TC15", NHOM, "Dữ liệu bàn giao bị hỏng (trùng khóa, ô trống, thiếu cột) phải bị phát hiện",
        "Bộ 6 bảng thật; bản hỏng: Bảng 4 thêm 1 dòng trùng và xóa 1 ô ROA; Bảng 4 bỏ cột roa đưa vào mô hình",
        "Bản sạch 0 LỖI; bản hỏng có LỖI 'trùng khóa' và 'ô trống'; thiếu cột roa → KeyError, không huấn luyện",
        f"Bản sạch {loi_sach} LỖI; bản hỏng {len(loi)} LỖI (trùng khóa: {bat_trung}, ô trống: {bat_thieu}); "
        f"thiếu cột → {thieu_cot[0]}", dat)
    assert dat


def test_tc16_mau_khong_du_cho_kiem_dinh(ghi):
    from src.thong_ke import kiem_dinh_hai_nhom
    nho = _thu(lambda: kiem_dinh_hai_nhom([1.0, 2.0], [1.5, 2.5, 3.5, 4.0]))
    a = [2.1, 2.5, 2.9, 3.3, 3.0, 2.7]
    b = [4.0, 4.4, 3.9, 4.8, 5.1, 4.6, 4.2]
    p_goc = kiem_dinh_hai_nhom(a, b)["p_value"]
    p_nan = kiem_dinh_hai_nhom(a + [np.nan], b + [np.nan, np.nan])["p_value"]
    dat = nho[0] == "ValueError" and np.isclose(p_goc, p_nan)
    ghi("TC16", NHOM, "Kiểm định với nhóm dưới 3 quan sát phải báo lỗi; giá trị trống bị bỏ qua đúng cách",
        "Nhóm 1 có 2 quan sát; cặp mẫu 6–7 quan sát có và không có thêm NaN",
        "ValueError với nhóm 2 quan sát; p-value như nhau khi thêm NaN",
        f"Nhóm 2 quan sát → {nho[0]} ({nho[1]}); p không NaN = {p_goc:.3e}, có NaN = {p_nan:.3e}", dat)
    assert dat


@pytest.mark.parametrize("ma, tieu_de", [("a", None), ("b", ""), ("c", np.nan), ("d", 12345)])
def test_tc17_tieu_de_trong_hoac_sai_kieu(ma, tieu_de, ghi):
    from crawler import events
    kq_phan_loai = _thu(lambda: events.classify(tieu_de))
    kq_sai_ma = _thu(lambda: events.is_off_target("ACB", tieu_de))
    dat = kq_phan_loai == ("OK", None) and kq_sai_ma[0] == "OK"
    ghi(f"TC17{ma}", NHOM, "Tiêu đề tin trống hoặc không phải chuỗi không làm dừng bước phân loại",
        f"tieu_de = {tieu_de!r}" + (" (ô trống khi đọc CSV)" if ma == "c" else ""),
        "classify() trả None; is_off_target() chạy không lỗi",
        f"tieu_de = {tieu_de!r}: classify → {kq_phan_loai[0] if kq_phan_loai[0] != 'OK' else kq_phan_loai[1]}; "
        f"is_off_target → {kq_sai_ma[0] if kq_sai_ma[0] != 'OK' else kq_sai_ma[1]}", dat)
    assert dat
