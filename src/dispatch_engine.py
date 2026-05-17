"""Dispatch optimization engine with multi-factor weighted algorithm."""

from typing import List, Dict, Optional, Tuple
from .models import (
    WorkOrder, Engineer, SparePart, DispatchResult,
    WEIGHT_PRIORITY, WEIGHT_SKILL, WEIGHT_SPARE, WEIGHT_FAULT_RATE,
    SKILL_MATCH_MATRIX
)
from .fault_model import FaultRateModel


class DispatchEngine:
    """Multi-factor weighted dispatch optimization engine."""

    def __init__(self, fault_model: FaultRateModel,
                 engineers: List[Engineer],
                 spare_parts: List[SparePart]):
        self.fault_model = fault_model
        self.engineers = engineers
        self.spare_parts = spare_parts
        self.current_assignments: Dict[str, int] = {}

    def greedy_dispatch(self, work_orders: List[WorkOrder]) -> List[DispatchResult]:
        """Run greedy dispatch algorithm, returning dispatch results."""
        results = []

        # Sort by priority (lower number = higher priority)
        sorted_orders = sorted(work_orders, key=lambda x: x.priority)

        for order in sorted_orders:
            result = self.assign_engineer(order)
            results.append(result)

        return results

    def assign_engineer(self, work_order: WorkOrder) -> DispatchResult:
        """Assign best engineer to a single work order."""
        best_engineer = None
        best_score = -1.0
        best_breakdown = {}

        # Get candidates sorted by availability
        available = self._get_available_engineers()

        for engineer in available:
            skill_match = self.calculate_skill_match(engineer, work_order.fault_code)
            spare_score = self.calculate_spare_score(
                engineer, work_order.spare_parts, self.spare_parts
            )
            fault_rate = self.fault_model.get_fault_rate(work_order.equipment_id)
            priority_score = self._normalize_priority(work_order.priority)

            total_score = (
                priority_score * WEIGHT_PRIORITY +
                skill_match * WEIGHT_SKILL +
                spare_score * WEIGHT_SPARE +
                fault_rate * WEIGHT_FAULT_RATE
            )

            if total_score > best_score:
                best_score = total_score
                best_engineer = engineer
                best_breakdown = {
                    'priority': priority_score,
                    'skill': skill_match,
                    'spare': spare_score,
                    'fault_rate': fault_rate
                }

        # Update assignment count
        if best_engineer:
            eng_id = best_engineer.engineer_id
            self.current_assignments[eng_id] = self.current_assignments.get(eng_id, 0) + 1

        # Calculate PM buffer
        pm_buffer = self._calculate_pm_buffer(work_order.equipment_id)

        return DispatchResult(
            work_order_id=work_order.work_order_id,
            assigned_engineer=best_engineer.engineer_id if best_engineer else None,
            dispatch_priority=round(best_score, 4),
            pm_buffer=pm_buffer,
            score_breakdown=best_breakdown
        )

    @staticmethod
    def calculate_skill_match(engineer: Engineer, fault_code: str) -> float:
        """Calculate skill matching score (0-1) between engineer and fault code."""
        if not engineer.skill_codes:
            return 0.0

        # Find matching skill based on fault code prefix
        matched_skill = None
        for prefix, skill_label in SKILL_MATCH_MATRIX.items():
            if fault_code.startswith(prefix):
                matched_skill = skill_label
                break

        if matched_skill and matched_skill in engineer.skill_codes:
            return 1.0

        # Check partial match
        for skill in engineer.skill_codes:
            if prefix and skill in fault_code:
                return 0.7

        return 0.3  # Default low match

    @staticmethod
    def calculate_spare_score(engineer: Engineer,
                              required_parts: List[str],
                              spare_parts: List[SparePart]) -> float:
        """Calculate spare parts availability score (0-1)."""
        if not required_parts:
            return 1.0  # No parts needed

        # Get nearby parts for engineer's location
        nearby_parts = DispatchEngine._get_nearby_parts(engineer, spare_parts)

        return DispatchEngine._check_part_availability(required_parts, nearby_parts)

    @staticmethod
    def _get_nearby_parts(engineer: Engineer, parts: List[SparePart]) -> List[SparePart]:
        """Get spare parts near engineer's base location."""
        # In real implementation, would use location-based filtering
        # For now, return all parts (can be enhanced with distance calculation)
        return parts

    @staticmethod
    def _check_part_availability(required_parts: List[str],
                                nearby_parts: List[SparePart]) -> float:
        """Check if required parts are available."""
        if not required_parts:
            return 1.0

        available_count = 0
        part_ids_available = {p.part_id for p in nearby_parts if p.stock_qty > 0}

        for part_id in required_parts:
            if part_id in part_ids_available:
                available_count += 1

        return available_count / len(required_parts) if required_parts else 1.0

    def _normalize_priority(self, priority: int) -> float:
        """Normalize priority (1-4) to (1-0) where lower priority = higher value."""
        return (4 - priority) / 3.0

    @staticmethod
    def _normalize_score(score: float, min_val: float, max_val: float) -> float:
        """Normalize score to 0-1 range."""
        if max_val == min_val:
            return 0.5
        return (score - min_val) / (max_val - min_val)

    def _get_available_engineers(self) -> List[Engineer]:
        """Get currently available engineers (workload < 5)."""
        max_workload = 5
        available = []
        for eng in self.engineers:
            current_load = self.current_assignments.get(eng.engineer_id, 0)
            if current_load < max_workload:
                available.append(eng)
        return available

    def _get_engineer_workload(self, engineer: Engineer) -> int:
        """Get current workload for engineer."""
        return self.current_assignments.get(engineer.engineer_id, 0)

    def _is_engineer_available(self, engineer: Engineer, max_workload: int = 5) -> bool:
        """Check if engineer is available for new assignment."""
        return self._get_engineer_workload(engineer) < max_workload

    def _calculate_pm_buffer(self, equipment_id: str) -> Optional[float]:
        """Calculate PM buffer time in hours based on fault rate."""
        fault_rate = self.fault_model.get_fault_rate(equipment_id)

        # Higher fault rate -> shorter PM buffer
        # Base buffer: 168 hours (1 week), reduced by fault rate factor
        if fault_rate <= 0:
            return 168.0
        elif fault_rate >= 2:
            return 24.0
        else:
            # Linear interpolation between 24h (high fault) and 168h (low fault)
            return 168.0 - (fault_rate / 2.0) * (168.0 - 24.0)


__all__ = ['DispatchEngine']