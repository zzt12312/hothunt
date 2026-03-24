import requests
from typing import Optional
from datetime import datetime


class FeishuClient:
    def __init__(self, webhook_url: str = None):
        self.webhook_url = webhook_url

    def send_message(self, content: str, webhook_url: str = None) -> bool:
        """发送飞书消息"""
        url = webhook_url or self.webhook_url
        if not url:
            return False

        card = {
            "msg_type": "interactive",
            "card": {
                "header": {
                    "title": {
                        "tag": "plain_text",
                        "content": "🕸️ 热点捕手 - 每日简报"
                    },
                    "template": "blue"
                },
                "elements": [
                    {
                        "tag": "div",
                        "text": {
                            "tag": "lark_md",
                            "content": content
                        }
                    },
                    {
                        "tag": "div",
                        "text": {
                            "tag": "lark_md",
                            "content": f"🕐 更新时间: {datetime.now().strftime('%Y-%m-%d %H:%M')}"
                        },
                        "mode": "right"
                    }
                ]
            }
        }

        try:
            resp = requests.post(url, json=card, timeout=10)
            return resp.status_code == 200
        except Exception:
            return False


feishu_client = FeishuClient()
