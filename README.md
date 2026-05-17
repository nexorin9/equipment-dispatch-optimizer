# 设备派工优化器

## 项目概述

设备派工优化器是一款面向医院设备科的智能派工决策支持工具。通过多因素加权算法（紧急度×0.4 + 技能匹配度×0.3 + 备件可用性×0.2 + 故障率×0.1）自动生成派工建议，帮助设备科科长在每日早班前快速做出最优派工决策。

## 核心功能

- **智能派工算法**：基于紧急度、技能匹配、备件可用性和设备故障率的综合评分
- **预防性维护（PM）缓冲建议**：基于故障率模型计算 PM 任务推荐执行窗口
- **设备可用率仿真**：SimPy 仿真器回测不同派工策略，输出设备可用率对比报告
- **企业微信推送**：派工卡片自动推送到工程师（支持 mock 模式）
- **CLI 命令行界面**：支持工单导入、派工执行、结果导出

## 目标用户

- **设备科科长**：每日 8:00 派工决策参考
- **设备科工程师**：接收派工卡片，确认执行

## 安装

```bash
pip install -r requirements.txt
```

## 快速开始

### 1. 准备工单数据

确保 `data/work_orders.csv` 包含以下字段：
- `work_order_id`：工单编号
- `equipment_id`：设备编号
- `fault_code`：故障代码
- `priority`：优先级（1=紧急，2=高，3=中，4=低）
- `create_time`：创建时间

### 2. 执行派工

```bash
python -m src.cli dispatch --input data/work_orders.csv --output dispatch_result.csv
```

### 3. 仿真对比

```bash
python -m src.cli simulate --history data/equipment_fault_history.csv --days 30 --output sim_report.txt
```

## 输出说明

### 派工结果

| 字段 | 说明 |
|------|------|
| work_order_id | 工单编号 |
| assigned_engineer | 分配的工程师 |
| dispatch_priority | 派工优先级评分 |
| pm_buffer | PM 缓冲时间（小时） |

### 仿真报告

包含多种派工策略下的设备可用率对比表，便于科主任评估最优策略。

## 技术栈

- Python（数据解析+故障率模型+优化算法+仿真+CLI）
- SimPy：设备可用率仿真
- ortools：优化算法（可选）
- requests：企业微信 Webhook

## 项目结构

```
equipment-dispatch-optimizer/
├── src/
│   ├── __init__.py
│   ├── models.py        # 数据模型
│   ├── data_loader.py   # 数据读取
│   ├── fault_model.py   # 故障率模型
│   ├── dispatch_engine.py # 派工引擎
│   ├── pm_buffer.py     # PM 缓冲计算
│   ├── simulator.py     # 仿真器
│   ├── wechat_pusher.py # 企业微信推送
│   └── cli.py           # 命令行入口
├── data/
│   ├── work_orders.csv          # 工单数据
│   ├── engineers.csv            # 工程师数据
│   ├── spare_parts.csv          # 备件库存
│   └── equipment_fault_history.csv # 历史故障
├── tests/
├── README.md
├── requirements.txt
├── .gitignore
└── buymeacoffee.png
```

## 数据格式

### 工单 CSV（work_orders.csv）

```csv
work_order_id,equipment_id,fault_code,priority,create_time
WO-001,EQ-型号A,ELEC_001,1,2026-05-10 08:00:00
WO-002,EQ-型号B,MECH_002,2,2026-05-10 09:30:00
```

### 工程师 CSV（engineers.csv）

```csv
engineer_id,name,skill_codes,base_location
ENG-001,工程师A,"电气维修,弱电",门诊楼
ENG-002,工程师B,"机械维修,HVAC",住院楼
```

### 备件库存 CSV（spare_parts.csv）

```csv
part_id,part_name,equipment_models,stock_qty
SP-001,电机,EQ-型号A;EQ-型号B,20
SP-002,传感器,EQ-型号A,15
```

## 注意事项

- 无企业微信权限时自动切换到 mock 模式，直接打印卡片内容到 stdout
- 所有数据均为脱敏样例数据，不涉及真实医院信息

---

## 支持作者

如果您觉得这个项目对您有帮助，欢迎打赏支持！
Wechat:gdgdmp
![Buy Me a Coffee](buymeacoffee.png)

**Buy me a coffee (crypto)**

| 币种 | 地址 |
|------|------|
| BTC | `bc1qc0f5tv577z7yt59tw8sqaq3tey98xehy32frzd` |
| ETH / USDT | `0x3b7b6c47491e4778157f0756102f134d05070704` |
| SOL | `6Xuk373zc6x6XWcAAuqvbWW92zabJdCmN3CSwpsVM6sd` |