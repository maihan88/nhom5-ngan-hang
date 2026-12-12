"""
conftest.py – Cấu hình chung cho bộ kiểm thử của Nhóm 5.

- Thêm đường dẫn tới mã của 3 khâu (Hân: Han/PTDL_3/crawler, Nghi: Nghi/Nhóm5-PTDL/src,
  Quân: Quan/dataset_nhom5/src) để kiểm thử gọi đúng các hàm nhóm đã viết.
- Chốt kỳ dữ liệu của báo cáo (Q1/2021–Q3/2026, giá đến 14/11/2026) trước khi nạp mã thu thập.
- Fixture `ghi` lưu dữ liệu kiểm thử, kết quả mong đợi, kết quả thực tế của từng ca; khi chạy xong,
  toàn bộ được ghi ra tests/ket_qua/ket_qua_kiem_thu_lan<LAN_CHAY>.csv cùng trạng thái ĐẠT / KHÔNG ĐẠT.
"""
import csv
import importlib.util
import os
import sys
from datetime import datetime
from pathlib import Path

import pandas as pd
import pytest

GOC = Path(__file__).resolve().parents[1]
os.environ.setdefault("PTDL_DEN_QUY", "2026Q3")
os.environ.setdefault("PTDL_GIA_DEN", "2026-11-14")
os.environ.setdefault("MPLBACKEND", "Agg")
for p in [GOC / "Han" / "PTDL_3", GOC / "Nghi" / "Nhóm5-PTDL", GOC / "Quan" / "dataset_nhom5" / "src"]:
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

THU_MUC_DU_LIEU = GOC / "Han" / "PTDL_3" / "data" / "output"
THU_MUC_KQ_QUAN = GOC / "Quan" / "dataset_nhom5" / "outputs" / "tables"
KET_QUA = Path(__file__).resolve().parent / "ket_qua"
KEY = ["ma_nh", "quy", "nam"]


def nap_module(ten, duong_dan):
    """Nạp một file .py theo đường dẫn (tránh trùng tên gói `src` giữa thư mục của Nghi và dashboard)."""
    spec = importlib.util.spec_from_file_location(ten, duong_dan)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


@pytest.fixture(scope="session")
def bang():
    ten = ["bang1_tai_chinh_quy", "bang2a_gia_ngay", "bang2b_gia_quy",
           "bang3a_su_kien_chi_tiet", "bang3b_su_kien_quy", "bang4_tong_hop"]
    return {t: pd.read_csv(THU_MUC_DU_LIEU / f"{t}.csv") for t in ten}


@pytest.fixture(scope="session")
def b4_web():
    """Bảng 4 đọc đúng như web: dashboard/web/du_lieu.py dùng data_loader.doc_tong_hop (thêm cột ky, ky_so, ...)."""
    from src.data_loader import doc_tong_hop
    return doc_tong_hop()


@pytest.fixture(scope="session")
def mo_hinh_web():
    return nap_module("mo_hinh_web", GOC / "dashboard" / "web" / "mo_hinh.py")


_BAN_GHI = {}


@pytest.fixture
def ghi(request):
    def _ghi(ma, nhom, mo_ta, du_lieu, mong_doi, thuc_te, dat):
        _BAN_GHI.setdefault(request.node.nodeid, {}).update(
            ma_ca=ma, nhom=nhom, mo_ta=mo_ta, du_lieu_kiem_thu=du_lieu,
            ket_qua_mong_doi=mong_doi, ket_qua_thuc_te=thuc_te)
        return dat
    return _ghi


def pytest_runtest_logreport(report):
    if report.when == "call" or (report.when == "setup" and report.outcome != "passed"):
        rec = _BAN_GHI.setdefault(report.nodeid, {})
        rec["trang_thai"] = "ĐẠT" if report.outcome == "passed" else "KHÔNG ĐẠT"
        rec["thoi_gian_s"] = round(report.duration, 3)
        if report.outcome != "passed":
            dong = [d for d in str(report.longrepr).splitlines() if d.strip()]
            rec["thong_bao_loi"] = (dong[-1] if dong else "")[:300]


def pytest_sessionfinish(session, exitstatus):
    if not _BAN_GHI:
        return
    KET_QUA.mkdir(parents=True, exist_ok=True)
    lan = os.environ.get("LAN_CHAY", "1")
    cot = ["lan_chay", "thoi_diem", "ma_ca", "nhom", "mo_ta", "du_lieu_kiem_thu", "ket_qua_mong_doi",
           "ket_qua_thuc_te", "trang_thai", "thoi_gian_s", "thong_bao_loi", "nodeid"]
    luc = datetime.now().strftime("%Y-%m-%d %H:%M")
    with open(KET_QUA / f"ket_qua_kiem_thu_lan{lan}.csv", "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=cot)
        w.writeheader()
        for nodeid, rec in sorted(_BAN_GHI.items(), key=lambda kv: kv[1].get("ma_ca", kv[0])):
            w.writerow({"lan_chay": lan, "thoi_diem": luc, "nodeid": nodeid,
                        **{k: rec.get(k, "") for k in cot if k not in ("lan_chay", "thoi_diem", "nodeid")}})
