from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum


class EventType(str, Enum):
    PUSH = "push"
    TEAM_CREATED = "team_created"
    REPO_CREATED = "repo_created"
    REPO_DELETED = "repo_deleted"


@dataclass
class PushEvent:
    event_type: EventType = EventType.PUSH
    repo_name: str = ""
    pusher: str = ""
    pushed_at: datetime = field(default_factory=datetime.utcnow)
    ref: str = ""           # e.g. "refs/heads/main"
    raw: dict = field(default_factory=dict, repr=False)


@dataclass
class TeamCreatedEvent:
    event_type: EventType = EventType.TEAM_CREATED
    team_name: str = ""
    team_id: int = 0
    created_by: str = ""
    raw: dict = field(default_factory=dict, repr=False)


@dataclass
class RepoCreatedEvent:
    event_type: EventType = EventType.REPO_CREATED
    repo_name: str = ""
    created_by: str = ""
    created_at: datetime = field(default_factory=datetime.utcnow)
    raw: dict = field(default_factory=dict, repr=False)


@dataclass
class RepoDeletedEvent:
    event_type: EventType = EventType.REPO_DELETED
    repo_name: str = ""
    deleted_by: str = ""
    deleted_at: datetime = field(default_factory=datetime.utcnow)
    raw: dict = field(default_factory=dict, repr=False)


# Union type for type hints throughout the codebase
GitHubEvent = PushEvent | TeamCreatedEvent | RepoCreatedEvent | RepoDeletedEvent
