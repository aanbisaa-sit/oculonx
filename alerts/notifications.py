"""Notification channels: email, Telegram, and webhook integrations."""

import requests
import json
import time
from typing import Dict


class EmailNotifier:
    """Sends alert notifications via email."""
    
    def __init__(self, config: dict):
        self.smtp_host = config.get("smtp_host", "smtp.gmail.com")
        self.smtp_port = config.get("smtp_port", 587)
        self.sender = config.get("sender", "")
        self.password = config.get("password", "")
        self.recipients = config.get("recipients", [])
    
    def send(self, alert: dict):
        subject = f"[OculonX] {alert['severity'].upper()}: {alert['rule']}"
        body = self._format_body(alert)
        
        import smtplib
        from email.mime.text import MIMEText
        
        msg = MIMEText(body)
        msg["Subject"] = subject
        msg["From"] = self.sender
        msg["To"] = ", ".join(self.recipients)
        
        with smtplib.SMTP(self.smtp_host, self.smtp_port) as server:
            server.starttls()
            server.login(self.sender, self.password)
            server.send_message(msg)
    
    def _format_body(self, alert: dict) -> str:
        return f"""OculonX Alert
Rule: {alert['rule']}
Camera: {alert['camera_id']}
Severity: {alert['severity']}
Time: {time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(alert['timestamp']))}
Details: {json.dumps(alert.get('data', {}), indent=2)}
"""


class TelegramNotifier:
    """Sends alert notifications via Telegram bot."""
    
    def __init__(self, config: dict):
        self.bot_token = config.get("bot_token", "")
        self.chat_id = config.get("chat_id", "")
        self.api_url = f"https://api.telegram.org/bot{self.bot_token}/sendMessage"
    
    def send(self, alert: dict):
        message = self._format_message(alert)
        requests.post(self.api_url, json={
            "chat_id": self.chat_id,
            "text": message,
            "parse_mode": "Markdown",
        })
    
    def _format_message(self, alert: dict) -> str:
        return (f"*OculonX Alert*
"
                f"Rule: {alert['rule']}
"
                f"Camera: {alert['camera_id']}
"
                f"Severity: {alert['severity']}
"
                f"Time: {time.strftime('%H:%M:%S', time.localtime(alert['timestamp']))}")


class WebhookNotifier:
    """Sends alert notifications via HTTP webhook."""
    
    def __init__(self, config: dict):
        self.url = config.get("url", "")
        self.headers = config.get("headers", {"Content-Type": "application/json"})
        self.method = config.get("method", "POST")
    
    def send(self, alert: dict):
        requests.request(
            self.method, self.url,
            headers=self.headers,
            json=alert,
            timeout=10,
        )
