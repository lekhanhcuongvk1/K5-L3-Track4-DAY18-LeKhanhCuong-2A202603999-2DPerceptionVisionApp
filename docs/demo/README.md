# Demo GaugeWatch

**Sinh viên:** Lê Khánh Cường — **MSSV:** 2A202603999

Ba trường hợp dưới đây minh họa cách ứng dụng đọc đồng hồ và đưa ra cảnh báo với khoảng cho phép 20–70. Ảnh đầu vào được sinh từ design-31, tách khỏi các nguồn dùng để huấn luyện và đánh giá. Các hình là bảng kết quả tạo từ phản hồi API của ứng dụng đang chạy cục bộ, không phải ảnh chụp màn hình giao diện.

| Trường hợp | Giá trị thật | Giá trị đọc | Trạng thái |
|---|---:|---:|---|
| Bình thường | 45 | 44.06 | NORMAL |
| Vượt ngưỡng | 90 | 90.82 | HIGH |
| Dưới ngưỡng | 10 | 9.59 | LOW |

![Bình thường](normal.png)

![Vượt ngưỡng](high.png)

![Dưới ngưỡng](low.png)

Để chạy thử, khởi động app theo mục 8 của REPORT.md, mở http://127.0.0.1:8018 và tải các ảnh `input-normal.png`, `input-high.png`, `input-low.png`. Kết quả API được lưu trong `http-results.json`. Giao diện chưa được kiểm tra trực quan trên trình duyệt.
