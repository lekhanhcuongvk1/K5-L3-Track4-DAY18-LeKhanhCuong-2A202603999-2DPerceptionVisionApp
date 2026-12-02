# GaugeWatch — Đọc đồng hồ kim và cảnh báo theo ngưỡng

**Sinh viên:** Lê Khánh Cường

**MSSV:** 2A202603999

**Học phần:** K5 · L3 · Track 4 · Day 18

**Hình thức:** Cá nhân

## 1. Ý tưởng

Việc đọc đồng hồ kim bằng mắt có thể mất thời gian khi phải kiểm tra nhiều lần. GaugeWatch được xây dựng để thử nghiệm cách đọc tự động một đồng hồ tròn, một kim, có thang đo từ 0 đến 100. Ứng dụng nhận ảnh gần chính diện, ước lượng giá trị rồi đối chiếu với khoảng cho phép để báo dưới ngưỡng, bình thường hoặc vượt ngưỡng.

Mục tiêu đánh giá là sai số tuyệt đối trung bình (MAE) không quá 5 đơn vị trên tập test tổng hợp. Ngoài sai số đọc, báo cáo xét tỷ lệ dự đoán trong dung sai 5 đơn vị và độ chính xác của cảnh báo với khoảng mặc định 20–70. Phạm vi bài làm là mô phỏng; khả năng sử dụng trên đồng hồ thực tế chưa được kiểm chứng.

## 2. Dữ liệu (data card)

Toàn bộ 960 ảnh RGB 192×192 do `gauge/data.py` sinh, không tải ảnh hoặc dataset người khác. Có 24 nguồn thiết kế, mỗi nguồn 40 ảnh. Mỗi nguồn có màu nền, sắc mặt số, màu/độ dày kim, độ mờ, nhiễu và ánh sáng xác định bằng seed. Mỗi ảnh có giá trị riêng và lệch tâm tối đa 2 pixel. Thang đo chung từ góc 135° đến 405° trong tọa độ ảnh.

Chia nguồn trước khi render: design-00…15 cho train (640), design-16…19 cho val (160), design-20…23 cho test (160). Không nguồn giao nhau, không hash ảnh trùng. Các nguồn vẫn dùng chung renderer và hình học mặt số: đây là test kiểu thiết kế mới trong cùng miền synthetic, không tương đương ảnh thực độc lập.

Nhãn được lấy từ giá trị dùng để vẽ kim và lưu cùng ảnh trong `dataset/manifest.csv`, nên không cần gán nhãn thủ công. Chương trình kiểm tra miền giá trị, nguồn dữ liệu và mã băm ảnh; kết quả nằm trong `docs/data-audit.json`. Bảng ảnh tổng hợp tại `docs/test-contact-sheet.jpg` chứa đủ 160 ảnh test để đối chiếu hướng kim với nhãn. Việc rà soát được thực hiện trên bảng ảnh này, chưa kiểm từng ảnh ở độ phân giải gốc. Nhãn test không được dùng để điều chỉnh mô hình sau đánh giá.

Ảnh và bảng nhãn được tạo trong dự án, công bố theo CC0-1.0 tại `dataset/LICENSE.txt`. Bộ dữ liệu không chứa khuôn mặt, biển số hay thông tin cá nhân và không sử dụng ảnh tải từ bên ngoài. Các thư viện được sử dụng theo giấy phép tương ứng.

## 3. Model và train

Dùng thị giác cổ điển kết hợp hồi quy Ridge có giám sát, không dùng mạng pretrained. `gauge/model.py` chuyển grayscale và resize 192×192, đo cường độ tối theo 541 hướng từ 135° đến 405°, tìm đỉnh tín hiệu kim. Trung bình ba tia lệch ngang một pixel để giảm nhạy với kim mảnh. Đầu vào Ridge chỉ là góc trích từ pixel, không gồm tên file, nguồn hoặc nhãn.

Mô hình được huấn luyện trên 640 cặp đặc trưng–giá trị của tập train. Ba dải bán kính được kết hợp với ba giá trị alpha, tạo thành chín cấu hình cùng đánh giá trên 160 ảnh val. Kết quả lưu trong `docs/train-log.csv`. Cấu hình được chọn dùng dải 0.35–0.68 bán kính và alpha=100, đạt MAE trên val là 0.533721. Dải này giữ đoạn kim dài và tránh phần lớn vạch chia. Thay đổi alpha chỉ tạo chênh lệch nhỏ; khác biệt chủ yếu đến từ vùng lấy đặc trưng.

