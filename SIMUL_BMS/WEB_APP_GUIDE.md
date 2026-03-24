# Hướng dẫn sử dụng Web-App Giám sát BMS

Web-App giám sát BMS được thiết kế để cung cấp cái nhìn trực quan, theo thời gian thực về tình trạng hệ thống pin của bạn. Nó hoạt động song song với bộ mô phỏng (Simulator) hoặc mạch BMS thực tế.

## 1. Yêu cầu Hệ thống
- **Laptop (Máy chủ Web gốc)**: Đã cài đặt thư viện `fastapi`, `uvicorn`, `websockets`.
- **Raspberry Pi (Bộ gửi dữ liệu)**: Đã cấu hình chạy `SIMUL_BMS/main_simul.py` thành công.

## 2. Cách khởi động Web-App
**Bước 1: Chạy Server trên Laptop**
Mở Terminal, di chuyển vào thư mục `SIMUL_BMS` và chạy lệnh sau:
```bash
python server_laptop.py
```
*(Server sẽ bắt đầu chạy trên địa chỉ `http://0.0.0.0:502`, nhận mọi kết nối từ Localhost hoặc Tailscale).*

**Bước 2: Mở giao diện trên Trình duyệt**
- Nếu mở cùng trên Laptop: Truy cập `http://localhost:502/`
- Nếu mở từ thiết bị khác hoặc mạng ngoài qua Tailscale: Truy cập `http://[IP-Tailscale-Của-Laptop]:502/`

**Bước 3: Chạy mạch hoặc Thiết bị mô phỏng trên RPi**
Trên RPi, chạy lệnh:
```bash
python3 SIMUL_BMS/main_simul.py
```
Dữ liệu sẽ ngay lập tức được truyền về Laptop và hiển thị lên Web-App.

## 3. Các Tính năng Chính
- **Dashboard thời gian thực**: Góc trên cùng bên phải sẽ báo `Connected Live` màu xanh lam nếu đang kết nối tốt. Màn hình tự động cập nhật mỗi khi có dữ liệu mới.
- **Battery Cells Overview**: Hiển thị 6 thanh pin tương ứng với 6 cell.
  - Xanh lam: Bình thường (Idle).
  - Cam: Đang sạc (Charging) hoặc Xả (Discharging) trong quá trình Cân bằng (Balancing).
  - Đỏ/Vàng cam đậm: Cảnh báo Quá áp (Overvolt) / Thấp áp (Undervolt).
- **Trạng thái Hệ thống (System Status)**: Hiển thị `SYSTEM BALANCED` (khi mọi thứ ổn định) hoặc `UNBALANCED (BALANCING...)` khi đang cân bằng điện áp.
- **Biểu đồ điện áp (History Trend)**: Giám sát sự chênh lệch điện áp của Pin 1 và Pin 6 trong quá khứ nhờ Chart.js.
- **Xuất Dữ liệu (Export Report)**: Nút `Export Report` góc trên bên phải cho phép kỹ sư/khách hàng tải xuống toàn bộ lịch sử đo đạc dưới dạng file `.csv` (mở tốt trên Excel).

## 4. Troubleshooting (Gỡ rối)
- **Log báo lỗi cổng (Port in use)**: Nếu chạy báo lỗi không thể dùng port 502, hãy đổi port trong file `server_laptop.py` (dòng cuối cùng `port=502`) sang `port=8000` và đổi URL truy cập tương ứng.
- **Trình duyệt báo Disconnected**: Đảm bảo `server_laptop.py` vẫn đang chạy và không bị chặn bởi tường lửa Windows Defender (Firewall).
