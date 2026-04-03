import pytest
from events.models import TeamCreatedEvent, PushEvent
from detectors.team_name_detector import TeamNameDetector


@pytest.fixture
def detector():
    return TeamNameDetector()


@pytest.mark.parametrize("name", [
    "hackers",
    "hacker-group",
    "HACKER_SQUAD",      # case insensitive
    "hacker",
])
def test_hacker_prefix_is_suspicious(detector, name):
    event = TeamCreatedEvent(team_name=name, created_by="bob")
    assert detector.detect(event) is not None


@pytest.mark.parametrize("name", [
    "engineering",
    "frontend",
    "not-a-hacker",      # contains 'hacker' but doesn't start with it
    "backend-hackers",   # suffix, not prefix
])
def test_normal_names_are_not_suspicious(detector, name):
    event = TeamCreatedEvent(team_name=name, created_by="bob")
    assert detector.detect(event) is None


def test_non_team_event_is_ignored(detector):
    push = PushEvent(repo_name="org/repo", pusher="alice")
    assert detector.detect(push) is None
