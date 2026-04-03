from events.alert import Alert
from notifiers.base import BaseNotifier

# ANSI color codes (work in Windows Terminal / PowerShell 7+)
RED    = "\033[91m"
YELLOW = "\033[93m"
CYAN   = "\033[96m"
RESET  = "\033[0m"
BOLD   = "\033[1m"

SEVERITY_COLOR = {
    "HIGH":   RED,
    "MEDIUM": YELLOW,
    "LOW":    CYAN,
}


class ConsoleNotifier(BaseNotifier):
    """
    Prints a formatted alert to stdout.
    Color-codes output by severity level.
    """

    def notify(self, alert: Alert) -> None:
        color = SEVERITY_COLOR.get(alert.severity, CYAN)
        print(
            f"\n{color}{BOLD}[ALERT — {alert.severity}]{RESET} "
            f"{alert.detected_at.strftime('%Y-%m-%d %H:%M:%S UTC')}\n"
            f"{BOLD}{alert.title}{RESET}\n"
            f"{alert.description}\n"
            f"{'─' * 60}"
        )
