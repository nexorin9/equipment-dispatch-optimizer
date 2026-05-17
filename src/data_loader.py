"""Data loaders for CSV files."""

import csv
from typing import List, Optional, Dict
from pathlib import Path

from .models import (
    WorkOrder, Engineer, SparePart,
    WORK_ORDER_COLS, ENGINEER_COLS, SPARE_PART_COLS, FAULT_HISTORY_COLS,
    PriorityEnum
)


class WorkOrderLoader:
    """Loads work orders from CSV file."""

    def __init__(self, file_path: str):
        self.file_path = file_path

    def load(self) -> List[WorkOrder]:
        """Load work orders from CSV file."""
        orders = []
        with open(self.file_path, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                order = self._parse_row(row)
                if order:
                    orders.append(order)
        return orders

    def _parse_row(self, row: Dict) -> Optional[WorkOrder]:
        """Parse a CSV row into a WorkOrder object."""
        try:
            self.validate_field(row, 'work_order_id', required=True)
            self.validate_field(row, 'equipment_id', required=True)
            self.validate_field(row, 'fault_code', required=True)

            priority_str = row.get('priority', '3')
            priority = int(priority_str)
            if priority < 1 or priority > 4:
                priority = 3

            spare_parts = []
            spare_str = row.get('spare_parts', '').strip()
            if spare_str:
                spare_parts = [s.strip() for s in spare_str.split(',') if s.strip()]

            return WorkOrder(
                work_order_id=row['work_order_id'].strip(),
                equipment_id=row['equipment_id'].strip(),
                fault_code=row['fault_code'].strip(),
                engineer_id=row.get('engineer_id', '').strip() or None,
                spare_parts=spare_parts,
                priority=priority,
                create_time=row.get('create_time', '').strip() or None
            )
        except (ValueError, KeyError) as e:
            print(f"Warning: skipping invalid row: {e}")
            return None

    @staticmethod
    def validate_field(row: Dict, field: str, required: bool = False,
                       field_type: type = str, valid_values: Optional[List] = None):
        """Validate a field from CSV row."""
        value = row.get(field, '').strip()

        if required and not value:
            raise ValueError(f"Missing required field: {field}")

        if value and field_type == int:
            try:
                int(value)
            except ValueError:
                raise ValueError(f"Invalid integer for {field}: {value}")

        if valid_values and value and int(value) not in valid_values:
            raise ValueError(f"Invalid value for {field}: {value} (must be in {valid_values})")

    @staticmethod
    def get_by_priority(orders: List[WorkOrder], priority: int) -> List[WorkOrder]:
        """Filter orders by priority level."""
        return [o for o in orders if o.priority == priority]


class EngineerLoader:
    """Loads engineers from CSV file."""

    def __init__(self, file_path: str):
        self.file_path = file_path

    def load(self) -> List[Engineer]:
        """Load engineers from CSV file."""
        engineers = []
        with open(self.file_path, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                try:
                    engineer = Engineer.from_dict(row)
                    engineers.append(engineer)
                except (ValueError, KeyError) as e:
                    print(f"Warning: skipping invalid engineer row: {e}")
        return engineers

    @staticmethod
    def get_by_skill(engineers: List[Engineer], skill_code: str) -> List[Engineer]:
        """Filter engineers by skill code."""
        return [e for e in engineers if skill_code in e.skill_codes]

    @staticmethod
    def get_available_engineers(engineers: List[Engineer],
                                assigned_orders: Dict[str, int],
                                max_workload: int = 5) -> List[Engineer]:
        """Return engineers who are not overloaded."""
        available = []
        for eng in engineers:
            current_load = assigned_orders.get(eng.engineer_id, 0)
            if current_load < max_workload:
                available.append(eng)
        return available


class SparePartLoader:
    """Loads spare parts from CSV file."""

    def __init__(self, file_path: str):
        self.file_path = file_path

    def load(self) -> List[SparePart]:
        """Load spare parts from CSV file."""
        parts = []
        with open(self.file_path, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                try:
                    part = SparePart.from_dict(row)
                    parts.append(part)
                except (ValueError, KeyError) as e:
                    print(f"Warning: skipping invalid spare part row: {e}")
        return parts

    @staticmethod
    def get_by_equipment_model(parts: List[SparePart], model: str) -> List[SparePart]:
        """Find spare parts for a specific equipment model."""
        return [p for p in parts if model in p.equipment_models or not p.equipment_models]

    @staticmethod
    def get_available_stock(parts: List[SparePart], part_id: str) -> int:
        """Get current stock quantity for a part."""
        for part in parts:
            if part.part_id == part_id:
                return part.stock_qty
        return 0


class FaultHistoryLoader:
    """Loads fault history from CSV file."""

    def __init__(self, file_path: str):
        self.file_path = file_path

    def load(self) -> List[Dict]:
        """Load fault history records from CSV file."""
        records = []
        with open(self.file_path, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                try:
                    record = {
                        'equipment_id': row['equipment_id'].strip(),
                        'model': row.get('model', '').strip(),
                        'fault_code': row['fault_code'].strip(),
                        'fault_time': row.get('fault_time', '').strip(),
                        'urgent_flag': int(row.get('urgent_flag', 0)) == 1
                    }
                    records.append(record)
                except (ValueError, KeyError) as e:
                    print(f"Warning: skipping invalid fault history row: {e}")
        return records

    @staticmethod
    def get_history_by_equipment(records: List[Dict], equipment_id: str) -> List[Dict]:
        """Filter fault history for a specific equipment."""
        return [r for r in records if r['equipment_id'] == equipment_id]


__all__ = [
    'WorkOrderLoader',
    'EngineerLoader',
    'SparePartLoader',
    'FaultHistoryLoader',
]