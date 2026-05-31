"""Alert engine with configurable rules and cooldown management."""

import time
from typing import Dict, List, Callable
from collections import deque
from dataclasses import dataclass


@dataclass
class AlertRule:
    """Defines when and how alerts should be triggered."""
    name: str
    condition: str  # "person_in_zone", "motion", "anomaly", "count_threshold"
    camera_ids: List[str]
    severity: str = "warning"
    cooldown_seconds: float = 30.0
    metadata: dict = None


class AlertEngine:
    """Central alert management system.
    
    Evaluates detection results against configured rules and
    dispatches notifications through registered channels.
    """
    
    def __init__(self, config: dict):
        self.config = config
        self.cooldown_seconds = config.get("cooldown_seconds", 30)
        self.rules: List[AlertRule] = []
        self.channels: List[Callable] = []
        self.alert_history: deque = deque(maxlen=1000)
        self.last_alert_time: Dict[str, float] = {}
    
    def add_rule(self, rule: AlertRule):
        self.rules.append(rule)
    
    def register_channel(self, channel: Callable):
        self.channels.append(channel)
    
    def evaluate(self, event_type: str, camera_id: str, data: dict) -> bool:
        """Evaluate an event against alert rules."""
        for rule in self.rules:
            if rule.condition != event_type:
                continue
            if camera_id not in rule.camera_ids and "*" not in rule.camera_ids:
                continue
            
            # Check cooldown
            key = f"{rule.name}_{camera_id}"
            last_time = self.last_alert_time.get(key, 0)
            if time.time() - last_time < rule.cooldown_seconds:
                continue
            
            # Trigger alert
            self._dispatch_alert(rule, camera_id, data)
            self.last_alert_time[key] = time.time()
            return True
        
        return False
    
    def _dispatch_alert(self, rule: AlertRule, camera_id: str, data: dict):
        alert = {
            "rule": rule.name,
            "camera_id": camera_id,
            "severity": rule.severity,
            "timestamp": time.time(),
            "data": data,
        }
        self.alert_history.append(alert)
        
        for channel in self.channels:
            try:
                channel(alert)
            except Exception as e:
                print(f"Alert dispatch error: {e}")
    
    def get_recent_alerts(self, count: int = 50) -> list:
        return list(self.alert_history)[-count:]
