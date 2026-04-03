import pytest
from datetime import datetime, timezone, timedelta
from events.models import RepoCreatedEvent, RepoDeletedEvent
from detectors.repo_lifecycle_detector import RepoLifecycleDetector, DELETION_THRESHOLD_SECONDS


@pytest.fixture
def detector():
    return RepoLifecycleDetector()


BASE_TIME = datetime(2024, 1, 15, 12, 0, 0, tzinfo=timezone.utc)


def make_created(repo_name="org/repo", offset_seconds=0):
    return RepoCreatedEvent(
        repo_name=repo_name,
        created_by="alice",
        created_at=BASE_TIME + timedelta(seconds=offset_seconds),
    )


def make_deleted(repo_name="org/repo", offset_seconds=300):
    return RepoDeletedEvent(
        repo_name=repo_name,
        deleted_by="alice",
        deleted_at=BASE_TIME + timedelta(seconds=offset_seconds),
    )


def test_create_then_fast_delete_is_suspicious(detector):
    detector.detect(make_created())
    alert = detector.detect(make_deleted(offset_seconds=300))   # 5 minutes
    assert alert is not None


def test_create_then_slow_delete_is_not_suspicious(detector):
    detector.detect(make_created())
    alert = detector.detect(make_deleted(offset_seconds=700))   # ~12 minutes
    assert alert is None


def test_delete_at_exact_threshold_is_not_suspicious(detector):
    detector.detect(make_created())
    alert = detector.detect(make_deleted(offset_seconds=DELETION_THRESHOLD_SECONDS))
    assert alert is None


def test_delete_without_prior_create_is_ignored(detector):
    # We never saw the creation — should not raise or alert
    alert = detector.detect(make_deleted())
    assert alert is None


def test_creation_event_alone_returns_no_alert(detector):
    alert = detector.detect(make_created())
    assert alert is None


def test_two_repos_tracked_independently(detector):
    detector.detect(make_created(repo_name="org/repo-a"))
    detector.detect(make_created(repo_name="org/repo-b"))

    # repo-a deleted slowly — safe
    alert_a = detector.detect(make_deleted(repo_name="org/repo-a", offset_seconds=700))
    assert alert_a is None

    # repo-b deleted quickly — suspicious
    alert_b = detector.detect(make_deleted(repo_name="org/repo-b", offset_seconds=120))
    assert alert_b is not None
