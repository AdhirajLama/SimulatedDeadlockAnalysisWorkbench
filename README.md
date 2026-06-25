# Adaptive Deadlock Detection & Recovery System

An operating-systems project that simulates resource allocation scenarios, detects deadlocks using multiple classical algorithms, and applies recovery strategies—with both a CLI and an interactive Streamlit web UI.

## Features

- **Deadlock detection**
  - Resource Allocation Graph (RAG)
  - Banker's Algorithm
  - Wait-For Graph
- **Deadlock recovery**
  - Process termination (priority-based victim selection)
  - Resource preemption
  - Aging-based recovery
- **Analysis & visualization**
  - System parameter analysis (utilization, safety metrics)
  - Matplotlib-generated charts
- **Interfaces**
  - Streamlit dashboard for interactive matrix editing and live detection
  - CLI menu for terminal-based exploration

## Project Structure

```
OS_Project/
├── deadlock_system/   # Core OS logic (detection, recovery, analysis)
├── ui/                # Streamlit UI components
├── ui.py              # Streamlit entry point
└── requirements.txt
```

## Requirements

- Python 3.9+

## Installation

```bash
git clone https://github.com/AdhirajLama/SimulatedDeadlockAnalysisWorkbench.git
cd SimulatedDeadlockAnalysisWorkbench
pip install -r requirements.txt
```

## Usage

### Web UI (Streamlit)

```bash
streamlit run ui.py
```

Load a predefined scenario or configure custom process/resource matrices from the sidebar, then run detection and recovery actions from the control panel.

### CLI

```bash
python -m deadlock_system
```

## Predefined Scenarios

1. **Simple Circular Wait** — 3 processes, 3 resources
2. **Complex Deadlock** — 4 processes, 4 resources
3. **Banker's Algorithm Test** — 5 processes, 3 resources

## Tech Stack

- Python
- NumPy
- Matplotlib
- Pandas
- Streamlit

## License

MIT
