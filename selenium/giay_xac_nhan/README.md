# Selenium - Giấy xác nhận (TV5 - Khánh Ngọc)

Chạy web trước (`php artisan serve`), sau đó mở cửa sổ PowerShell thứ hai tại thư mục dự án:

```powershell
cd selenium\giay_xac_nhan
python -m pip install -r requirements.txt
python -m pytest -v
```

Ảnh từng test case và `ket_qua.csv` nằm trong `selenium/artifacts/giay_xac_nhan`.
Kết quả mong đợi: 40 PASS, 1 FAIL (TC22 là lỗi của web, xem báo cáo lỗi BUG-01).
