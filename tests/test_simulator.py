"""Tests for equipment simulator."""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.simulator import EquipmentSimulator
from src.fault_model import FaultRateModel
from src.models import Engineer


def test_simulator_initialization():
    """Test simulator can be initialized."""
    fault_model = FaultRateModel()
    engineers = [
        Engineer(engineer_id='ENG-001', name='工程师A', skill_codes=['电气维修'], base_location='门诊楼'),
    ]

    simulator = EquipmentSimulator(fault_model, engineers)
    assert simulator is not None, "Simulator should initialize"

    print("✓ Simulator initialization works")


def test_simulator_run():
    """Test basic simulation run."""
    fault_model = FaultRateModel()
    fault_model.load_history([
        {'equipment_id': 'EQ-A', 'model': '型号A', 'fault_code': 'ELEC_001', 'fault_time': '2026-01-01', 'urgent_flag': False},
        {'equipment_id': 'EQ-B', 'model': '型号B', 'fault_code': 'MECH_002', 'fault_time': '2026-01-15', 'urgent_flag': True},
    ])

    engineers = [
        Engineer(engineer_id='ENG-001', name='工程师A', skill_codes=['电气维修'], base_location='门诊楼'),
    ]

    simulator = EquipmentSimulator(fault_model, engineers)
    simulator.load_historical_data(fault_model.records)

    results = simulator.simulate_dispatch_strategy(lambda t: [], days=7)
    assert 'availability_rates' in results, "Should have availability rates"
    assert len(results['equipment_ids']) > 0, "Should have equipment IDs"

    print(f"✓ Simulation ran for {results['days_simulated']} days")
    print(f"  Equipment: {len(results['equipment_ids'])}")

    avail = simulator.calculate_availability_rate(results)
    print(f"  Overall availability: {avail * 100:.2f}%")
    print("✓ Basic simulation test passed!")


def test_comparison():
    """Test strategy comparison."""
    fault_model = FaultRateModel()
    fault_model.load_history([
        {'equipment_id': 'EQ-A', 'model': '型号A', 'fault_code': 'ELEC_001', 'fault_time': '2026-01-01', 'urgent_flag': False},
    ])

    engineers = [
        Engineer(engineer_id='ENG-001', name='工程师A', skill_codes=['电气维修'], base_location='门诊楼'),
    ]

    simulator = EquipmentSimulator(fault_model, engineers)
    simulator.load_historical_data(fault_model.records)

    strategies = [
        {'name': 'Strategy-A', 'func': lambda t: []},
        {'name': 'Strategy-B', 'func': lambda t: []},
    ]

    comparison = simulator.run_comparison(strategies, days=7)

    assert 'strategies' in comparison, "Should have strategies"
    assert comparison['best_strategy'] is not None, "Should have best strategy"
    assert len(comparison['strategies']) == 2, "Should have 2 strategy results"

    print(f"✓ Comparison: best strategy = {comparison['best_strategy']}")
    for s in comparison['strategies']:
        print(f"  {s['name']}: {s['availability'] * 100:.2f}%")

    print("✓ Strategy comparison test passed!")


if __name__ == '__main__':
    test_simulator_initialization()
    test_simulator_run()
    test_comparison()
    print("\n✓ All simulator tests passed!")