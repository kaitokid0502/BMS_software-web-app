from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException, Depends
from fastapi.responses import HTMLResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
import sqlite3
import json
import io
import csv
import os
import secrets
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import asyncio
import time

app = FastAPI()

# Tạo thư mục static nếu chưa có
os.makedirs("static", exist_ok=True)
app.mount("/static", StaticFiles(directory="static"), name="static")

# Lưu trữ sessions đăng nhập tạm thời trên RAM (Dùng token) { "t0ken": "email@example.com" }
sessions = {}

# Cấu hình Email Gửi Cảnh báo (Bạn CẦN THAY THẾ bằng App Password của Gmail bạn)
SMTP_SERVER = "smtp.gmail.com"
SMTP_PORT = 587
SMTP_USER = "hovu05022004@gmail.com"
SMTP_PASSWORD = "zeqs muiz ombc yfbd"

# Quản lý thời gian gửi cảnh báo để không bị spam (Thời gian delay: 300 giây = 5 phút)
ALERT_COOLDOWN = 300 
last_alert_times = {
    "overheat": 0,
    "overvolt": 0,
    "undervolt": 0,
    "unbalanced": 0
}

def init_db():
    conn = sqlite3.connect('bms_monitor.db')
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS logs 
                 (timestamp INTEGER, temp REAL, v1 REAL, v2 REAL, v3 REAL, v4 REAL, v5 REAL, v6 REAL, balancing INTEGER, balancecmd TEXT)''')
    # Thêm bảng users
    c.execute('''CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    email TEXT UNIQUE,
                    password TEXT
                 )''')
    # Try adding last_login if it doesn't exist
    try:
        c.execute("ALTER TABLE users ADD COLUMN last_login TEXT DEFAULT 'Chưa có thông tin'")
    except sqlite3.OperationalError:
        pass # Column already exists
    conn.commit()
    conn.close()

init_db()

# --- CÁC ROUTE API NGƯỜI DÙNG QUẢN LÝ (AUTH) ---
class UserAuth(BaseModel):
    email: str
    password: str

class PasswordChange(BaseModel):
    old_password: str
    new_password: str

@app.post("/api/register")
def register(user: UserAuth):
    if not user.email or not user.password:
        raise HTTPException(status_code=400, detail="Vui lòng nhập đầy đủ thông tin")
    try:
        conn = sqlite3.connect('bms_monitor.db')
        c = conn.cursor()
        c.execute("INSERT INTO users (email, password) VALUES (?, ?)", (user.email, user.password))
        conn.commit()
        conn.close()
        return {"msg": "Đăng ký thành công"}
    except sqlite3.IntegrityError:
        raise HTTPException(status_code=400, detail="Email đã tồn tại")

@app.post("/api/login")
def login(user: UserAuth):
    conn = sqlite3.connect('bms_monitor.db')
    c = conn.cursor()
    c.execute("SELECT id FROM users WHERE email=? AND password=?", (user.email, user.password))
    row = c.fetchone()
    if row:
        token = secrets.token_hex(16)
        sessions[token] = user.email
        
        # Cập nhật thời gian đăng nhập
        now_str = time.strftime("%Y-%m-%d %H:%M:%S")
        c.execute("UPDATE users SET last_login=? WHERE email=?", (now_str, user.email))
        conn.commit()
        conn.close()
        
        return {"token": token, "email": user.email}
    else:
        conn.close()
        raise HTTPException(status_code=401, detail="Sai email hoặc mật khẩu")

@app.get("/api/me")
def get_me(token: str):
    if token in sessions:
        email = sessions[token]
        conn = sqlite3.connect('bms_monitor.db')
        c = conn.cursor()
        c.execute("SELECT last_login FROM users WHERE email=?", (email,))
        row = c.fetchone()
        conn.close()
        return {"email": email, "last_login": row[0] if row else "N/A"}
    raise HTTPException(status_code=401, detail="Vui lòng đăng nhập")

@app.post("/api/change-password")
def change_password(data: PasswordChange, token: str):
    if token not in sessions:
        raise HTTPException(status_code=401, detail="Vui lòng đăng nhập")
    email = sessions[token]
    
    conn = sqlite3.connect('bms_monitor.db')
    c = conn.cursor()
    c.execute("SELECT id FROM users WHERE email=? AND password=?", (email, data.old_password))
    row = c.fetchone()
    if not row:
        conn.close()
        raise HTTPException(status_code=400, detail="Mật khẩu cũ không chính xác")
        
    c.execute("UPDATE users SET password=? WHERE email=?", (data.new_password, email))
    conn.commit()
    conn.close()
    return {"msg": "Đổi mật khẩu thành công"}

# --- HỆ THỐNG GỬI EMAIL CẢNH BÁO ---
async def send_email_alert(subject, body):
    # Lấy danh sách email đã đăng ký
    conn = sqlite3.connect('bms_monitor.db')
    c = conn.cursor()
    c.execute("SELECT email FROM users")
    emails = [row[0] for row in c.fetchall()]
    conn.close()
    
    if not emails or SMTP_USER == "your_email@gmail.com":
        print("[EMAIL] Cảnh báo phát sinh. Nhưng chưa cấu hình SMTP_USER hoặc chưa có user đăng ký.")
        return

    try:
        server = smtplib.SMTP(SMTP_SERVER, SMTP_PORT)
        server.starttls()
        server.login(SMTP_USER, SMTP_PASSWORD)
        for email in emails:
            msg = MIMEMultipart()
            msg['From'] = SMTP_USER
            msg['To'] = email
            msg['Subject'] = subject
            msg.attach(MIMEText(body, 'plain'))
            server.send_message(msg)
        server.quit()
        print(f"[EMAIL] Đã gửi thông báo cảnh báo tới {len(emails)} hòm thư.")
    except Exception as e:
        print(f"[EMAIL ERROR] {e}")

async def check_alerts(item):
    global last_alert_times
    now = time.time()
    v = item['voltages']
    temp = item['temp']
    balancing = item.get('balancing', 0)

    # 1. Quá nhiệt (Temp > 60°C)
    if temp > 60 and (now - last_alert_times["overheat"] > ALERT_COOLDOWN):
        last_alert_times["overheat"] = now
        await send_email_alert("⚠️ BÁO ĐỘNG BMS: Quá nhiệt!", f"Nhiệt độ hiện tại hệ thống là {temp}°C.\nChi tiết: {v}")

    # 2. Quá áp (V > 4.2V)
    if any(vol > 4.2 for vol in v) and (now - last_alert_times["overvolt"] > ALERT_COOLDOWN):
        last_alert_times["overvolt"] = now
        await send_email_alert("⚠️ BÁO ĐỘNG BMS: Quá áp Cell!", f"Có cell vượt ngưỡng an toàn 4.2V.\nChi tiết điện áp 6 cell: {v}")

    # 3. Dưới áp (V < 2.8V)
    if any(vol < 2.8 for vol in v) and (now - last_alert_times["undervolt"] > ALERT_COOLDOWN):
        last_alert_times["undervolt"] = now
        await send_email_alert("⚠️ BÁO ĐỘNG BMS: Dưới áp Cell!", f"Có cell sụt dưới ngưỡng an toàn 2.8V.\nChi tiết điện áp 6 cell: {v}")
    
    # 4. Mất cân bằng (Balancing enabled)
    if balancing == 1 and (now - last_alert_times["unbalanced"] > ALERT_COOLDOWN):
        last_alert_times["unbalanced"] = now
        await send_email_alert("ℹ️ THÔNG BÁO BMS: Hệ thống đang Cân Bằng (Unbalanced Detected)", f"Phát hiện chênh lệch điện áp, hệ thống đã bật cân bằng.\nChi tiết điện áp 6 cell: {v}")


# --- CÁC ROUTE WEBSOCKET VÀ DỮ LIỆU CHÍNH ---
ui_clients = []

@app.websocket("/ws/data")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    print("[RPi] Đã kết nối gửi dữ liệu!")
    try:
        while True:
            data = await websocket.receive_text()
            item = json.loads(data)
            
            # Lưu vào SQLite
            conn = sqlite3.connect('bms_monitor.db')
            c = conn.cursor()
            v = item['voltages']
            balancing = item.get('balancing', 0)
            balancecmd = str(item.get('balancecmd', '0'))
            
            c.execute("INSERT INTO logs VALUES (?,?,?,?,?,?,?,?,?,?)", 
                      (item['timestamp'], item['temp'], v[0], v[1], v[2], v[3], v[4], v[5], balancing, balancecmd))
            conn.commit()
            conn.close()

            # Kiểm tra Email Alert
            asyncio.create_task(check_alerts(item))
            
            # Broadcast dữ liệu tới các trình duyệt (UI)
            # Sử dụng background task dể không làm treo kết nối nhận từ RPi
            async def broadcast(client, payload):
                try:
                    await client.send_text(payload)
                except:
                    if client in ui_clients:
                        ui_clients.remove(client)

            for client in ui_clients[:]: # Iterate on a copy
                asyncio.create_task(broadcast(client, data))
            
            if len(ui_clients) > 0:
                print(f"[LIVE] Đã gửi dữ liệu tới {len(ui_clients)} trình duyệt.")
    except WebSocketDisconnect:
        print("[RPi] Ngắt kết nối.")
    except Exception as e:
        print(f"Lỗi WebSocket: {e}")

@app.websocket("/ws/ui")
async def websocket_ui(websocket: WebSocket):
    await websocket.accept()
    ui_clients.append(websocket)
    try:
        while True:
            await websocket.receive_text() # Giữ kết nối
    except WebSocketDisconnect:
        if websocket in ui_clients:
            ui_clients.remove(websocket)

@app.get("/api/history")
def get_history(limit: int = 200, token: str = None):
    # Bảo mật API
    if not token or token not in sessions:
        raise HTTPException(status_code=401, detail="Unauthorized")
        
    conn = sqlite3.connect('bms_monitor.db')
    conn.row_factory = sqlite3.Row
    c = conn.cursor()
    c.execute("SELECT * FROM logs ORDER BY timestamp DESC LIMIT ?", (limit,))
    rows = c.fetchall()
    conn.close()
    return [dict(ix) for ix in rows]

@app.get("/api/export")
def export_csv(token: str = None):
    # Do download file từ thẻ <a>, việc set header có thể khó nên tạm bỏ qua token check hoặc check qua URL params
    # Trong demo ta có thể bỏ qua token để khách dễ export, nhưng để bảo mật ta vẫn pass ?token=... từ script
    if token and token not in sessions:
        raise HTTPException(status_code=401, detail="Unauthorized")

    conn = sqlite3.connect('bms_monitor.db')
    c = conn.cursor()
    c.execute("SELECT * FROM logs ORDER BY timestamp ASC")
    rows = c.fetchall()
    columns = [description[0] for description in c.description]
    conn.close()

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(columns)
    writer.writerows(rows)
    output.seek(0)
    
    return StreamingResponse(
        iter([output.getvalue()]),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=bms_history_export.csv"}
    )

@app.get("/")
def get_home():
    html_path = os.path.join(os.path.dirname(__file__), "static", "index.html")
    if not os.path.exists(html_path):
        return HTMLResponse(content="<h1>Chưa tìm thấy static/index.html</h1>", status_code=404)
        
    with open(html_path, "r", encoding="utf-8") as f:
        return HTMLResponse(content=f.read())

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=502)