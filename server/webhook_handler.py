from fastapi import APIRouter, Request, HTTPException
from datetime import datetime, timezone

from events.models import (
    PushEvent, TeamCreatedEvent, RepoCreatedEvent, RepoDeletedEvent,
)
from engine import DetectorEngine

router = APIRouter()
_engine: DetectorEngine | None = None


def set_engine(engine: DetectorEngine) -> None:
    """Called at startup to inject the engine."""
    global _engine
    _engine = engine


@router.post("/webhook")
async def receive_webhook(request: Request):
    event_type = request.headers.get("X-GitHub-Event", "")
    payload = await request.json()

    event = _parse_event(event_type, payload)
    if event is None:
        # Unrecognized event — acknowledge receipt but take no action
        return {"status": "ignored", "event_type": event_type}

    _engine.process(event)
    return {"status": "ok"}


def _parse_event(event_type: str, payload: dict):
    """
    Converts a raw GitHub webhook payload into a typed event model.
    Returns None for event types we do not handle.
    """
    if event_type == "push":
        # GitHub sends the timestamp as "repository.pushed_at" (Unix epoch)
        pushed_at_ts = payload.get("repository", {}).get("pushed_at", 0)
        return PushEvent(
            repo_name=payload.get("repository", {}).get("full_name", ""),
            pusher=payload.get("pusher", {}).get("name", ""),
            pushed_at=datetime.fromtimestamp(pushed_at_ts, tz=timezone.utc),
            ref=payload.get("ref", ""),
            raw=payload,
        )

    if event_type == "team":
        action = payload.get("action", "")
        if action != "created":
            return None
        team = payload.get("team", {})
        sender = payload.get("sender", {})
        return TeamCreatedEvent(
            team_name=team.get("name", ""),
            team_id=team.get("id", 0),
            created_by=sender.get("login", ""),
            raw=payload,
        )

    if event_type == "repository":
        action = payload.get("action", "")
        repo = payload.get("repository", {})
        sender = payload.get("sender", {})
        now = datetime.now(tz=timezone.utc)

        if action == "created":
            # GitHub does not send a separate timestamp on creation payloads;
            # we record the time we received the event.
            return RepoCreatedEvent(
                repo_name=repo.get("full_name", ""),
                created_by=sender.get("login", ""),
                created_at=now,
                raw=payload,
            )

        if action == "deleted":
            return RepoDeletedEvent(
                repo_name=repo.get("full_name", ""),
                deleted_by=sender.get("login", ""),
                deleted_at=now,
                raw=payload,
            )

    return None