Train CPU Windows Python 3.11 trong venv ngoài repo, khoảng 3.10 giây (không gồm cài đặt/sinh ảnh). Hệ số học 0.372604, intercept −50.582883. Weights `models/final.joblib`; cấu hình và hash khóa trước test ở `models/selection.json`. Phiên bản thư viện: `requirements-lock.txt`; môi trường: `docs/environment.json`.

## 4. Đo trung thực

Kết quả test: MAE = 0.549718

Đo một lượt cấu hình cuối trên 160 ảnh từ bốn nguồn test riêng, sau khi chọn bằng val. Không sửa model sau phép đo. Hash model được kiểm với cấu hình đã khóa. Log `docs/test-metrics.txt`, JSON `docs/test-metrics.json`, dự đoán từng ảnh `docs/test-predictions.csv`.

| Chỉ số | Kết quả |
|---|---:|
| MAE trên thang 0–100 | 0.549718 |
| Sai số ≤ 5 đơn vị | 160/160 = 100% |
| Đúng cảnh báo, khoảng 20–70 | 159/160 = 99.375% |
| Sai số lớn nhất | 1.511271 |
| MAE baseline luôn đoán trung bình train | 23.680005 |
| Suy luận trung bình | 1.36 ms/ảnh |

Thời gian suy luận chỉ gồm trích đặc trưng và dự đoán, chưa tính đọc file, truyền HTTP hay hiển thị giao diện. Khoảng 20–70 được chọn trước khi đo test để minh họa chức năng cảnh báo. Giá trị bằng ngưỡng được xếp vào trạng thái bình thường (NORMAL).

Không có ảnh sai quá dung sai 5. Dưới đây là ba sai số số học lớn nhất, bao gồm toàn bộ một lỗi cảnh báo:

1. `s20_008`: thật 35.5095, đoán 33.9983, sai số 1.5113. Kim xanh lệch tâm và lấy mẫu pixel có thể làm hướng tối nhất lệch; đây là giả thuyết từ ảnh và thuật toán, chưa có thí nghiệm tách nguyên nhân. Trạng thái vẫn NORMAL.

![Sai số lớn nhất](docs/errors/error-1.png)

2. `s22_032`: thật 57.8053, đoán 56.5408, sai số 1.2644. Kim đen có bề rộng hữu hạn nên nhiều hướng cùng có tín hiệu cao; chọn đỉnh rời rạc có thể gây thiên lệch. Trạng thái vẫn NORMAL.

![Sai số thứ hai](docs/errors/error-2.png)

3. `s22_001`: thật 19.1799 (LOW), đoán 20.3982 (NORMAL), sai số 1.2183. Sai số nhỏ nhưng làm mất cảnh báo ở sát ngưỡng 20. Đây là toàn bộ một lỗi cảnh báo quan sát được. Không sửa ngưỡng/model sau khi thấy lỗi này.

![Lỗi cảnh báo gần ngưỡng](docs/errors/error-3.png)

Giới hạn: chỉ bốn nguồn test, chung renderer, không phối cảnh mạnh hay che khuất. 100% trong dung sai trên synthetic không chứng minh kết quả trên ảnh thực. Ảnh cùng nguồn tương quan, không diễn giải 160 ảnh là 160 môi trường độc lập.

## 5. App

App Flask tại `http://127.0.0.1:8018`. Tải ảnh mặt đồng hồ gần vuông, cắt sát mặt số, chọn ngưỡng thấp/cao và bấm Đọc đồng hồ. Model đọc ảnh, luật so sánh tạo quyết định. Kiểm file ảnh, kích thước, tỷ lệ ảnh và khoảng ngưỡng. Chưa có bộ phát hiện ngoài miền: ảnh không phải đồng hồ vẫn có thể trả về số sai.

Demo: docs/demo/

Ba thẻ `normal.png`, `high.png`, `low.png` trong thư mục demo được tạo từ HTTP request thật tới app local, không phải screenshot UI. Đầu vào design-31 ngoài tập đánh giá, lưu `input-*.png`; kết quả chi tiết `docs/demo/http-results.json`. Lần lượt trả về 44.06/NORMAL, 90.82/HIGH, 9.59/LOW. Xem `docs/demo/README.md` để thử lại.

