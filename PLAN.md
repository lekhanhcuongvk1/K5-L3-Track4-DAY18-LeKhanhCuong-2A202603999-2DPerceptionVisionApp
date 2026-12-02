# GaugeWatch — kế hoạch theo checkpoint

**Sinh viên:** Lê Khánh Cường — **MSSV:** 2A202603999

**Hình thức:** Cá nhân

Phạm vi: đọc đồng hồ một kim thang 0–100 từ ảnh tổng hợp gần chính diện, sau đó cảnh báo theo khoảng người dùng đặt. Việc đánh giá hiện giới hạn ở dữ liệu tổng hợp.

Python chạy trong venv ngoài repo: `%TEMP%/ai20k-day18-gaugewatch` (tránh đường dẫn Windows quá dài).

| Checkpoint | Triển khai | Bằng chứng hoàn thành |
|---|---|---|
| 1 — Ý tưởng và metric | Người vận hành mô phỏng cần đọc giá trị và phát hiện ngoài khoảng. Mục tiêu MAE ≤ 5 đơn vị trên 0–100; báo thêm tỷ lệ sai số ≤ 5 và độ đúng cảnh báo. | REPORT mục 1; cấu hình cố định |
| 2 — Dữ liệu | Render mặt đồng hồ, kim, nền, nhiễu và độ mờ bằng code. Mỗi nguồn là một cấu hình thiết kế/buổi render, có ID và seed. | dataset/manifest.csv; data card |
| 3 — Nhãn và split | Nhãn là giá trị điều khiển kim khi render. Chia nguồn trước sinh ảnh, không dùng metadata nhãn làm đầu vào model. Kiểm nguồn, hash ảnh, phạm vi nhãn và xuất contact sheet test. | docs/data-audit.json; docs/test-contact-sheet.jpg |
| 4 — Train và val | Trích đặc trưng cường độ theo hướng kim từ pixel; train mô hình hồi quy có giám sát. Chỉ dùng val để chọn cấu hình. | models/final.joblib; docs/train-log.csv; models/selection.json |
| 5 — Đo test và app | Khóa model và cấu hình trước đo test. Lưu dự đoán từng ảnh, MAE, tỷ lệ trong dung sai, độ đúng cảnh báo. Phân tích các lỗi thật; app Flask nhận ảnh và cho đặt ngưỡng. | docs/test-metrics.txt; docs/test-predictions.csv; docs/errors/ |
| 6 — Demo và nộp | Chạy app thật, tạo demo từ kết quả suy luận thật; viết đủ 8 mục REPORT và lệnh tái lập. Chạy kiểm tra định dạng, kiểm chức năng và toàn bộ file nộp. | docs/demo/; REPORT.md; verify.py đạt |

Các chặng được đối chiếu với CHECKPOINTS.md. Thời gian thực hiện phụ thuộc cấu hình máy; kết quả đánh giá được lưu kèm log và cấu hình để có thể kiểm tra lại.

## Tiến độ thực tế

- [x] CP1: chốt phạm vi và mục tiêu MAE ≤ 5.
- [x] CP2: sinh 960 ảnh từ 24 nguồn; lưu manifest và license.
- [x] CP3: chia 640/160/160 theo nguồn; kiểm hash/nhãn và xem contact sheet test.
- [x] CP4: fit Ridge trên train; chọn 1/9 cấu hình theo val, lưu weights và hash.
- [x] CP5: đo test cấu hình đã khóa; MAE 0.549718, cảnh báo đúng 159/160; API app và test chức năng đạt.
- [x] CP6: viết REPORT, lưu demo từ HTTP thật, khóa dependency và kiểm định dạng.
- [ ] Kiểm tra trực quan giao diện trên trình duyệt và bổ sung ảnh chụp màn hình. Demo hiện gồm ảnh đầu vào và kết quả suy luận qua HTTP.
- [ ] Commit/push và nộp LMS: chưa thực hiện.
