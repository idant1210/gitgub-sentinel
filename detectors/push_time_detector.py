from typing import Optional
from events.models import GitHubEvent, PushEvent, EventType
from events.alert import Alert
from detectors.base import BaseDetector

SUSPICIOUS_HOUR_START = 14   # 14:00 UTC
SUSPICIOUS_HOUR_END = 16     # 16:00 UTC (exclusive)


class PushTimeDetector(BaseDetector):
    """
    Detects pushes made between 14:00 and 16:00 UTC.
    Only inspects PushEvent objects; ignores all other event types.
    """

    def detect(self, event: GitHubEvent) -> Optional[Alert]:
        if not isinstance(event, PushEvent):
            return None

        hour = event.pushed_at.hour
        if SUSPICIOUS_HOUR_START <= hour < SUSPICIOUS_HOUR_END:
            return Alert(
                title="Suspicious push time",
                description=(
                    f"Push to '{event.repo_name}' by '{event.pusher}' "
                    f"at {event.pushed_at.strftime('%H:%M UTC')} "
                    f"(suspicious window: {SUSPICIOUS_HOUR_START}:00–{SUSPICIOUS_HOUR_END}:00 UTC)"
                ),
                raw_event=event.raw,
            )

        return None
