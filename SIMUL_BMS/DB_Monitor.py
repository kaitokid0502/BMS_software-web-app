#!/usr/bin/env python3
import mysql.connector
import time
import os

# Database Connection Info
DB_CONFIG = {
    "host": "localhost", # Running locally on Laptop
    "user": "bms_user",
    "password": "Zxcvbnm@1234",
    "database": "bms_db"
}

def clear_screen():
    os.system('cls' if os.name == 'nt' else 'clear')

def get_bms_data():
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM bms WHERE id = 0")
        row = cursor.fetchone()
        cursor.close()
        conn.close()
        return row
    except Exception as e:
        return f"Error: {e}"

def display_data(data):
    if isinstance(data, str):
        print(data)
        return

    clear_screen()
    print("="*50)
    # Handle None for timestamp
    ts = data.get('timestamp')
    last_update = time.strftime('%H:%M:%S', time.localtime(ts)) if ts else "N/A"
    
    print(f"   BMS REAL-TIME MONITOR (Last Update: {last_update})")
    print("="*50)
    
    balancing = data.get('balancing')
    print(f"Status: {'BALANCING' if balancing else 'IDLE' if balancing is not None else 'WAITING DATA...'}")
    
    temp = data.get('temp')
    print(f"Ambient Temp: {f'{temp:.1f}' if temp is not None else 'N/A'}°C")
    print("-" * 50)
    
    print("Cell Voltages & Temperature Status:")
    for i in range(1, 7):
        v_key = f"v{i}"
        m_key = f"m{i}"
        volts = data.get(v_key)
        mode = data.get(m_key)
        
        v_str = f"{volts:.3f} V" if volts is not None else "N/A"
        status = "OK" if mode == 1 else "OVERHEAT!" if mode == 0 else "N/A"
        
        print(f"  Cell {i}: {v_str} | Status: {status}")
    
    print("-" * 50)
    bc = data.get('balancecmd')
    print(f"Balance Command: {bc if bc is not None else 'N/A'}")
    print("="*50)
    if ts is None:
        print(">>> CHƯA CÓ DỮ LIỆU TỪ RPI. Hãy chắc chắn main_simul.py đang chạy.")
    print("Press Ctrl+C to stop monitoring.")

def main():
    print("Connecting to database...")
    while True:
        data = get_bms_data()
        if data:
            display_data(data)
        time.sleep(1)

if __name__ == "__main__":
    main()