Toàn bộ 13 kiểm tra tự động đã đạt, bao gồm suy luận qua HTTP, thay đổi quyết định khi đổi ngưỡng, xử lý ảnh hỏng và ngưỡng không hợp lệ, kiểm tra tách nguồn, so sánh với baseline và kiểm định dạng bài nộp. Nhật ký nằm trong `docs/checks.txt`. Phần kiểm thử hiện tập trung vào API và xử lý dữ liệu; giao diện chưa được kiểm tra trực quan trên trình duyệt. Ứng dụng chạy cục bộ trên địa chỉ loopback, chưa triển khai công khai.

## 6. Thử nghiệm thêm (tuỳ chọn)

Chín cấu hình được so sánh trên cùng tập val. MAE tốt nhất của dải 0.22–0.55 là 0.685022; dải 0.28–0.62 là 0.595534; dải 0.35–0.68 là 0.533721. Kết quả đầy đủ nằm trong `docs/train-log.csv`. Tập test chỉ dùng để đánh giá cấu hình cuối. Baseline dự đoán hằng số bằng trung bình nhãn train giúp kiểm tra mức cải thiện so với cách đoán không sử dụng ảnh.

## 7. Hạn chế và bước tiếp

Model phụ thuộc tâm, tỷ lệ mặt số và thang 0–100 đã biết. Chưa tự đọc chữ để hiểu thang đo, chưa tìm đồng hồ trong ảnh rộng, không hỗ trợ nhiều kim hoặc dữ liệu thực. Sai số thấp một phần do hình học đơn giản và đặc trưng thiết kế riêng cho renderer.

Bước tiếp theo là bổ sung ảnh thực có quyền sử dụng, chia dữ liệu theo thiết bị hoặc buổi chụp, rồi thử tìm tâm và hiệu chỉnh phối cảnh. Với lỗi sát ngưỡng, cần nghiên cứu trạng thái không chắc chắn thay vì đưa ra cảnh báo dứt khoát. Cơ chế từ chối ảnh không phù hợp cũng cần được bổ sung. Các cải tiến sau khi phân tích tập test hiện tại sẽ cần một tập test mới để đánh giá khách quan.

## 8. Cách chạy lại

Chạy từ gốc repo; đã dùng Python 3.11.4. Dataset, nhãn, weights và log đều ở repo, không cần tải model/dataset ngoài. Chỉ cài thư viện cần Internet. Trên Windows dùng venv đường dẫn ngắn:

```powershell
$LabVenv = Join-Path $env:TEMP 'ai20k-day18-gaugewatch'
python -m venv $LabVenv
$LabPython = Join-Path $LabVenv 'Scripts/python.exe'
& $LabPython -m pip install -r requirements-lock.txt
& $LabPython -m gauge.app
```

Mở `http://127.0.0.1:8018`. Thử ảnh `docs/demo/input-normal.png`, `input-high.png`, `input-low.png` hoặc nút ảnh mẫu. Chạy nhanh trong PowerShell bằng `.\run.ps1 app` nếu chính sách máy cho phép; script không thay đổi execution policy hệ thống.

Tái tạo theo thứ tự, các lệnh ghi lại artifact cùng tên. Chỉ evaluate sau khi train/chọn val xong, không dùng test để chọn cấu hình:

```powershell
& $LabPython -m gauge.data
& $LabPython -m gauge.train
& $LabPython -m gauge.evaluate
& $LabPython -m unittest discover -s tests -v
& $LabPython -X utf8 verify.py
```

Tạo lại demo khi app đang chạy ở terminal khác:

```powershell
& $LabPython -m gauge.demo
```

Các đường dẫn được tính từ gốc repo: `dataset/manifest.csv`, `models/final.joblib` và `models/selection.json`. Seed được cố định và phiên bản thư viện được khóa để thuận tiện tái lập. Thời gian chạy có thể khác giữa các máy. Tổng dung lượng dataset khoảng 66.7 MB, mỗi file nhỏ hơn 50 MB. Môi trường ảo và các file chứa thông tin bí mật không nằm trong danh sách bài nộp.
