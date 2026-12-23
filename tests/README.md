# Kiểm thử phần mềm – Nhóm 5

Bộ kiểm thử tự động (pytest) cho quy trình phân tích: xử lý dữ liệu, tính đúng của phép tính,
đầu ra mô hình và đầu vào không hợp lệ. Mỗi ca ghi lại dữ liệu kiểm thử, kết quả mong đợi,
kết quả thực tế và trạng thái ĐẠT / KHÔNG ĐẠT.

## Cài đặt

```powershell
py -m pip install -r requirements.txt
py -m pip install pytest
```

## Chạy

Ở thư mục gốc dự án:

```powershell
py tests/chay_kiem_thu.py --lan 2     # chạy bộ kiểm thử, ghi tests/ket_qua/ket_qua_kiem_thu_lan2.csv
py tests/chay_kiem_thu.py --chi-ve    # chỉ tổng hợp và vẽ lại biểu đồ từ các file kết quả đã có
py -m pytest tests -q                 # chạy nhanh, không vẽ
```

Bộ kiểm thử đọc dữ liệu đã chốt của báo cáo (Q1/2021–Q3/2026, giá đến 14/11/2026) trong
`Han/PTDL_3/data/output/`, không tải dữ liệu mới, không ghi đè file của các khâu.

## Danh sách ca kiểm thử

| Mã | Nhóm | Nội dung |
|---|---|---|
| TC01–TC05 | A. Xử lý dữ liệu | lưới 8 NH × 23 quý, giá trị thiếu, nhất quán giữa các bảng, phân loại tin, gộp tin trùng |
| TC06–TC09 | B. Tính đúng phép tính | ROA/ROE/NIM/LDR, lợi suất và nhãn theo mốc +45 ngày, chọn kiểm định, P/B – P/E |
| TC10–TC13 | C. Đầu ra mô hình | tái lập logistic, chống rò rỉ, nạp file .pkl, K-Means/PCA |
| TC14–TC17 | D. Đầu vào không hợp lệ | quý chốt sai, dữ liệu hỏng, mẫu quá nhỏ, tiêu đề trống |

## Kết quả và bản vá

- Lần 1 (mã gốc): 15/20 lượt chạy đạt (17 ca, TC17 có 4 dạng đầu vào); 4 lỗi được ghi ở `nhat_ky_loi.csv` (L07–L10).
- `ban_va_loi.patch`: sửa 4 lỗi trên (21 dòng thêm, 6 dòng bớt, 5 file). **Mã trong gói này đã áp dụng sẵn bản vá**, không cần làm gì thêm.
- Lần 2 (sau khi áp dụng bản vá): 20/20 lượt chạy đạt.
- Muốn xem lại kết quả lần 1 trên mã gốc, gỡ bản vá ở thư mục gốc, chạy xong thì áp dụng lại:

  ```powershell
  git apply -R tests/ban_va_loi.patch
  py tests/chay_kiem_thu.py --lan 1
  git apply tests/ban_va_loi.patch
  ```

- `nhat_ky_loi.csv`: 10 lỗi của dự án (6 lỗi nhóm phát hiện trong quá trình làm, 4 lỗi do bộ kiểm thử phát hiện),
  mỗi lỗi có mức độ, nguyên nhân, cách sửa, kết quả kiểm thử lại và minh chứng.

Môi trường chạy kết quả trong `ket_qua/`: Python 3.13, pandas 3.0.5, NumPy 2.5.3, SciPy 1.18.1, scikit-learn 1.9.1.
