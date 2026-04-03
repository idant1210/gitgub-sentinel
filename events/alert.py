from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class Alert:
    title: str
    description: str
    severity: str = "HIGH"          # HIGH / MEDIUM / LOW
    detected_at: datetime = field(default_factory=datetime.utcnow)
    raw_event: dict = field(default_factory=dict, repr=False)
