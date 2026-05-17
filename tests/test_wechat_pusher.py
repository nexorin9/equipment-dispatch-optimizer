"""Tests for WeChat pusher."""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.wechat_pusher import WeChatPusher
from src.models import DispatchResult


def test_build_dispatch_card():
    """Test dispatch card building."""
    pusher = WeChatPusher(mock_mode=True)

    card = pusher.build_dispatch_card(
        work_order_id='WO-001',
        equipment_id='EQ-A',
        fault_code='ELEC_001',
        assigned_engineer='ENG-001',
        priority='1',
        pm_buffer=24.0
    )

    assert card['msgtype'] == 'markdown', "Should be markdown"
    assert '派工通知' in card['markdown']['content'], "Should contain dispatch text"
    assert 'WO-001' in card['markdown']['content'], "Should contain work order ID"
    assert 'ENG-001' in card['markdown']['content'], "Should contain engineer"

    print(f"✓ Dispatch card built successfully")
    print(f"  Content preview: {card['markdown']['content'][:50]}...")


def test_build_pm_alert_card():
    """Test PM alert card building."""
    pusher = WeChatPusher(mock_mode=True)

    card = pusher.build_pm_alert_card(
        equipment_id='EQ-A',
        fault_rate=1.5,
        pm_buffer_hours=48.0,
        recommended_window='Within 48 hours'
    )

    assert card['msgtype'] == 'markdown', "Should be markdown"
    assert '预防性维护' in card['markdown']['content'], "Should contain PM text"

    print("✓ PM alert card built successfully")


def test_mock_send():
    """Test mock send mode."""
    pusher = WeChatPusher(mock_mode=True)

    card = {'msgtype': 'markdown', 'markdown': {'content': 'Test'}}
    result = pusher.send_card(card)

    assert result == True, "Mock mode should always succeed"
    print("✓ Mock send mode works")


def test_dispatch_notification():
    """Test batch dispatch notifications."""
    pusher = WeChatPusher(mock_mode=True)

    results = [
        DispatchResult(work_order_id='WO-001', assigned_engineer='ENG-001',
                      dispatch_priority=0.8, pm_buffer=24.0),
        DispatchResult(work_order_id='WO-002', assigned_engineer='ENG-002',
                      dispatch_priority=0.6, pm_buffer=48.0),
    ]

    work_orders_map = {
        'WO-001': {'equipment_id': 'EQ-A', 'fault_code': 'ELEC_001', 'priority': '1'},
        'WO-002': {'equipment_id': 'EQ-B', 'fault_code': 'MECH_002', 'priority': '2'},
    }

    count = pusher.send_dispatch_notifications(results, work_orders_map)
    assert count == 2, "Should send 2 notifications"

    print("✓ Batch dispatch notifications work")


if __name__ == '__main__':
    test_build_dispatch_card()
    test_build_pm_alert_card()
    test_mock_send()
    test_dispatch_notification()
    print("\n✓ All WeChat pusher tests passed!")