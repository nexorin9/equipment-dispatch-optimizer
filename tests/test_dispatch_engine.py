"""Tests for dispatch engine."""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.dispatch_engine import DispatchEngine
from src.models import WorkOrder, Engineer, SparePart
from src.fault_model import FaultRateModel


def test_skill_match():
    """Test skill matching calculation."""
    engineer = Engineer(
        engineer_id='ENG-001',
        name='工程师A',
        skill_codes=['电气维修', '弱电'],
        base_location='门诊楼'
    )

    score = DispatchEngine.calculate_skill_match(engineer, 'ELEC_001')
    assert 0 <= score <= 1, "Score should be 0-1"
    assert score == 1.0, "Should match electrical fault code"
    print(f"✓ Skill match for ELEC_001: {score}")


def test_spare_score():
    """Test spare parts availability scoring."""
    engineer = Engineer(
        engineer_id='ENG-001',
        name='工程师A',
        skill_codes=['电气维修'],
        base_location='门诊楼'
    )

    spare_parts = [
        SparePart(part_id='SP-001', part_name='线路板', equipment_models=['EQ-A'], stock_qty=10),
        SparePart(part_id='SP-002', part_name='电机', equipment_models=['EQ-B'], stock_qty=5),
    ]

    # Test with parts that exist
    score = DispatchEngine.calculate_spare_score(engineer, ['SP-001'], spare_parts)
    assert score == 1.0, "Should score 1.0 when part available"

    # Test with parts that don't exist
    score = DispatchEngine.calculate_spare_score(engineer, ['SP-999'], spare_parts)
    assert score == 0.0, "Should score 0.0 when part not available"

    print("✓ Spare score calculation works")


def test_greedy_dispatch():
    """Test greedy dispatch algorithm."""
    fault_model = FaultRateModel()
    fault_model.load_history([
        {'equipment_id': 'EQ-A', 'model': '型号A', 'fault_code': 'ELEC_001', 'fault_time': '2026-01-01', 'urgent_flag': False},
        {'equipment_id': 'EQ-B', 'model': '型号B', 'fault_code': 'MECH_002', 'fault_time': '2026-01-15', 'urgent_flag': True},
    ])

    engineers = [
        Engineer(engineer_id='ENG-001', name='工程师A', skill_codes=['电气维修'], base_location='门诊楼'),
        Engineer(engineer_id='ENG-002', name='工程师B', skill_codes=['机械维修'], base_location='住院楼'),
    ]

    spare_parts = [
        SparePart(part_id='SP-001', part_name='线路板', equipment_models=['EQ-A'], stock_qty=10),
        SparePart(part_id='SP-002', part_name='齿轮', equipment_models=['EQ-B'], stock_qty=5),
    ]

    work_orders = [
        WorkOrder(work_order_id='WO-001', equipment_id='EQ-A', fault_code='ELEC_001', priority=1),
        WorkOrder(work_order_id='WO-002', equipment_id='EQ-B', fault_code='MECH_002', priority=2),
    ]

    engine = DispatchEngine(fault_model, engineers, spare_parts)
    results = engine.greedy_dispatch(work_orders)

    assert len(results) == 2, "Should have 2 results"
    assert all(r.assigned_engineer for r in results), "All should be assigned"
    assert all(r.dispatch_priority > 0 for r in results), "All should have priority scores"

    print(f"✓ Dispatched {len(results)} work orders")
    for r in results:
        print(f"  {r.work_order_id} -> {r.assigned_engineer} (score: {r.dispatch_priority:.3f})")

    print("✓ Greedy dispatch tests passed!")


if __name__ == '__main__':
    test_skill_match()
    test_spare_score()
    test_greedy_dispatch()