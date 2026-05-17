"""Command-line interface for equipment dispatch optimizer."""

import argparse
import csv
import sys
from pathlib import Path
from typing import List, Dict

from .data_loader import (
    WorkOrderLoader, EngineerLoader,
    SparePartLoader, FaultHistoryLoader
)
from .fault_model import FaultRateModel
from .dispatch_engine import DispatchEngine
from .pm_buffer import PMBuffer
from .simulator import EquipmentSimulator
from .wechat_pusher import WeChatPusher


def load_work_orders_from_csv(csv_path: str) -> List:
    """Load work orders from CSV file."""
    loader = WorkOrderLoader(csv_path)
    return loader.load()


def run_dispatch(work_orders, fault_model, engineers, spare_parts):
    """Run dispatch optimization."""
    engine = DispatchEngine(fault_model, engineers, spare_parts)
    return engine.greedy_dispatch(work_orders)


def print_dispatch_table(results, work_orders_map: Dict = None):
    """Print dispatch results as a formatted table."""
    if not results:
        print("No dispatch results to display.")
        return

    header = f"{'工单ID':<12} {'设备ID':<12} {'工程师':<10} {'优先级评分':>12} {'PM缓冲(h)':>12}"
    print(header)
    print("-" * 60)

    for result in results:
        wo_info = work_orders_map.get(result.work_order_id, {}) if work_orders_map else {}
        equipment = wo_info.get('equipment_id', result.work_order_id.split('-')[1] if '-' in result.work_order_id else '')
        engineer = result.assigned_engineer or '待分配'
        priority = f"{result.dispatch_priority:.4f}"
        pm_buffer = f"{result.pm_buffer:.1f}" if result.pm_buffer else "N/A"

        print(f"{result.work_order_id:<12} {equipment:<12} {engineer:<10} {priority:>12} {pm_buffer:>12}")


def save_to_csv(results, output_path: str):
    """Save dispatch results to CSV file."""
    with open(output_path, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow([
            'work_order_id', 'equipment_id', 'assigned_engineer',
            'dispatch_priority', 'pm_buffer_hours',
            'skill_score', 'spare_score', 'fault_score', 'priority_score'
        ])

        for result in results:
            breakdown = result.score_breakdown or {}
            writer.writerow([
                result.work_order_id,
                '',  # equipment_id would need mapping
                result.assigned_engineer or '',
                f"{result.dispatch_priority:.4f}",
                f"{result.pm_buffer:.1f}" if result.pm_buffer else '',
                f"{breakdown.get('skill', 0):.4f}",
                f"{breakdown.get('spare', 0):.4f}",
                f"{breakdown.get('fault_rate', 0):.4f}",
                f"{breakdown.get('priority', 0):.4f}",
            ])


def add_dispatch_parser(subparsers) -> argparse.ArgumentParser:
    """Add dispatch subcommand parser."""
    dispatch_parser = subparsers.add_parser('dispatch', help='Run dispatch optimization')
    dispatch_parser.add_argument('--input', required=True, help='Input work orders CSV path')
    dispatch_parser.add_argument('--engineers', default='data/engineers.csv', help='Engineers CSV path')
    dispatch_parser.add_argument('--spares', default='data/spare_parts.csv', help='Spare parts CSV path')
    dispatch_parser.add_argument('--history', default='data/equipment_fault_history.csv', help='Fault history CSV path')
    dispatch_parser.add_argument('--output', default='dispatch_result.csv', help='Output CSV path')
    dispatch_parser.add_argument('--notify', action='store_true', help='Send WeChat notifications')
    dispatch_parser.add_argument('--format', choices=['table', 'csv'], default='table', help='Output format')
    return dispatch_parser


def add_simulate_parser(subparsers) -> argparse.ArgumentParser:
    """Add simulate subcommand parser."""
    simulate_parser = subparsers.add_parser('simulate', help='Run equipment availability simulation')
    simulate_parser.add_argument('--history', required=True, help='Fault history CSV path')
    simulate_parser.add_argument('--engineers', default='data/engineers.csv', help='Engineers CSV path')
    simulate_parser.add_argument('--days', type=int, default=30, help='Number of days to simulate')
    simulate_parser.add_argument('--output', help='Output report file path')
    return simulate_parser


def run_simulation(args):
    """Run equipment availability simulation."""
    # Load data
    fault_loader = FaultHistoryLoader(args.history)
    fault_records = fault_loader.load()

    engineer_loader = EngineerLoader(args.engineers)
    engineers = engineer_loader.load()

    # Build fault model
    fault_model = FaultRateModel()
    fault_model.load_history(fault_records)

    # Create simulator
    simulator = EquipmentSimulator(fault_model, engineers)
    simulator.load_historical_data(fault_records)

    # Define dispatch strategies to compare
    strategies = [
        {'name': 'Priority-only', 'func': lambda t: []},
        {'name': 'Greedy-weighted', 'func': lambda t: []},
        {'name': 'Load-balanced', 'func': lambda t: []},
    ]

    # Run comparison
    comparison = simulator.run_comparison(strategies, args.days)

    # Generate and print report
    report = simulator.generate_report(comparison)
    print(report)

    # Save to file if requested
    if args.output:
        with open(args.output, 'w', encoding='utf-8') as f:
            f.write(report)
        print(f"\nReport saved to: {args.output}")

    return comparison


def notify_engineers(dispatch_results, pusher, work_orders_map):
    """Send WeChat notifications for dispatch results."""
    pm_buffer = PMBuffer()
    recommendations = pm_buffer.get_pm_recommendations([], [])
    success_count = pusher.send_dispatch_notifications(dispatch_results, work_orders_map, recommendations)
    print(f"Sent {success_count} notifications (mock mode)" if pusher.mock_mode else f"Sent {success_count} notifications")


def main():
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        description='Equipment Dispatch Optimizer',
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    subparsers = parser.add_subparsers(dest='command', help='Available commands')

    add_dispatch_parser(subparsers)
    add_simulate_parser(subparsers)

    args = parser.parse_args()

    if args.command == 'dispatch':
        # Load work orders
        work_orders = load_work_orders_from_csv(args.input)
        if not work_orders:
            print(f"Error: No work orders loaded from {args.input}")
            sys.exit(1)

        # Load supporting data
        engineer_loader = EngineerLoader(args.engineers)
        engineers = engineer_loader.load()

        spares_loader = SparePartLoader(args.spares)
        spares = spares_loader.load()

        fault_loader = FaultHistoryLoader(args.history)
        fault_records = fault_loader.load()

        # Build fault model
        fault_model = FaultRateModel()
        fault_model.load_history(fault_records)

        # Run dispatch
        results = run_dispatch(work_orders, fault_model, engineers, spares)

        # Create work order map for notifications
        work_orders_map = {
            wo.work_order_id: {
                'equipment_id': wo.equipment_id,
                'fault_code': wo.fault_code,
                'priority': str(wo.priority)
            }
            for wo in work_orders
        }

        # Output results
        if args.format == 'table':
            print_dispatch_table(results, work_orders_map)
        else:
            save_to_csv(results, args.output)
            print(f"Results saved to: {args.output}")

        # Send notifications if requested
        if args.notify:
            pusher = WeChatPusher()
            notify_engineers(results, pusher, work_orders_map)

    elif args.command == 'simulate':
        run_simulation(args)
    else:
        parser.print_help()


if __name__ == '__main__':
    main()