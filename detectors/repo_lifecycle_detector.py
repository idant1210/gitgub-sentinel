from typing import Optional
from datetime import datetime, timezone
from events.models import GitHubEvent, RepoCreatedEvent, RepoDeletedEvent
from events.alert import Alert
from detectors.base import BaseDetector

DELETION_THRESHOLD_SECONDS = 600   # 10 minutes


class RepoLifecycleDetector(BaseDetector):
    """
    Detects a repository that was created and then deleted within 10 minutes.

    State: tracks creation timestamps in memory keyed by repo name.
    In a distributed system this store would be replaced with Redis or a DB.
    """

    def __init__(self) -> None:
        self._creation_times: dict[str, datetime] = {}

    def detect(self, event: GitHubEvent) -> Optional[Alert]:
        if isinstance(event, RepoCreatedEvent):
            self._creation_times[event.repo_name] = event.created_at
            return None

        if isinstance(event, RepoDeletedEvent):
            created_at = self._creation_times.pop(event.repo_name, None)
            if created_at is None:
                return None   # We didn't see the creation — ignore

            delta = (event.deleted_at - created_at).total_seconds()
            if delta < DELETION_THRESHOLD_SECONDS:
                return Alert(
                    title="Repository created and deleted rapidly",
                    description=(
                        f"Repo '{event.repo_name}' was created and deleted "
                        f"in {int(delta)} seconds "
                        f"(threshold: {DELETION_THRESHOLD_SECONDS}s). "
                        f"Deleted by '{event.deleted_by}'."
                    ),
                    raw_event=event.raw,
                )

        return None
