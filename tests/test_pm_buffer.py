"""Tests for PM buffer calculator."""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.pm_buffer import PMBuffer
from src.fault_model import FaultRateModel
from src.models import WorkOrder, Engineer


def test_pm_buffer_calculation():
    """Test PM buffer calculation."""
    fault_model = FaultRateModel()
    fault_model.load_history([
        {'equipment_id': 'EQ-A', 'model': '型号A', 'fault_code': 'ELEC_001', 'fault_time': '2025-01-01', 'urgent_flag': True},
        {'equipment_id': 'EQ-A', 'model': '型号A', 'fault_code': 'ELEC_001', 'fault_time': '2025-02-01', 'urgent_flag': False},
        {'equipment_id': 'EQ-B', 'model': '型号B', 'fault_code': 'HVAC_003', 'fault_time': '2025-01-15', 'urgent_flag': False},
    ])

    pm_buffer = PMBuffer()
    pm_buffer.load_fault_rates(fault_model)

    # Test that buffer is calculated and positive
    buffer_a = pm_buffer.calculate_pm_buffer(2, 'EQ-A')
    buffer_b = pm_buffer.calculate_pm_buffer(1, 'EQ-B')

    assert buffer_a > 0, "Buffer should be positive"
    assert buffer_b > 0, "Buffer should be positive"
    # Both should be in valid range (24-168 hours)
    assert 24 <= buffer_a <= 168, f"Buffer A should be in range: {buffer_a}"
    assert 24 <= buffer_b <= 168, f"Buffer B should be in range: {buffer_b}"

    print(f"✓ PM buffer for EQ-A (high fault): {buffer_a:.1f}h")
    print(f"✓ PM buffer for EQ-B (low fault): {buffer_b:.1f}h")
    print("✓ PM buffer tests passed!")


def test_pm_recommendations():
    """Test PM recommendations generation."""
    fault_model = FaultRateModel()
    fault_model.load_history([
        {'equipment_id': 'EQ-A', 'model': '型号A', 'fault_code': 'ELEC_001', 'fault_time': '2026-01-01', 'urgent_flag': True},
    ])

    engineers = [
        Engineer(engineer_id='ENG-001', name='工程师A', skill_codes=['电气维修'], base_location='门诊楼'),
        Engineer(engineer_id='ENG-002', name='工程师B', skill_codes=['机械维修'], base_location='住院楼'),
    ]

    work_orders = [
        WorkOrder(work_order_id='WO-001', equipment_id='EQ-A', fault_code='ELEC_001', priority=1),
    ]

    pm_buffer = PMBuffer()
    pm_buffer.load_fault_rates(fault_model)

    recommendations = pm_buffer.get_pm_recommendations(work_orders, engineers)

    assert len(recommendations) > 0, "Should have recommendations"
    assert 'equipment_id' in recommendations[0], "Should have equipment_id"
    assert 'pm_buffer_hours' in recommendations[0], "Should have pm_buffer_hours"

    print(f"✓ Generated {len(recommendations)} PM recommendations")
    for rec in recommendations:
        print(f"  {rec['equipment_id']}: {rec['pm_buffer_hours']:.1f}h (urgency: {rec['urgency']:.2f})")

    print("✓ PM recommendations tests passed!")


if __name__ == '__main__':
    test_pm_buffer_calculation()
    test_pm_recommendations()