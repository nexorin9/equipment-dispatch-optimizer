# Equipment Dispatch Optimizer

## Project Overview

Equipment Dispatch Optimizer is an intelligent dispatch decision support tool for hospital biomedical engineering departments. Using a multi-factor weighted algorithm (urgency × 0.4 + skill match × 0.3 + spare parts availability × 0.2 + failure rate × 0.1), it automatically generates dispatch recommendations to help department heads make optimal dispatch decisions quickly before each morning shift.

## Core Features

- **Intelligent Dispatch Algorithm**: Comprehensive scoring based on urgency, skill match, spare parts availability, and equipment failure rate
- **Preventive Maintenance (PM) Buffer Suggestions**: PM task recommended execution window calculation based on failure rate model
- **Equipment Availability Simulation**: SimPy simulator backtests different dispatch strategies and outputs equipment availability comparison reports
- **Enterprise WeChat Push**: Dispatch cards automatically pushed to engineers (mock mode supported)
- **CLI Interface**: Supports work order import, dispatch execution, and result export

## Target Users

- **Department Head**: Dispatch decision reference at 8:00 AM daily
- **Biomedical Engineers**: Receive dispatch cards and confirm execution

## Installation

```bash
pip install -r requirements.txt
```

## Quick Start

### 1. Prepare Work Order Data

Ensure `data/work_orders.csv` contains the following fields:
- `work_order_id`: Work order number
- `equipment_id`: Equipment ID
- `fault_code`: Fault code
- `priority`: Priority (1=urgent, 2=high, 3=medium, 4=low)
- `create_time`: Creation time

### 2. Execute Dispatch

```bash
python -m src.cli dispatch --input data/work_orders.csv --output dispatch_result.csv
```

### 3. Simulation Comparison

```bash
python -m src.cli simulate --history data/equipment_fault_history.csv --days 30 --output sim_report.txt
```

## Output Description

### Dispatch Results

| Field | Description |
|-------|-------------|
| work_order_id | Work order number |
| assigned_engineer | Assigned engineer |
| dispatch_priority | Dispatch priority score |
| pm_buffer | PM buffer time (hours) |

### Simulation Report

Contains equipment availability comparison tables under various dispatch strategies, helping department heads evaluate optimal strategies.

## Tech Stack

- Python (data parsing + failure rate model + optimization algorithm + simulation + CLI)
- SimPy: Equipment availability simulation
- ortools: Optimization algorithms (optional)
- requests: Enterprise WeChat Webhook

## Project Structure

```
equipment-dispatch-optimizer/
├── src/
│   ├── __init__.py
│   ├── models.py        # Data models
│   ├── data_loader.py   # Data loading
│   ├── fault_model.py   # Failure rate model
│   ├── dispatch_engine.py # Dispatch engine
│   ├── pm_buffer.py     # PM buffer calculation
│   ├── simulator.py     # Simulator
│   ├── wechat_pusher.py # Enterprise WeChat push
│   └── cli.py           # CLI entry point
├── data/
│   ├── work_orders.csv          # Work order data
│   ├── engineers.csv            # Engineer data
│   ├── spare_parts.csv          # Spare parts inventory
│   └── equipment_fault_history.csv # Historical faults
├── tests/
├── README.md
├── requirements.txt
├── .gitignore
└── buymeacoffee.png
```

## Data Format

### Work Order CSV (work_orders.csv)

```csv
work_order_id,equipment_id,fault_code,priority,create_time
WO-001,EQ-ModelA,ELEC_001,1,2026-05-10 08:00:00
WO-002,EQ-ModelB,MECH_002,2,2026-05-10 09:30:00
```

### Engineer CSV (engineers.csv)

```csv
engineer_id,name,skill_codes,base_location
ENG-001,EngineerA,"Electrical,Low-voltage",Outpatient Building
ENG-002,EngineerB,"Mechanical,HVAC",Inpatient Building
```

### Spare Parts Inventory CSV (spare_parts.csv)

```csv
part_id,part_name,equipment_models,stock_qty
SP-001,Motor,EQ-ModelA;EQ-ModelB,20
SP-002,Sensor,EQ-ModelA,15
```

## Notes

- Automatically switches to mock mode when Enterprise WeChat permissions are unavailable, printing card content directly to stdout
- All data is desensitized sample data and does not involve real hospital information