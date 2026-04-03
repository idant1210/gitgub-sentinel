from typing import List
from events.models import GitHubEvent
from detectors.base import BaseDetector
from notifiers.base import BaseNotifier


class DetectorEngine:
    """
    Orchestrates detection and notification.

    Receives a parsed event, runs it through every registered detector,
    and passes any resulting alerts to every registered notifier.

    Neither detectors nor notifiers need to know about each other.
    """

    def __init__(
        self,
        detectors: List[BaseDetector],
        notifiers: List[BaseNotifier],
    ) -> None:
        self._detectors = detectors
        self._notifiers = notifiers

    @classmethod
    def create(cls) -> "DetectorEngine":
        """Auto-discover and instantiate all registered subclasses."""
        import detectors  # noqa: F401 — triggers subclass registration
        import notifiers  # noqa: F401 — triggers subclass registration

        detectors_list = [sub() for sub in BaseDetector.__subclasses__()]
        notifiers_list = [sub() for sub in BaseNotifier.__subclasses__()]
        return cls(detectors=detectors_list, notifiers=notifiers_list)

    def process(self, event: GitHubEvent) -> None:
        for detector in self._detectors:
            alert = detector.detect(event)
            if alert is not None:
                for notifier in self._notifiers:
                    notifier.notify(alert)
