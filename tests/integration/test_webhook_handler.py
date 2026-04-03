import json
import pytest
from pathlib import Path
from fastapi.testclient import TestClient
from unittest.mock import MagicMock, patch

from main import app
from server.webhook_handler import set_engine
from notifiers.base import BaseNotifier

FIXTURES_DIR = Path(__file__).parent.parent / "fixtures"


class CapturingNotifier(BaseNotifier):
    """Test notifier that collects alerts instead of printing them."""
    def __init__(self):
        self.alerts = []

    def notify(self, alert):
        self.alerts.append(alert)


@pytest.fixture
def capturing_notifier():
    return CapturingNotifier()


@pytest.fixture
def client(capturing_notifier):
    from detectors.push_time_detector import PushTimeDetector
    from detectors.team_name_detector import TeamNameDetector
    from detectors.repo_lifecycle_detector import RepoLifecycleDetector
    from engine import DetectorEngine

    engine = DetectorEngine(
        detectors=[PushTimeDetector(), TeamNameDetector(), RepoLifecycleDetector()],
        notifiers=[capturing_notifier],
    )
    set_engine(engine)
    return TestClient(app)


def load_fixture(filename: str) -> dict:
    return json.loads((FIXTURES_DIR / filename).read_text())


def test_push_in_suspicious_window_triggers_alert(client, capturing_notifier):
    payload = load_fixture("push_event_suspicious.json")
    response = client.post("/webhook", json=payload, headers={"X-GitHub-Event": "push"})
    assert response.status_code == 200
    assert len(capturing_notifier.alerts) == 1
    assert "push" in capturing_notifier.alerts[0].title.lower()


def test_push_outside_suspicious_window_no_alert(client, capturing_notifier):
    payload = load_fixture("push_event_safe.json")
    response = client.post("/webhook", json=payload, headers={"X-GitHub-Event": "push"})
    assert response.status_code == 200
    assert len(capturing_notifier.alerts) == 0


def test_hacker_team_creation_triggers_alert(client, capturing_notifier):
    payload = load_fixture("team_created_hacker.json")
    response = client.post("/webhook", json=payload, headers={"X-GitHub-Event": "team"})
    assert response.status_code == 200
    assert len(capturing_notifier.alerts) == 1


def test_unknown_event_type_is_ignored(client, capturing_notifier):
    response = client.post("/webhook", json={}, headers={"X-GitHub-Event": "ping"})
    assert response.status_code == 200
    assert len(capturing_notifier.alerts) == 0
