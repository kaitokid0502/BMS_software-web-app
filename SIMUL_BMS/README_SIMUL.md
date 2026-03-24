# Hướng dẫn sử dụng Bộ Mô phỏng SIMUL_BMS

Bộ công cụ này giúp bạn kiểm tra tính năng truyền dữ liệu và logic BMS mà không cần kết nối phần cứng thật. Toàn bộ code nằm trong thư mục `SIMUL_BMS` để không ảnh hưởng đến code gốc.

## 1. Thành phần
- `test_scenario.json`: Chứa các kịch bản test (Normal, Overvoltage, Overheat...).
- `BMS_Simulator.py`: Lớp giả lập thay thế cho `BMS.py` thật.
- `main_simul.py`: File chạy chính trên Raspberry Pi (Giả lập RPi gửi dữ liệu).
- `DB_Monitor.py`: File chạy trên Laptop (Theo dõi dữ liệu về Database).

## 2. Cách sử dụng

### Bước 1: Chuẩn bị trên Laptop (Windows)
1. Chạy server chính:
   ```bash
   python server_laptop.py
   ```
2. Mở trình duyệt và truy cập: http://[IP_TAILSCALE_LAPTOP]:502
3. Chạy monitor để xem dữ liệu thời gian thực:
   ```bash
   python DB_Monitor.py
   ```

### Bước 2: Chuẩn bị trên Raspberry Pi
1. Cài đặt thư viện WebSocket:
   ```bash
   pip3 install websockets
   ```
2. Chỉnh sửa `WS_SERVER_URL` (IP Laptop) trong file `SIMUL_BMS/main_simul.py`.
3. Chạy mô phỏng:
   ```bash
   python3 SIMUL_BMS/main_simul.py
   ```

### Bước 3: Thay đổi kịch bản Test
Bạn có thể mở file `test_scenario.json` và đổi giá trị `"active_scenario": "normal"` thành `"overvoltage"` hoặc `"overheat"`, sau đó lưu lại. 
`main_simul.py` sẽ tự động cập nhật dữ liệu mới sau mỗi chu kỳ mà không cần khởi động lại.

---
> [!TIP]
> Bạn có thể mở đồng thời 2 cửa sổ terminal: một cái trên RPi để xem log gửi, và một cái trên Laptop để xem `DB_Monitor`. Bạn sẽ thấy dữ liệu nhảy khớp nhau theo thời gian thực!
