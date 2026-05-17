"""Data models and constants for equipment dispatch optimizer."""

from enum import IntEnum
from dataclasses import dataclass, field
from typing import List, Optional, Dict


class PriorityEnum(IntEnum):
    """Priority levels for work orders."""
    URGENT = 1
    HIGH = 2
    MEDIUM = 3
    LOW = 4


# CSV column name constants
WORK_ORDER_COLS = [
    'work_order_id', 'equipment_id', 'fault_code',
    'engineer_id', 'spare_parts', 'priority', 'create_time'
]

ENGINEER_COLS = [
    'engineer_id', 'name', 'skill_codes', 'base_location'
]

SPARE_PART_COLS = [
    'part_id', 'part_name', 'equipment_models', 'stock_qty'
]

FAULT_HISTORY_COLS = [
    'equipment_id', 'model', 'fault_code', 'fault_time', 'urgent_flag'
]

# Skill matching matrix - fault code prefix to skill label mapping
SKILL_MATCH_MATRIX = {
    'ELEC_': '电气维修',
    'MECH_': '机械维修',
    'HVAC_': 'HVAC',
    'MEDI_': '医疗设备',
    'WEAK_': '弱电',
}

# Dispatch weighting constants
WEIGHT_PRIORITY = 0.4
WEIGHT_SKILL = 0.3
WEIGHT_SPARE = 0.2
WEIGHT_FAULT_RATE = 0.1


@dataclass
class WorkOrder:
    """Represents a maintenance work order."""
    work_order_id: str
    equipment_id: str
    fault_code: str
    engineer_id: Optional[str] = None
    spare_parts: List[str] = field(default_factory=list)
    priority: int = 3
    create_time: Optional[str] = None

    def __post_init__(self):
        if isinstance(self.priority, str):
            self.priority = int(self.priority)


@dataclass
class Engineer:
    """Represents a maintenance engineer."""
    engineer_id: str
    name: str
    skill_codes: List[str]
    base_location: str

    @classmethod
    def from_dict(cls, data: Dict) -> 'Engineer':
        skill_codes = data.get('skill_codes', '')
        if isinstance(skill_codes, str):
            # Split by both comma and semicolon
            skill_codes = [s.strip() for s in skill_codes.replace(';', ',').split(',') if s.strip()]
        return cls(
            engineer_id=data['engineer_id'],
            name=data['name'],
            skill_codes=skill_codes,
            base_location=data['base_location']
        )


@dataclass
class SparePart:
    """Represents a spare part in inventory."""
    part_id: str
    part_name: str
    equipment_models: List[str]
    stock_qty: int

    @classmethod
    def from_dict(cls, data: Dict) -> 'SparePart':
        models = data.get('equipment_models', '')
        if isinstance(models, str):
            models = [m.strip() for m in models.split(',') if m.strip()]
        return cls(
            part_id=data['part_id'],
            part_name=data['part_name'],
            equipment_models=models,
            stock_qty=int(data.get('stock_qty', 0))
        )


@dataclass
class DispatchResult:
    """Result of a dispatch decision."""
    work_order_id: str
    assigned_engineer: Optional[str]
    dispatch_priority: float
    pm_buffer: Optional[float] = None
    score_breakdown: Optional[Dict[str, float]] = None

    def to_dict(self) -> Dict:
        return {
            'work_order_id': self.work_order_id,
            'assigned_engineer': self.assigned_engineer or '',
            'dispatch_priority': self.dispatch_priority,
            'pm_buffer': self.pm_buffer if self.pm_buffer is not None else '',
            'skill_score': self.score_breakdown.get('skill', 0) if self.score_breakdown else 0,
            'spare_score': self.score_breakdown.get('spare', 0) if self.score_breakdown else 0,
            'fault_score': self.score_breakdown.get('fault_rate', 0) if self.score_breakdown else 0,
            'priority_score': self.score_breakdown.get('priority', 0) if self.score_breakdown else 0,
        }


# All exports
__all__ = [
    'PriorityEnum',
    'WORK_ORDER_COLS',
    'ENGINEER_COLS',
    'SPARE_PART_COLS',
    'FAULT_HISTORY_COLS',
    'SKILL_MATCH_MATRIX',
    'WEIGHT_PRIORITY',
    'WEIGHT_SKILL',
    'WEIGHT_SPARE',
    'WEIGHT_FAULT_RATE',
    'WorkOrder',
    'Engineer',
    'SparePart',
    'DispatchResult',
]