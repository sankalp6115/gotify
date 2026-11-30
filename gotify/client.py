from __future__ import annotations

import requests

from .exceptions import NotificationError


class Gotify:
    """Lightweight client for sending notifications to a self-hosted Gotify server."""

    def __init__(self, server: str, token: str, timeout: float = 5.0) -> None:
        server = (server or "").strip().rstrip("/")
        token = (token or "").strip()

        if not server.startswith(("http://", "https://")):
            raise NotificationError(
                "Gotify server URL is required and must start with http:// or https://."
            )
        if not token:
            raise NotificationError("Gotify token is required.")

        self.url = f"{server}/message"
        self.timeout = timeout
        self.headers = {
            "Authorization": f"Bearer {token}",
            "Accept": "application/json",
        }

    def send(self, title: str, message: str, priority: int = 5) -> None:
        """Send a notification message with the given title, message, and priority."""
        try:
            response = requests.post(
                self.url,
                json={"title": title, "message": message, "priority": priority},
                timeout=self.timeout,
                headers=self.headers,
            )
            response.raise_for_status()
        except requests.RequestException as exc:
            raise NotificationError(f"Failed to send Gotify notification: {exc}") from exc

    def success(self, title: str, message: str) -> None:
        """Send a success notification (priority 4)."""
        self.send(title, f"[SUCCESS]: {message}", 4)

    def info(self, title: str, message: str) -> None:
        """Send an informational notification (priority 3)."""
        self.send(title, f"[INFO]: {message}", 3)

    def warning(self, title: str, message: str) -> None:
        """Send a warning notification (priority 7)."""
        self.send(title, f"[WARNING]: {message}", 7)

    def error(self, title: str, message: str) -> None:
        """Send an error notification (priority 10)."""
        self.send(title, f"[ERROR]: {message}", 10)
