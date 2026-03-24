# Hướng dẫn Triển khai Web-App BMS (Production Guide)

Web-App của bạn hiện đang chạy ở môi trường **Local/Tailscale** (chỉ dành cho bạn). Để đưa hệ thống lên mạng cho mọi người (khách hàng, đội ngũ kỹ thuật) sử dụng chuyên nghiệp, bạn có thể tham khảo các phương án sau:

---

## 🔥 Phương án 1: Triển khai nhanh với Vercel (Phù hợp Front-end)

Vercel là công cụ cực kỳ gọn nhẹ cho các dự án Web. Tuy nhiên, do tính chất của Vercel là "Serverless" (không có server chạy cố định), bạn cần lưu ý 2 giới hạn CHẾT NGƯỜI:
1.  **WebSocket (Số nhảy 1s/lần)**: Vercel **KHÔNG HỖ TRỢ WebSocket**. Nên Dashboard của Pi sẽ không thể đẩy dữ liệu trực tiếp 1s/lần như hiện tại.
2.  **SQLite (Database)**: Vercel sẽ xóa sạch Database mỗi khi bạn tải lại trang.

**👉 Khi nào nên dùng Vercel?**
Nếu bạn tách code ra: Front-end (UI) để lên Vercel, còn Back-end (Dữ liệu) để ở một server khác.

**Các bước dùng Vercel:**
1.  Đưa code lên GitHub.
2.  Vào [vercel.com](https://vercel.com), chọn "New Project" và liên kết với Github đó.
3.  Cấu hình `Runtime` là Python (Bạn cần thêm file `vercel.json`).

---

## 🚀 Phương án 2: Sử dụng Render hoặc Railway (KHUYÊN DÙNG - Giống Vercel nhất)

Nếu bạn muốn một trải nghiệm "Kéo-Thả" giống Vercel nhưng **HỖ TRỢ WebSocket và SQLite** như code hiện tại, hãy dùng **Render.com**.

1.  **Tạo tài khoản Render**: Kết nối với GitHub của bạn.
2.  **Chọn "Web Service"**: Chọn file `server_laptop.py` làm file chạy chính.
3.  **Thêm "Persistent Disk"** (Rất quan trọng): Bạn tạo một cái đĩa cứng ảo (Disk) 1GB để lưu file `bms_monitor.db`. Nếu không có đĩa này, dữ liệu reset mỗi khi Pi tắt.
4.  **Cấu hình Pi**: Lấy đường link web của Render (ví dụ: `https://bms-dashboard.onrender.com`) dán vào phần HOST trong `main_simul.py`.

**Ưu điểm**: Dễ như Vercel nhưng chạy được mọi thứ bạn đang có.

---

## 🏗️ Phương án 3: Sử dụng VPS (Chuyên nghiệp nhất)

Đây là cách bền vững nhất cho các hệ thống công nghiệp.

1.  **Thuê VPS**: (DigitalOcean, Vultr...) giá khoảng 120k/tháng.
2.  **Cài đặt Nginx & SSL**: Để có HTTPS (khóa xanh).
3.  **Chạy ngầm với PM2**: Đảm bảo code chạy 24/7 ngay cả khi bạn tắt máy tính.

---

### 💡 Lời khuyên cuối cùng:

- Nếu bạn chỉ muốn **UI đẹp để khách xem nhanh**: Dùng **Vercel**.
- Nếu bạn muốn **Hệ thống thật, dữ liệu nhảy 1s/lần**: Dùng **Render** (Bản trả phí) hoặc **VPS**.
- **Đừng quên**: Đổi địa chỉ Host trong file của Pi từ IP nội bộ sang link Web công khai mới dùng được nhé!
