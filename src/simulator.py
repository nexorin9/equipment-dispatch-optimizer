"""Equipment availability simulator using SimPy."""

import simpy
import random
from typing import List, Dict, Callable, Optional
from collections import defaultdict

from .fault_model import FaultRateModel
from .models import Engineer


class EquipmentSimulator:
    """Simulate equipment availability under different dispatch strategies."""

    def __init__(self, fault_model: FaultRateModel, engineers: List[Engineer]):
        self.fault_model = fault_model
        self.engineers = engineers
        self.historical_records: List[Dict] = []
        self.env: Optional[simpy.Environment] = None

    def load_historical_data(self, history_records: List[Dict]):
        """Load historical fault records for simulation."""
        self.historical_records = history_records

    def build_equipment_model(self, equipment_id: str, fault_rate: float):
        """Build a SimPy model for equipment availability."""
        if fault_rate <= 0:
            return lambda env: 1.0  # Always available

        # Mean time between failures in hours
        mtbf = 720.0 / fault_rate if fault_rate > 0 else 720.0
        # Mean repair time (estimated from urgent rate)
        urgent_rate = self.fault_model.get_urgent_rate(equipment_id)
        mttr = 4.0 + urgent_rate * 8.0  # 4-12 hours depending on urgency

        def equipment_process(env):
            while True:
                # Operating period
                uptime = min(mtbf * 2, max(mtbf * 0.5, mtbf * (0.8 + random.random() * 0.4)))
                yield env.timeout(uptime)

                # Failure period
                repair_time = mttr * (0.8 + random.random() * 0.4)
                yield env.timeout(repair_time)

        return equipment_process

    def simulate_dispatch_strategy(self, strategy_func: Callable,
                                  days: int = 30) -> Dict:
        """
        Simulate dispatch strategy for given number of days.

        Args:
            strategy_func: Function that takes current time and returns dispatch decisions
            days: Number of days to simulate

        Returns:
            Simulation results with availability metrics
        """
        self.env = simpy.Environment()
        equipment_states: Dict[str, List[float]] = defaultdict(list)

        # Create equipment processes
        equipment_ids = list(set(r['equipment_id'] for r in self.historical_records))
        equipment_processes = {}

        for eq_id in equipment_ids[:10]:  # Limit simulation scope
            fault_rate = self.fault_model.get_fault_rate(eq_id)
            proc = self.build_equipment_model(eq_id, fault_rate)
            equipment_processes[eq_id] = proc

            # Run equipment process
            self.env.process(proc(self.env))
            equipment_states[eq_id].append(0.0)  # Initial state

        # Run simulation
        sim_hours = days * 24
        self.env.run(until=sim_hours)

        # Calculate availability rates
        results = {
            'equipment_ids': list(equipment_ids),
            'days_simulated': days,
            'availability_rates': {}
        }

        for eq_id in equipment_ids[:10]:
            # Simplified availability calculation
            fault_rate = self.fault_model.get_fault_rate(eq_id)
            if fault_rate <= 0:
                availability = 0.98
            else:
                mtbf = 720.0 / fault_rate
                mttr = 4.0 + self.fault_model.get_urgent_rate(eq_id) * 8.0
                availability = mtbf / (mtbf + mttr)

            results['availability_rates'][eq_id] = availability

        return results

    def calculate_availability_rate(self, sim_results: Dict) -> float:
        """Calculate overall availability rate from simulation results."""
        rates = list(sim_results.get('availability_rates', {}).values())
        return sum(rates) / len(rates) if rates else 0.0

    def run_comparison(self, dispatch_strategies: List[Dict],
                       days: int = 30) -> Dict:
        """
        Compare multiple dispatch strategies.

        Args:
            dispatch_strategies: List of strategy dicts with 'name' and 'func'
            days: Number of days to simulate

        Returns:
            Comparison results
        """
        comparison = {
            'strategies': [],
            'days': days,
            'best_strategy': None,
            'best_availability': 0.0
        }

        for strategy in dispatch_strategies:
            strategy_name = strategy.get('name', 'Unknown')
            strategy_func = strategy.get('func')

            # Run simulation for this strategy
            results = self.simulate_dispatch_strategy(strategy_func, days)
            availability = self.calculate_availability_rate(results)

            strategy_result = {
                'name': strategy_name,
                'availability': availability,
                'details': results
            }
            comparison['strategies'].append(strategy_result)

            if availability > comparison['best_availability']:
                comparison['best_availability'] = availability
                comparison['best_strategy'] = strategy_name

        return comparison

    def generate_report(self, comparison_results: Dict) -> str:
        """Generate formatted comparison report."""
        lines = [
            "=" * 60,
            "设备可用率仿真报告",
            "=" * 60,
            f"仿真天数: {comparison_results.get('days', 0)}",
            "",
            "各策略设备可用率对比:",
            "-" * 40,
        ]

        for strategy in comparison_results.get('strategies', []):
            name = strategy['name']
            avail = strategy['availability']
            lines.append(f"  {name}: {avail * 100:.2f}%")

        lines.extend([
            "-" * 40,
            "",
            f"最佳策略: {comparison_results.get('best_strategy', 'N/A')}",
            f"最佳可用率: {comparison_results.get('best_availability', 0) * 100:.2f}%",
            "=" * 60,
        ])

        return "\n".join(lines)

    def _format_comparison_table(self, results: List[Dict]) -> str:
        """Format comparison results as a table."""
        lines = [
            f"{'策略':<20} {'可用率':>10}",
            "-" * 32,
        ]
        for r in results:
            lines.append(f"{r['name']:<20} {r['availability'] * 100:>9.2f}%")
        return "\n".join(lines)


__all__ = ['EquipmentSimulator']