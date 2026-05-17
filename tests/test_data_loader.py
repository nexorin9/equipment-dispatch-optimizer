"""Tests for data loaders."""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.data_loader import (
    WorkOrderLoader, EngineerLoader,
    SparePartLoader, FaultHistoryLoader
)
from src.models import WorkOrder


def test_load_work_orders():
    """Test work order loading."""
    # Use the sample data
    loader = WorkOrderLoader('data/work_orders.csv')
    orders = loader.load()
    assert len(orders) > 0, "Should load work orders"
    assert all(isinstance(o, WorkOrder) for o in orders), "All should be WorkOrder instances"
    assert all(o.priority in [1, 2, 3, 4] for o in orders), "Priority should be 1-4"
    print(f"✓ Loaded {len(orders)} work orders")


def test_load_engineers():
    """Test engineer loading."""
    loader = EngineerLoader('data/engineers.csv')
    engineers = loader.load()
    assert len(engineers) == 5, "Should have 5 engineers"
    assert all(e.skill_codes for e in engineers), "All engineers should have skills"
    print(f"✓ Loaded {len(engineers)} engineers")


def test_load_spare_parts():
    """Test spare parts loading."""
    loader = SparePartLoader('data/spare_parts.csv')
    parts = loader.load()
    assert len(parts) == 20, "Should have 20 spare parts"
    assert all(p.stock_qty > 0 for p in parts), "All parts should have stock"
    print(f"✓ Loaded {len(parts)} spare parts")


def test_load_fault_history():
    """Test fault history loading."""
    loader = FaultHistoryLoader('data/equipment_fault_history.csv')
    records = loader.load()
    assert len(records) == 100, "Should have 100 fault history records"
    print(f"✓ Loaded {len(records)} fault history records")


def test_get_by_priority():
    """Test priority filtering."""
    loader = WorkOrderLoader('data/work_orders.csv')
    orders = loader.load()
    urgent = WorkOrderLoader.get_by_priority(orders, 1)
    assert len(urgent) == 2, "Should have 2 urgent orders"
    print(f"✓ Priority filtering works (found {len(urgent)} urgent)")


def test_get_by_skill():
    """Test skill filtering."""
    loader = EngineerLoader('data/engineers.csv')
    engineers = loader.load()
    electrical = EngineerLoader.get_by_skill(engineers, '电气维修')
    assert len(electrical) >= 1, "Should find electrical engineers"
    print(f"✓ Skill filtering works (found {len(electrical)} electrical)")


if __name__ == '__main__':
    test_load_work_orders()
    test_load_engineers()
    test_load_spare_parts()
    test_load_fault_history()
    test_get_by_priority()
    test_get_by_skill()
    print("\n✓ All data loader tests passed!")