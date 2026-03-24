#!/usr/bin/env python3
import json
import os
import time

class BMS_Mock():
    """Mock version of the BMS class for simulation purposes."""
    
    def __init__(self, boards, period=100):
        self.boards = boards
        self.blocks = boards * 6
        self.period = period
        
        self.balance_cmd = 0
        self.balancing = False
        self.running = False
        self.current = 0
        
        self.ambient_temp_ok = True
        self.ambient_temp = 0
        self.cells_not_oh = True
        self.temp_ok = [True] * self.blocks
        
        self.voltages = [0] * self.blocks
        self.cells_not_ov = True
        self.cell_not_ov = [True] * self.blocks
        self.cells_not_uv = True
        self.cell_not_uv = [True] * self.blocks
        
        self.scenario_file = os.path.join(os.path.dirname(__file__), "test_scenario.json")
        self.load_scenario()

    def load_scenario(self):
        """Loads data from the active scenario in test_scenario.json."""
        try:
            with open(self.scenario_file, 'r') as f:
                data = json.load(f)
                active = data.get("active_scenario", "normal")
                scenario = data["scenarios"][active]
                
                print(f"[SIMULATOR] Active Scenario: {active} - {scenario['description']}")
                
                self.voltages = scenario["voltages"]
                self.ambient_temp = scenario["ambient_temp"]
                self.temp_ok = scenario["cell_temps_ok"]
                
                # Update status flags
                self.cells_not_oh = all(self.temp_ok)
                self.ambient_temp_ok = 0 <= self.ambient_temp <= 45
                
                # Simplified check_voltages logic
                self.cell_not_ov = [v <= 4.2 for v in self.voltages]
                self.cells_not_ov = all(self.cell_not_ov)
                self.cell_not_uv = [v >= 2.8 for v in self.voltages]
                self.cells_not_uv = all(self.cell_not_uv)
                
        except Exception as e:
            print(f"[SIMULATOR] Error loading scenario: {e}")

    # Mocked methods from original BMS class
    def measure_ambient_temp(self):
        self.load_scenario() # Refresh data every loop
        return self.ambient_temp

    def temp_mon(self):
        return self.temp_ok

    def measure_voltages(self):
        return self.voltages

    def det_balancing_cmd(self):
        """Standard balancing logic (copied from BMS.py for accuracy)."""
        average = sum(self.voltages) / len(self.voltages)
        threshold = 0.2
        
        balance_cmd = 0
        for i, voltage in enumerate(self.voltages):
            action = 0 # _DBCn
            if voltage > average + threshold/2:
                action = 2 # _DCnS
            elif voltage < average - threshold/2:
                action = 3 # _CCn
            
            balance_cmd += action << (5-i) * 2
        
        self.balance_cmd = balance_cmd
        return balance_cmd

    def write_balance_cmd(self, cmd):
        print(f"[SIMULATOR] Writing Balance Command: {hex(cmd)}")

    def start_balancing(self):
        self.balancing = True
        print("[SIMULATOR] Balancing Started")

    def pause_balancing(self):
        self.balancing = False
        print("[SIMULATOR] Balancing Paused")

    def get_state(self):
        return self.running

    def start(self):
        self.running = True
        print("[SIMULATOR] System Started")

    def stop(self):
        self.running = False
        print("[SIMULATOR] System Stopped")
