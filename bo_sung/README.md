# Phân tích bổ sung – Nhóm 5

`phan_tich_bo_sung.py` bổ sung ba phân tích dùng trong báo cáo cuối kỳ:

1. **Kiểm định chéo theo thời gian** (walk-forward, cửa sổ mở rộng) trên tập huấn luyện 2021–2024:
   3 fold (2021→2022, 2021–2022→2023, 2021–2023→2024), 3 bộ biến × C ∈ {0,01; 0,1; 1; 10}.
   Tập kiểm tra 2025 chỉ dùng một lần sau khi đã chốt cấu hình.
2. **Kiểm định Chi-bình phương về tính độc lập** (có hiệu chỉnh Yates, kèm Cramér V) giữa
   giá quý sau tăng với (a) quý có sự kiện, (b) nhóm sở hữu.
3. **Phân tích sai số** của mô hình trên năm 2025 theo ngân hàng và theo quý.

Chạy ở thư mục gốc: `py bo_sung/phan_tich_bo_sung.py` (random_state = 42). Đầu ra trong `bo_sung/ket_qua/`.

`ve_hinh_bao_cao.py` vẽ lại 4 hình của báo cáo từ bảng kết quả của nhóm (tăng trưởng nhanh–đều, P/B–ROE,
ma trận nhầm lẫn, phân cụm K-Means + PCA): `py bo_sung/ve_hinh_bao_cao.py` → `bo_sung/ket_qua/hinh_bc_*.png`.
