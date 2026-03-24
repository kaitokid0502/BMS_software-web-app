# Hướng dẫn Triển khai Hệ thống BMS (RPi Zero W & Windows VPS)

Tài liệu này hướng dẫn cách cài đặt phần mềm lên Raspberry Pi Zero W và cấu hình để gửi dữ liệu về laptop Windows của bạn (đóng vai trò như một VPS/Server).

---

## 1. Cấu hình Laptop Windows (Server/VPS)

Laptop của bạn sẽ đóng vai trò là nơi lưu trữ dữ liệu (Database) và chạy ứng dụng Web (nếu có).

### 1.1. Cài đặt Cơ sở dữ liệu (MySQL)
1. Tải và cài đặt [MySQL Installer](https://dev.mysql.com/downloads/installer/).
2. Trong quá trình cài đặt, ghi nhớ **Username** (mặc định là `root`) và **Password**.
3. Tạo Database bằng cách mở MySQL Workbench hoặc Command Line:
   ```sql
   CREATE DATABASE bms_db;
   USE bms_db;
   -- Tạo bảng bms theo đúng cấu trúc trong code
   CREATE TABLE bms (
       id INT PRIMARY KEY,
       timestamp INT,
       balancing INT,
       temp FLOAT,
       v1 FLOAT, v2 FLOAT, v3 FLOAT, v4 FLOAT, v5 FLOAT, v6 FLOAT,
       m1 INT, m2 INT, m3 INT, m4 INT, m5 INT, m6 INT,
       balancecmd TEXT
   );
   -- Khởi tạo bản ghi đầu tiên
   INSERT INTO bms (id) VALUES (0);
   ```

### 1.2. Mở quyền truy cập từ xa (Remote Access)
Để Raspberry Pi có thể gửi dữ liệu vào Laptop, bạn cần:
1. **IP của Laptop**: Mở CMD gõ `ipconfig`, tìm dòng `IPv4 Address` (Ví dụ: `192.168.1.15`).
2. **Cấp quyền cho User**:
   ```sql
   CREATE USER 'bms_user'@'%' IDENTIFIED BY 'your_password';
   GRANT ALL PRIVILEGES ON bms_db.* TO 'bms_user'@'%';
   FLUSH PRIVILEGES;
   ```
3. **Mở Firewall (Tường lửa)**:
   - Vào Windows Firewall -> Advanced Settings -> Inbound Rules.
   - Tạo rule mới chọn **Port**, cổng **3306**, cho phép kết nối (Allow Connection).

---

## 2. Cấu hình Raspberry Pi Zero W

### 2.1. Cài đặt Dependency
Lỗi `ModuleNotFoundError: No module named '_mysql'` xảy ra do thiếu thư viện kết nối MySQL. Chạy lệnh sau trên RPi:

1. **Cài đặt thư viện hệ thống và Python (Khuyên dùng):**
   ```bash
   sudo apt-get update
   # Cài đặt gói chuẩn của Debian/Raspbian cho Python 3
   sudo apt-get install python3-mysqldb
   ```
   *Lệnh này sẽ cài đặt sẵn module `_mysql` mà code đang yêu cầu.*

2. **Nếu vẫn lỗi, hãy thử cài qua pip (Cần trình biên dịch):**
   ```bash
   sudo apt-get install python3-dev libmysqlclient-dev libmariadb-dev-compat
   pip3 install mysqlclient 
   ```

3. **Thư viện bcm2835 (cho C++):**
   ```bash
   wget http://www.airspayce.com/mikem/bcm2835/bcm2835-1.71.tar.gz
   tar zxvf bcm2835-1.71.tar.gz
   cd bcm2835-1.71
   ./configure
   make
   sudo make check
   sudo make install
   ```
2. **Thư viện Python**:
   ```bash
   sudo apt-get update
   sudo apt-get install python3-dev libmysqlclient-dev
   pip3 install mysqlclient 
   ```

### 2.2. Biên dịch và cấu hình Code
1. Biên dịch file C++:
   ```bash
   cd ~/BMS-Software/cc
   g++ isoSPI.cc -o isoSPI -lbcm2835
   # Cấp quyền cho binary
   sudo chown root isoSPI
 sudo chmod 4775 isoSPI
   ```
2. Chỉnh sửa file `python/theBMS.py` để trỏ về IP của Laptop:
   ```python
   def push_to_db(query):
       host = "192.168.1.15"  # <--- THAY BẰNG IP LAPTOP CỦA BẠN
       port = 3306
       user = "bms_user"    # <--- User đã tạo ở bước 1.2
       passwd = "your_password"
       db = "bms_db"
   ```

---

## 3. Chạy hệ thống

1. Đảm bảo Raspberry Pi và Laptop kết nối cùng mạng WiFi (hoặc RPi có thể kết nối tới IP của Laptop).
2. Trên RPi, chạy lệnh:
   ```bash
   python3 python/theBMS.py
   ```

---

## 4. Kiểm tra dữ liệu
Trên Laptop, bạn có thể kiểm tra dữ liệu đã về chưa bằng cách query:
```sql
SELECT * FROM bms WHERE id = 0;
```
Trường `timestamp` sẽ cập nhật liên tục mỗi khi RPi gửi dữ liệu thành công.

---
> [!IMPORTANT]
> - Đảm bảo Laptop của bạn đã tắt chế độ Sleep để RPi không bị ngắt kết nối.
> - Nếu sử dụng mạng công cộng, bạn sẽ cần cấu hình **Port Forwarding** trên Router hoặc dùng các công cụ như **Tailscale/ZeroTier** để tạo mạng LAN ảo giữa RPi và Laptop.
