#!/usr/bin/env python3
import time
import sys
import os
import json
import asyncio
import websockets

# Check if we are running in the SIMUL_BMS folder
try:
    from BMS_Simulator import BMS_Mock
except ImportError:
    sys.path.append(os.path.dirname(__file__))
    from BMS_Simulator import BMS_Mock

# WebSocket Configuration (Laptop Tailscale IP)
WS_SERVER_URL = "ws://100.97.218.25:502/ws/data"

async def send_data_ws(data_dict):
    """Sends JSON data via WebSocket to server_laptop.py."""
    try:
        async with websockets.connect(WS_SERVER_URL) as websocket:
            await websocket.send(json.dumps(data_dict))
            # print(f"[SUCCESS] Data sent via WebSocket")
    except Exception as e:
        print(f"[ERROR] WebSocket failed: {e}")

async def main():
    print("="*40)
    print("   BMS WEBSOCKET SIMULATION STARTING   ")
    print("="*40)
    print(f"Connecting to: {WS_SERVER_URL}")

    bms = BMS_Mock(1, period=100)
    counter = 2

    while True:
        # Simulate cycles
        bms.measure_ambient_temp()
        bms.temp_mon()
        
        if counter == 2:
            bms.measure_voltages()
            counter = 0
        else:
            counter += 1

        # Balancing logic check
        balancing_active = bms.ambient_temp_ok and bms.cells_not_oh and bms.cells_not_ov and bms.cells_not_uv
        if balancing_active:
            bms.det_balancing_cmd()
            bms.start_balancing()
        else:
            bms.pause_balancing()

        # Prepare payload for server_laptop.py (Matches its JSON parsing)
        payload = {
            "timestamp": int(time.time()),
            "temp": round(bms.ambient_temp, 1),
            "voltages": [round(v, 3) for v in bms.voltages],
            "balancing": int(bms.balancing)
        }

        # Send data asynchronously
        await send_data_ws(payload)
        
        print(f"Update: {payload['timestamp']} | V1: {payload['voltages'][0]:.3f} V")
        await asyncio.sleep(1) # Frequency 1Hz

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\nSimulation stopped.")
