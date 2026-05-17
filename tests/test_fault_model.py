"""Tests for fault model."""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.fault_model import FaultRateModel


def test_fault_rate_model():
    """Test fault rate model with synthetic data."""
    records = [
        {'equipment_id': 'EQ-A', 'model': '型号A', 'fault_code': 'ELEC_001', 'fault_time': '2025-01-01', 'urgent_flag': True},
        {'equipment_id': 'EQ-A', 'model': '型号A', 'fault_code': 'ELEC_001', 'fault_time': '2025-02-01', 'urgent_flag': False},
        {'equipment_id': 'EQ-A', 'model': '型号A', 'fault_code': 'MECH_002', 'fault_time': '2025-03-01', 'urgent_flag': True},
        {'equipment_id': 'EQ-B', 'model': '型号B', 'fault_code': 'HVAC_003', 'fault_time': '2025-01-15', 'urgent_flag': False},
    ]

    model = FaultRateModel()
    model.load_history(records)

    # EQ-A should have higher fault rate (3 faults / ~3 months)
    rate_a = model.get_fault_rate('EQ-A')
    rate_b = model.get_fault_rate('EQ-B')

    assert rate_a > 0, "EQ-A should have fault rate"
    assert rate_b > 0, "EQ-B should have fault rate"
    assert rate_a >= rate_b, "EQ-A should have higher or equal fault rate"

    # Test urgent rate
    urgent_a = model.get_urgent_rate('EQ-A')
    assert 0 <= urgent_a <= 1, "Urgent rate should be 0-1"
    assert urgent_a > 0, "EQ-A should have some urgent faults"

    print(f"✓ Fault rate for EQ-A: {rate_a:.3f} (urgent: {urgent_a:.1%})")
    print(f"✓ Fault rate for EQ-B: {rate_b:.3f}")
    print("✓ Fault model tests passed!")


if __name__ == '__main__':
    test_fault_rate_model()