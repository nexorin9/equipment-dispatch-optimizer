"""Fault rate model for equipment failure analysis."""

from typing import List, Dict, Optional
from collections import defaultdict
from datetime import datetime, timedelta

from .models import SKILL_MATCH_MATRIX


class FaultRateModel:
    """Models equipment fault rates based on historical data."""

    def __init__(self):
        self.records: List[Dict] = []
        self.fault_rate_matrix: Dict[str, float] = {}
        self.urgent_rate_matrix: Dict[str, float] = {}
        self.equipment_models: Dict[str, str] = {}

    def load_history(self, records: List[Dict]):
        """Load historical fault records."""
        self.records = records
        # Build equipment to model mapping
        for record in records:
            if 'model' in record:
                self.equipment_models[record['equipment_id']] = record['model']
        self.compute_fault_rate()
        self.compute_urgent_rate()

    def compute_fault_rate(self):
        """Compute monthly fault rate per equipment."""
        equipment_counts: Dict[str, int] = defaultdict(int)
        equipment_months: Dict[str, set] = defaultdict(set)

        for record in self.records:
            eq_id = record['equipment_id']
            fault_time = record.get('fault_time', '')

            equipment_counts[eq_id] += 1

            # Extract month from fault_time
            if fault_time:
                try:
                    if '-' in fault_time:
                        month = fault_time[:7]  # YYYY-MM
                        equipment_months[eq_id].add(month)
                except Exception:
                    pass

        # Calculate fault rate (faults per month)
        for eq_id, count in equipment_counts.items():
            months = len(equipment_months[eq_id]) if equipment_months[eq_id] else 1
            self.fault_rate_matrix[eq_id] = count / max(months, 1)

    def compute_urgent_rate(self):
        """Compute urgent fault ratio per equipment."""
        equipment_urgent: Dict[str, int] = defaultdict(int)
        equipment_total: Dict[str, int] = defaultdict(int)

        for record in self.records:
            eq_id = record['equipment_id']
            equipment_total[eq_id] += 1
            if record.get('urgent_flag', False):
                equipment_urgent[eq_id] += 1

        for eq_id in equipment_total:
            total = equipment_total[eq_id]
            urgent = equipment_urgent[eq_id]
            self.urgent_rate_matrix[eq_id] = urgent / total if total > 0 else 0.0

    def get_fault_rate(self, equipment_id: str) -> float:
        """Get monthly fault rate for equipment."""
        return self.fault_rate_matrix.get(equipment_id, 0.0)

    def get_urgent_rate(self, equipment_id: str) -> float:
        """Get urgent fault ratio for equipment (0-1)."""
        return self.urgent_rate_matrix.get(equipment_id, 0.0)

    def get_all_fault_rates(self) -> Dict[str, float]:
        """Get all equipment fault rates."""
        return dict(self.fault_rate_matrix)

    def get_equipment_model(self, equipment_id: str) -> Optional[str]:
        """Get model for equipment."""
        return self.equipment_models.get(equipment_id)


__all__ = ['FaultRateModel']