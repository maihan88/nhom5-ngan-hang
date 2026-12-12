"""Nhóm C – Kiểm thử đầu ra mô hình (hồi quy logistic, chống rò rỉ, file mô hình, phân cụm)."""
import json

import numpy as np
import pandas as pd

from conftest import GOC, THU_MUC_KQ_QUAN

NHOM = "C. Đầu ra mô hình"


def test_tc10_tai_lap_logistic(b4_web, mo_hinh_web, ghi):
    kq = mo_hinh_web.huan_luyen(b4_web)
    web = kq["danh_gia"].set_index("mo_hinh")[["Accuracy", "F1", "ROC-AUC"]]
    quan = pd.read_csv(THU_MUC_KQ_QUAN / "model_comparison.csv").set_index("Model")[["Accuracy", "F1", "ROC-AUC"]]
    lech = float(np.abs(web.loc[quan.index] - quan).to_numpy().max())
    p = kq["du_doan_test"].xac_suat
    dat = lech < 1e-4 and p.between(0, 1).all() and len(kq["du_doan_test"]) == 3 * 32 and kq["n_train"] == 128
    ghi("TC10", NHOM, "Mô hình logistic trên web tái lập đúng kết quả của khâu học máy",
        "Bảng 4; huấn luyện 2021–2024 (128 dòng), kiểm tra 2025 (32 dòng); so với model_comparison.csv của Quân",
        "Accuracy, F1, AUC của 4 mô hình lệch < 0,0001; xác suất trong [0; 1]; 96 dự đoán (3 mô hình × 32)",
        f"Lệch lớn nhất {lech:.1e}; xác suất trong [{p.min():.3f}; {p.max():.3f}]; "
        f"{len(kq['du_doan_test'])} dự đoán; train {kq['n_train']} dòng", dat)
    assert dat


def test_tc11_chong_ro_ri(b4_web, mo_hinh_web, ghi):
    b4 = b4_web
    kq = mo_hinh_web.huan_luyen(b4)
    so_mau_scaler = {ten: int(m.named_steps["preprocess"].named_transformers_["financial"].n_samples_seen_)
                     for ten, m in kq["mo_hinh"].items()}
    bien = {b for ds in mo_hinh_web.MO_HINH.values() for b in ds}
    cam = {"xu_huong_quy_sau", "ty_suat_sinh_loi_quy_sau", "pe", "pb"} & bien
    d = kq["du_lieu"]
    q3 = d[d.quy == "Q3"].set_index(["ma_nh", "nam"]).car
    q4 = d[d.quy == "Q4"]
    car_dung = all(np.isclose(r.car, q3.loc[(r.ma_nh, r.nam)]) for r in q4.itertuples())
    nam_test = set(kq["du_doan_test"].nam.unique())
    dat = set(so_mau_scaler.values()) == {128} and not cam and car_dung and nam_test == {2025}
    ghi("TC11", NHOM, "Chống rò rỉ: chuẩn hóa chỉ học từ tập huấn luyện; không dùng biến tương lai; CAR quý 4 lấy số quý 3",
        f"3 pipeline logistic; danh sách biến của 3 mô hình; {len(q4)} dòng quý 4 trong bản dữ liệu dự báo",
        "StandardScaler thấy đúng 128 mẫu; 0 biến bị cấm; mọi CAR quý 4 = CAR quý 3 cùng năm; tập kiểm tra chỉ năm 2025",
        f"Số mẫu scaler {sorted(set(so_mau_scaler.values()))}; biến bị cấm {sorted(cam) or 'không có'}; "
        f"CAR Q4 = Q3: {car_dung}; năm kiểm tra {sorted(nam_test)}", dat)
    assert dat


def test_tc12_file_mo_hinh_pkl(b4_web, mo_hinh_web, ghi):
    import sklearn
    b4 = b4_web
    thu_muc = GOC / "dashboard" / "mo_hinh"
    tt = json.loads((thu_muc / "thong_tin.json").read_text(encoding="utf-8"))
    van_tay_khop = tt["van_tay_du_lieu"] == mo_hinh_web.van_tay_du_lieu(b4)
    kq = mo_hinh_web.nap_hoac_huan_luyen(b4, thu_muc)
    goc = mo_hinh_web.huan_luyen(b4)
    lech = float(np.abs(kq["danh_gia"][["Accuracy", "F1", "ROC-AUC"]].to_numpy()
                        - goc["danh_gia"][["Accuracy", "F1", "ROC-AUC"]].to_numpy()).max())
    cung_phien_ban = tt["scikit_learn"] == sklearn.__version__
    nguon_dung = ("nạp từ file .pkl" in kq["nguon"]) if cung_phien_ban else ("scikit-learn" in kq["nguon"])
    dat = van_tay_khop and lech < 1e-9 and nguon_dung
    ghi("TC12", NHOM, "Nạp mô hình .pkl: kiểm tra dấu vân tay dữ liệu, tự huấn luyện lại khi khác phiên bản scikit-learn",
        f"dashboard/mo_hinh (xuất bằng scikit-learn {tt['scikit_learn']}); máy kiểm thử dùng {sklearn.__version__}",
        "Vân tay khớp dữ liệu hiện tại; nếu khác phiên bản thì huấn luyện lại và ghi rõ lý do; kết quả = huấn luyện mới",
        f"Vân tay khớp: {van_tay_khop}; nguồn: “{kq['nguon']}”; lệch chỉ số {lech:.1e}", dat)
    assert dat


def test_tc13_phan_cum(b4_web, mo_hinh_web, ghi):
    kq = mo_hinh_web.phan_nhom(b4_web)
    sil = float(kq["chon_k"].set_index("K").loc[2, "Silhouette"])
    d = kq["du_lieu"]
    nhom_nh = d.groupby("ma_nh").nhom.agg(lambda s: "".join(sorted(set(s))))
    tach = set(nhom_nh[nhom_nh == nhom_nh["TCB"]].index) == {"TCB", "VPB"} and nhom_nh.str.len().max() == 1
    pv = [round(float(x), 4) for x in kq["phuong_sai"]]
    dat = kq["k"] == 2 and abs(sil - 0.4261) < 1e-3 and tach and pv == [0.4736, 0.3221]
    ghi("TC13", NHOM, "K-Means và PCA tái lập: chọn K theo Silhouette, hai cụm và phương sai giải thích như báo cáo",
        "6 chỉ số chuẩn hóa của 184 ngân hàng–quý; K = 2…6; random_state = 42",
        "K = 2, Silhouette ≈ 0,426; TCB và VPB thành một cụm riêng, không ngân hàng nào đổi cụm; PC1, PC2 = 0,4736; 0,3221",
        f"K = {kq['k']}, Silhouette = {sil:.4f}; cụm riêng TCB–VPB: {tach}; PC1, PC2 = {pv}", dat)
    assert dat
