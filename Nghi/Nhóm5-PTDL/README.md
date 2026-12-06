# Nhóm 5 PTDL – Trực quan hóa & Phân tích thống kê

```
Nhóm5-PTDL/
├── data/                  # 6 file CSV + data_dictionary.md của Hân (chay_tat_ca.py tự chép vào)
├── src/
│   ├── config.py          # bảng màu, thứ tự, nhãn chỉ số, giao diện biểu đồ
│   ├── data_loader.py     # hàm đọc dữ liệu dùng chung (lọc Q1/2021 → kỳ cuối trong dữ liệu, cột ky)
│   ├── kiem_tra.py        # kiểm tra chất lượng dữ liệu bàn giao
│   ├── ket_qua.py         # cấu trúc + hàm xuất các bảng kết quả
│   ├── thong_ke.py        # thống kê mô tả, xếp hạng, kiểm định, tương quan
│   └── viz.py             # hàm vẽ biểu đồ dùng chung
├── notebooks/             # 01 → 07
├── outputs/               # bảng kết quả CSV + figures/*.png (figures/bao_cao: bộ hình cho báo cáo)
└── QUY_UOC.md             # văn bản quy ước gửi Hân
```

Cài đặt: `py -m pip install -r requirements.txt` ở thư mục gốc dự án. Chạy notebook từ thư mục `notebooks/`,
hoặc chạy cả 7 notebook bằng `py chay_tat_ca.py` ở thư mục gốc.
Xuất PNG lần đầu báo `ChromeNotFoundError` → chạy `plotly_get_chrome` một lần.
