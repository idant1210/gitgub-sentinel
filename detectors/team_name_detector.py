from typing import Optional
from events.models import GitHubEvent, TeamCreatedEvent
from events.alert import Alert
from detectors.base import BaseDetector

SUSPICIOUS_PREFIX = "hacker"


class TeamNameDetector(BaseDetector):
    """
    Detects creation of a team whose name starts with the suspicious prefix.
    Case-insensitive match.
    """

    def detect(self, event: GitHubEvent) -> Optional[Alert]:
        if not isinstance(event, TeamCreatedEvent):
            return None

        if event.team_name.lower().startswith(SUSPICIOUS_PREFIX):
            return Alert(
                title="Suspicious team name",
                description=(
                    f"Team '{event.team_name}' created by '{event.created_by}' "
                    f"— name matches suspicious prefix '{SUSPICIOUS_PREFIX}'"
                ),
                raw_event=event.raw,
            )

        return None
