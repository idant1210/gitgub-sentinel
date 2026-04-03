import pytest
from datetime import datetime, timezone
from events.models import PushEvent, TeamCreatedEvent
from detectors.push_time_detector import PushTimeDetector


@pytest.fixture
def detector():
    return PushTimeDetector()


def make_push(hour: int) -> PushEvent:
    return PushEvent(
        repo_name="org/repo",
        pusher="alice",
        pushed_at=datetime(2024, 1, 15, hour, 30, tzinfo=timezone.utc),
    )


def test_push_at_14_is_suspicious(detector):
    assert detector.detect(make_push(14)) is not None


def test_push_at_15_is_suspicious(detector):
    assert detector.detect(make_push(15)) is not None


def test_push_at_16_is_not_suspicious(detector):
    # 16:00 is outside the window (window is [14, 16) exclusive of 16)
    assert detector.detect(make_push(16)) is None


def test_push_at_13_is_not_suspicious(detector):
    assert detector.detect(make_push(13)) is None


def test_push_at_midnight_is_not_suspicious(detector):
    assert detector.detect(make_push(0)) is None


def test_non_push_event_is_ignored(detector):
    # Detectors must silently ignore event types they don't own
    other_event = TeamCreatedEvent(team_name="normal-team", created_by="bob")
    assert detector.detect(other_event) is None
