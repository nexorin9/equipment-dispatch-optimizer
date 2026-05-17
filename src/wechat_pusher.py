"""WeChat Work webhook pusher for dispatch notifications."""

import json
import os
from typing import Optional, Dict, List
import requests

from .models import DispatchResult


class WeChatPusher:
    """Push dispatch notifications via WeChat Work webhook."""

    def __init__(self, webhook_url: Optional[str] = None, mock_mode: bool = True):
        """
        Initialize WeChat pusher.

        Args:
            webhook_url: WeChat Work webhook URL
            mock_mode: If True, print to stdout instead of sending
        """
        self.webhook_url = webhook_url or os.environ.get('WECOM_WEBHOOK_URL')
        self.mock_mode = mock_mode if self.webhook_url else True

        if not self.webhook_url and not self.mock_mode:
            self.mock_mode = True

    def load_config(self, config_path: str = '.env'):
        """Load webhook URL from config file."""
        if os.path.exists(config_path):
            with open(config_path, 'r') as f:
                for line in f:
                    if line.strip().startswith('WECOM_WEBHOOK_URL='):
                        self.webhook_url = line.split('=', 1)[1].strip().strip('"\'')
                        if self.webhook_url:
                            self.mock_mode = False
                        break

    def build_dispatch_card(self, work_order_id: str,
                           equipment_id: str,
                           fault_code: str,
                           assigned_engineer: str,
                           priority: str,
                           pm_buffer: Optional[float] = None) -> Dict:
        """Build dispatch notification card in WeChat Work markdown format."""
        priority_text = {
            '1': '🔴 紧急',
            '2': '🟠 高',
            '3': '🟡 中',
            '4': '🟢 低'
        }.get(str(priority), '未知')

        card = {
            'msgtype': 'markdown',
            'markdown': {
                'content': f"""### 🎧 派工通知

**工单编号**: `{work_order_id}`
**设备编号**: `{equipment_id}`
**故障代码**: `{fault_code}`
**派工工程师**: `{assigned_engineer}`
**优先级**: {priority_text}"""
            }
        }

        if pm_buffer is not None:
            card['markdown']['content'] += f"\n**PM缓冲时间**: `{pm_buffer:.1f} 小时`"

        return card

    def build_pm_alert_card(self, equipment_id: str,
                            fault_rate: float,
                            pm_buffer_hours: float,
                            recommended_window: str) -> Dict:
        """Build PM alert card for preventive maintenance recommendations."""
        return {
            'msgtype': 'markdown',
            'markdown': {
                'content': f"""### ⚠️ 预防性维护提醒

**设备编号**: `{equipment_id}`
**故障率**: `{fault_rate:.2f} 次/月`
**建议执行窗口**: `{recommended_window}`
**PM缓冲时间**: `{pm_buffer_hours:.1f} 小时`

> 请及时安排预防性维护，避免设备故障影响医疗工作。"""
            }
        }

    def send_card(self, card_json: Dict) -> bool:
        """Send card to WeChat Work webhook."""
        if self.mock_mode:
            self._log_notification(card_json)
            return True

        try:
            response = requests.post(
                self.webhook_url,
                json=card_json,
                timeout=10
            )
            result = response.json()
            return result.get('errcode', 0) == 0
        except Exception as e:
            print(f"Failed to send WeChat notification: {e}")
            self._log_notification(card_json)
            return False

    def send_dispatch_notifications(self, dispatch_results: List[DispatchResult],
                                   work_orders_map: Dict[str, Dict],
                                   pm_recommendations: Optional[List[Dict]] = None) -> int:
        """Send batch dispatch notifications. Returns count of successful sends."""
        success_count = 0

        for result in dispatch_results:
            if not result.assigned_engineer:
                continue

            work_order_info = work_orders_map.get(result.work_order_id, {})
            card = self.build_dispatch_card(
                work_order_id=result.work_order_id,
                equipment_id=work_order_info.get('equipment_id', ''),
                fault_code=work_order_info.get('fault_code', ''),
                assigned_engineer=result.assigned_engineer,
                priority=work_order_info.get('priority', '3'),
                pm_buffer=result.pm_buffer
            )

            if self.send_card(card):
                success_count += 1

        # Send PM alerts if provided
        if pm_recommendations:
            for pm in pm_recommendations[:5]:  # Limit to top 5
                card = self.build_pm_alert_card(
                    equipment_id=pm['equipment_id'],
                    fault_rate=pm.get('fault_rate', 0),
                    pm_buffer_hours=pm.get('pm_buffer_hours', 0),
                    recommended_window=pm.get('recommended_window', '')
                )
                if self.send_card(card):
                    success_count += 1

        return success_count

    def _log_notification(self, card_json: Dict):
        """Log notification content when in mock mode."""
        print(f"[WeChat Mock Mode] Notification sent:")
        print(json.dumps(card_json, indent=2, ensure_ascii=False))


__all__ = ['WeChatPusher']