import numpy as np
import matplotlib.pyplot as plt
from collections import defaultdict
import time
from datetime import datetime
from .detection import (
    detect_deadlock_rag as _detect_deadlock_rag,
    detect_deadlock_bankers as _detect_deadlock_bankers,
    detect_deadlock_waitfor as _detect_deadlock_waitfor,
)
from .resolution import (
    recover_process_termination as _recover_process_termination,
    recover_resource_preemption as _recover_resource_preemption,
    recover_aging_based as _recover_aging_based,
)
from .analysis import (
    analyze_parameters as _analyze_parameters,
    visualize_results as _visualize_results,
)


class DeadlockSystem:
    def __init__(self):
        self.num_processes = 0
        self.num_resources = 0
        self.allocation = None
        self.max_need = None
        self.available = None
        self.request = None
        self.process_priority = None
        self.process_age = None
        
        # Analysis metrics
        self.metrics = {
            'detection_time': 0,
            'recovery_time': 0,
            'processes_terminated': 0,
            'resources_preempted': 0,
            'deadlocked_processes': [],
            'recovery_method': '',
            'total_time': 0
        }
        
    def create_predefined_scenario(self, scenario_num):
        """Create predefined deadlock scenarios"""
        scenarios = {
            1: {
                'name': 'Simple Circular Wait (3P, 3R)',
                'processes': 3,
                'resources': 3,
                'allocation': [[1, 0, 0], [0, 1, 0], [0, 0, 1]],
                'max_need': [[2, 1, 0], [1, 2, 0], [0, 1, 2]],
                'available': [0, 0, 0],
                'request': [[1, 1, 0], [1, 0, 0], [0, 1, 1]]
            },
            2: {
                'name': 'Complex Deadlock (4P, 4R)',
                'processes': 4,
                'resources': 4,
                'allocation': [[2, 0, 1, 0], [0, 1, 0, 1], [1, 0, 2, 0], [0, 2, 0, 1]],
                'max_need': [[3, 2, 2, 1], [2, 3, 1, 2], [2, 1, 3, 1], [1, 3, 1, 2]],
                'available': [0, 0, 0, 0],
                'request': [[1, 2, 0, 1], [2, 0, 1, 0], [0, 1, 0, 1], [1, 0, 1, 0]]
            },
            3: {
                'name': "Banker's Algorithm Test (5P, 3R)",
                'processes': 5,
                'resources': 3,
                'allocation': [[0, 1, 0], [2, 0, 0], [3, 0, 2], [2, 1, 1], [0, 0, 2]],
                'max_need': [[7, 5, 3], [3, 2, 2], [9, 0, 2], [2, 2, 2], [4, 3, 3]],
                'available': [3, 3, 2],
                'request': [[7, 4, 3], [1, 2, 2], [6, 0, 0], [0, 1, 1], [4, 3, 1]]
            }
        }
        
        if scenario_num not in scenarios:
            print("Invalid scenario number!")
            return False
            
        s = scenarios[scenario_num]
        print(f"\n{'='*60}")
        print(f"Loading Scenario {scenario_num}: {s['name']}")
        print(f"{'='*60}")
        
        self.num_processes = s['processes']
        self.num_resources = s['resources']
        self.allocation = np.array(s['allocation'])
        self.max_need = np.array(s['max_need'])
        self.available = np.array(s['available'])
        self.request = np.array(s['request'])
        self.process_priority = np.random.randint(1, 10, self.num_processes)
        self.process_age = np.random.randint(1, 100, self.num_processes)
        
        self._display_system_state()
        return True
    
    def create_custom_scenario(self):
        """Create custom deadlock scenario"""
        print("\n" + "="*60)
        print("CREATE CUSTOM DEADLOCK SCENARIO")
        print("="*60)
        
        try:
            self.num_processes = int(input("Enter number of processes (P1...Pn): "))
            self.num_resources = int(input("Enter number of resources (R1...Rn): "))
            
            if self.num_processes <= 0 or self.num_resources <= 0:
                print("Error: Number of processes and resources must be positive!")
                return False
            
            print(f"\nEnter resource allocation matrix ({self.num_processes}x{self.num_resources}):")
            self.allocation = np.zeros((self.num_processes, self.num_resources), dtype=int)
            for i in range(self.num_processes):
                row = list(map(int, input(f"P{i} allocation: ").split()))
                if len(row) != self.num_resources:
                    print(f"Error: Expected {self.num_resources} values!")
                    return False
                self.allocation[i] = row
            
            print(f"\nEnter maximum need matrix ({self.num_processes}x{self.num_resources}):")
            self.max_need = np.zeros((self.num_processes, self.num_resources), dtype=int)
            for i in range(self.num_processes):
                row = list(map(int, input(f"P{i} max need: ").split()))
                if len(row) != self.num_resources:
                    print(f"Error: Expected {self.num_resources} values!")
                    return False
                self.max_need[i] = row
            
            available_input = input(f"\nEnter available resources ({self.num_resources} values): ")
            self.available = np.array(list(map(int, available_input.split())))
            if len(self.available) != self.num_resources:
                print(f"Error: Expected {self.num_resources} values!")
                return False
            
            print(f"\nEnter request matrix ({self.num_processes}x{self.num_resources}):")
            self.request = np.zeros((self.num_processes, self.num_resources), dtype=int)
            for i in range(self.num_processes):
                row = list(map(int, input(f"P{i} request: ").split()))
                if len(row) != self.num_resources:
                    print(f"Error: Expected {self.num_resources} values!")
                    return False
                self.request[i] = row
            
            self.process_priority = np.random.randint(1, 10, self.num_processes)
            self.process_age = np.random.randint(1, 100, self.num_processes)
            
            print("\n" + "="*60)
            print("CUSTOM SCENARIO CREATED SUCCESSFULLY")
            print("="*60)
            self._display_system_state()
            return True
            
        except ValueError:
            print("Error: Invalid input! Please enter integers only.")
            return False
        except Exception as e:
            print(f"Error: {e}")
            return False
    
    def _display_system_state(self):
        """Display current system state"""
        print("\n--- CURRENT SYSTEM STATE ---")
        print(f"Processes: {self.num_processes}, Resources: {self.num_resources}")
        
        print("\nAllocation Matrix:")
        print("Process  ", end="")
        for j in range(self.num_resources):
            print(f"R{j}  ", end="")
        print()
        for i in range(self.num_processes):
            print(f"P{i}       ", end="")
            for j in range(self.num_resources):
                print(f"{self.allocation[i][j]}   ", end="")
            print()
        
        print("\nMax Need Matrix:")
        print("Process  ", end="")
        for j in range(self.num_resources):
            print(f"R{j}  ", end="")
        print()
        for i in range(self.num_processes):
            print(f"P{i}       ", end="")
            for j in range(self.num_resources):
                print(f"{self.max_need[i][j]}   ", end="")
            print()
        
        print(f"\nAvailable Resources: {self.available}")
        
        print("\nRequest Matrix:")
        print("Process  ", end="")
        for j in range(self.num_resources):
            print(f"R{j}  ", end="")
        print()
        for i in range(self.num_processes):
            print(f"P{i}       ", end="")
            for j in range(self.num_resources):
                print(f"{self.request[i][j]}   ", end="")
            print()
    
    def detect_deadlock_rag(self):
        """Method 1: Resource Allocation Graph (RAG) Detection"""
        return _detect_deadlock_rag(self)
    
    def detect_deadlock_bankers(self):
        """Method 2: Banker's Algorithm Detection"""
        return _detect_deadlock_bankers(self)
    
    def detect_deadlock_waitfor(self):
        """Method 3: Wait-For Graph Detection"""
        return _detect_deadlock_waitfor(self)
    
    def recover_process_termination(self):
        """Recovery Method 1: Process Termination"""
        return _recover_process_termination(self)
    
    def recover_resource_preemption(self):
        """Recovery Method 2: Resource Preemption"""
        return _recover_resource_preemption(self)
    
    def recover_aging_based(self):
        """Recovery Method 3: Aging-Based Recovery (Modern Method)"""
        return _recover_aging_based(self)
    
    def analyze_parameters(self):
        """Analyze important system parameters"""
        return _analyze_parameters(self)
    
    def visualize_results(self):
        """Generate graphical analysis using matplotlib"""
        return _visualize_results(self)
