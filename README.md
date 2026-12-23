# Nhóm 5 – Phân tích tài chính 8 ngân hàng niêm yết

8 ngân hàng (VCB, BID, CTG, TCB, MBB, ACB, STB, VPB), dữ liệu từ Q1/2021 đến quý gần nhất đã qua hạn
công bố BCTC (cuối quý + 45 ngày). Sản phẩm cuối: bản tin web **UpBank!** (Streamlit).

| Thư mục | Phụ trách | Nội dung |
|---|---|---|
| `Han/PTDL_3/` | Nguyễn Ngọc Mai Hân | Thu thập & làm sạch → 6 bảng CSV (`data/output/`) |
| `Nghi/Nhóm5-PTDL/` | Hoàng Ngọc Gia Nghi | Thống kê, trực quan (notebook 01–07) → `outputs/` |
| `Quan/dataset_nhom5/` | Hoàng Mạnh Quân | Logistic Regression, K-Means, PCA → `outputs/` |
| `dashboard/` | Nguyễn Ngọc Mai Hân | Web bản tin (đọc dữ liệu + kết quả của cả nhóm) |
| `bo_sung/` | Hoàng Mạnh Quân | Kiểm định chéo, Chi-bình phương, phân tích sai số, vẽ hình báo cáo → `ket_qua/` |
| `tests/` | Cả nhóm | Bộ kiểm thử pytest 17 ca (20 lượt), nhật ký lỗi, kết quả hai lần chạy → `ket_qua/` |
| `chay_tat_ca.py` | Nguyễn Ngọc Mai Hân | Một lệnh chạy lại toàn bộ dự án, từ thu thập đến web |
| `dong_goi_nop_bai.py` | Nguyễn Ngọc Mai Hân | Đóng gói file ZIP nộp bài |

Sơ đồ kiến trúc (các tầng của hệ thống): `dashboard/assets/so_do_kien_truc.png`.
Sơ đồ quy trình phân tích dữ liệu (luồng xử lý, cổng kiểm tra, và đầu vào · phương pháp · công nghệ · đầu ra của từng bước): `dashboard/assets/so_do_quy_trinh.png` (bản gọn, chỉ luồng xử lý và công nghệ: `so_do_quy_trinh_gon.png`) – vẽ lại bằng `py dashboard/ve_so_do.py` khi đổi bước.

## Cài đặt (một lần)

Python 3.12 trở lên. Trên Windows dùng `py`, trên macOS/Linux thay bằng `python3`.

```powershell
py -m pip install -r requirements.txt
py -m pip install pytest                       # chỉ cần khi chạy kiểm thử
```

`requirements.txt` ghi phiên bản tối thiểu. Kết quả trong báo cáo chạy bằng Python 3.13, pandas 3.0.5, NumPy 2.5.3,
SciPy 1.18.1, scikit-learn 1.9.1.

## Chạy

Ở thư mục gốc:

```powershell
py chay_tat_ca.py --mo-web                     # thu thập tới quý mới nhất -> thống kê -> ML -> cập nhật web, rồi mở web
py chay_tat_ca.py --offline                    # không tải lại, dùng cache trong Han/PTDL_3/data/raw (vd sau khi sửa data/manual)
py chay_tat_ca.py --den-quy 2026Q3 --gia-den 2026-11-14 --offline   # tái lập đúng bộ dữ liệu hiện tại (Q1/2021–Q3/2026, giá đến 14/11/2026)
```

Sau đó, nếu cần tạo lại phần bổ sung của báo cáo và chạy kiểm thử:

```powershell
py bo_sung/phan_tich_bo_sung.py                # kiểm định chéo, Chi-bình phương, phân tích sai số
py bo_sung/ve_hinh_bao_cao.py                  # vẽ lại hình của báo cáo
py tests/chay_kiem_thu.py --lan 2              # kiểm thử: 20/20 lượt đạt
```

Tham số: `--den-quy` là quý cuối của bộ dữ liệu, `--gia-den` là ngày cuối lấy giá, `--offline` chỉ dùng phản hồi gốc đã lưu.
Seed: mọi mô hình dùng `random_state = 42`.

Chỉ mở web, không chạy lại gì:

```powershell
cd dashboard
streamlit run app.py
```

Bước nào lỗi thì `chay_tat_ca.py` dừng ở đó, web giữ nguyên bản cũ. Chi tiết từng phần: README trong từng thư mục.

## Nguồn dữ liệu

Tải lần cuối ngày 14/11/2026; phản hồi gốc lưu trong `Han/PTDL_3/data/raw/` nên chạy lại không cần mạng.

| Dữ liệu | Nguồn |
|---|---|
| BCTC quý, NPL, giá cổ phiếu, sự kiện quyền | API công khai của VNDirect (https://dstock.vndirect.com.vn) |
| Tin tức, công bố thông tin | CafeF (https://cafef.vn) |
| CAR ngày 31/12 | Báo cáo tỷ lệ an toàn vốn của từng ngân hàng, bản PDF lưu trên Vietstock (https://finance.vietstock.vn) |

Cách tải và đường dẫn từng API: `Han/PTDL_3/README.md`. File PDF báo cáo CAR không kèm trong gói nộp vì nặng;
link tải nằm trong `Han/PTDL_3/data/raw/car_bao_cao/*.json`.

## Rà soát thủ công

Tin bị phân loại sai, sự kiện thiếu, số CAR sai được sửa bằng các file CSV trong `Han/PTDL_3/data/manual/`
(mỗi dòng có link nguồn và lý do). Sửa xong chạy `py chay_tat_ca.py --offline`. Sự kiện từ năm 2026 trở đi
chưa được rà soát tay.

## Nhánh

- `main`: bản dùng cho báo cáo, dữ liệu Q1/2021 → quý mới nhất (báo cáo chốt ở Q3/2026, tái lập bằng lệnh ở mục Chạy).
- `ban-2021-2025` (tag `ban-on-dinh-2021-2025`): bản cũ, dữ liệu Q1/2021–Q4/2025; không còn dùng cho báo cáo.
