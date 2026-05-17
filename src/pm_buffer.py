"""PM (Preventive Maintenance) buffer calculator."""

from typing import List, Dict, Optional, Tuple

from .fault_model import FaultRateModel
from .models import WorkOrder, Engineer


class PMBuffer:
    """Calculate preventive maintenance buffer recommendations."""

    def __init__(self):
        self.fault_model: Optional[FaultRateModel] = None
        self.fault_rates: Dict[str, float] = {}

    def load_fault_rates(self, fault_model: FaultRateModel):
        """Load fault rates from fault model."""
        self.fault_model = fault_model
        self.fault_rates = fault_model.get_all_fault_rates()

    def estimate_pm_delay(self, daily_orders: int, fault_rates: Dict[str, float]) -> float:
        """
        Estimate PM task delay time based on daily order volume and fault rates.

        Returns:
            Estimated delay time in hours.
        """
        if not fault_rates:
            return 168.0  # Default 1 week

        avg_fault_rate = sum(fault_rates.values()) / len(fault_rates) if fault_rates else 0

        # Higher fault rate and higher daily orders -> shorter PM buffer
        base_delay = 168.0  # 1 week
        order_factor = min(daily_orders / 10.0, 2.0)  # Max 2x adjustment
        fault_factor = min(avg_fault_rate / 2.0, 1.5)  # Max 1.5x adjustment

        return base_delay / (order_factor * fault_factor + 0.5)

    def get_pm_recommendations(self, daily_orders: List[WorkOrder],
                              engineers: List[Engineer]) -> List[Dict]:
        """
        Get PM recommendations based on equipment fault rates.

        Returns:
            List of PM recommendation dicts with recommended execution windows.
        """
        recommendations = []

        # Group orders by equipment
        equipment_orders: Dict[str, List[WorkOrder]] = {}
        for order in daily_orders:
            if order.equipment_id not in equipment_orders:
                equipment_orders[order.equipment_id] = []
            equipment_orders[order.equipment_id].append(order)

        for equipment_id, orders in equipment_orders.items():
            fault_rate = self.fault_model.get_fault_rate(equipment_id) if self.fault_model else 0
            pm_buffer = self.calculate_pm_buffer(len(orders), equipment_id)

            # Calculate recommended execution window
            urgency = self._calculate_pm_urgency(fault_rate, len(orders))

            recommendations.append({
                'equipment_id': equipment_id,
                'order_count': len(orders),
                'fault_rate': fault_rate,
                'pm_buffer_hours': pm_buffer,
                'urgency': urgency,
                'recommended_window': self._get_recommended_window(pm_buffer, urgency),
                'involved_engineers': self._get_best_engineers(engineers, orders)
            })

        # Sort by urgency
        recommendations.sort(key=lambda x: x['urgency'], reverse=True)
        return recommendations

    def calculate_pm_buffer(self, order_count: int, equipment_id: str) -> float:
        """
        Calculate PM buffer time for an equipment.

        Args:
            order_count: Number of orders for this equipment today
            equipment_id: Equipment identifier

        Returns:
            PM buffer in hours
        """
        fault_rate = self.fault_rates.get(equipment_id, 0.0)

        if order_count == 0:
            return 168.0  # No orders, relaxed buffer

        # Base buffer: 168 hours (1 week) for low fault rate
        base_buffer = 168.0

        if fault_rate <= 0:
            return base_buffer
        elif fault_rate >= 2.0:
            return 24.0  # High fault rate requires immediate PM
        else:
            # Scale between 24h and 168h based on fault rate
            return base_buffer - (fault_rate / 2.0) * (base_buffer - 24.0)

    def _calculate_pm_urgency(self, fault_rate: float, order_count: int) -> float:
        """Calculate PM urgency score (higher = more urgent)."""
        return fault_rate * 0.6 + order_count * 0.4

    def _get_recommended_window(self, pm_buffer: float, urgency: float) -> str:
        """Get recommended execution time window as string."""
        if urgency > 2.0:
            return f"Within {int(pm_buffer)} hours"
        elif urgency > 1.0:
            return f"Within {int(pm_buffer * 2)} hours"
        else:
            return f"Within {int(pm_buffer * 3)} hours"

    @staticmethod
    def _get_best_engineers(engineers: List[Engineer],
                           orders: List[WorkOrder]) -> List[str]:
        """Get best engineers for PM tasks based on order skill requirements."""
        needed_skills = set()
        for order in orders:
            for prefix in ['ELEC_', 'MECH_', 'HVAC_', 'MEDI_', 'WEAK_']:
                if order.fault_code.startswith(prefix):
                    needed_skills.add(prefix)

        best = []
        for eng in engineers:
            if any(skill in eng.skill_codes for skill in needed_skills):
                best.append(eng.engineer_id)
                if len(best) >= 2:
                    break
        return best if best else [e.engineer_id for e in engineers[:2]]


__all__ = ['PMBuffer']