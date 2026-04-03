from abc import ABC, abstractmethod
from typing import Optional
from events.models import GitHubEvent
from events.alert import Alert


class BaseDetector(ABC):
    """
    All detectors must implement this interface.
    Each detector is responsible for exactly one suspicious behavior.
    detect() returns an Alert if the behavior is found, otherwise None.
    """

    @abstractmethod
    def detect(self, event: GitHubEvent) -> Optional[Alert]:
        ...
