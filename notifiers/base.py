from abc import ABC, abstractmethod
from events.alert import Alert


class BaseNotifier(ABC):
    """
    All notifiers must implement this interface.
    Each notifier delivers an alert through one specific channel.
    """

    @abstractmethod
    def notify(self, alert: Alert) -> None:
        ...
