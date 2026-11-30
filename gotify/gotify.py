from __future__ import annotations

import os
import requests

from .exceptions import NotificationError


class Gotify:
    """Lightweight client for sending notifications to a self-hosted Gotify server."""

    def __init__(
        self,
        server: str | None = None,
        token: str | None = None,
        timeout: float = 5.0,
    ) -> None:
        resolved_server = (server if server is not None else os.getenv("GOTIFY_SERVER") or "").strip().rstrip("/")
        resolved_token = (token if token is not None else os.getenv("GOTIFY_TOKEN") or "").strip()

        if not resolved_server:
            raise NotificationError(
                "Gotify server URL is required (pass `server` or set `GOTIFY_SERVER`)."
            )
        if not resolved_server.startswith(("http://", "https://")):
            raise NotificationError(
                "Gotify server URL must start with 'http://' or 'https://'."
            )
        if not resolved_token:
            raise NotificationError(
                "Gotify token is required (pass `token` or set `GOTIFY_TOKEN`)."
            )

        self.server = resolved_server
        self.token = resolved_token
        self.timeout = timeout
        self.url = f"{resolved_server}/message"
        self.headers = {
            "Authorization": f"Bearer {resolved_token}",
            "Accept": "application/json",
        }

    def send(self, title: str, message: str, priority: int = 5) -> None:
        """Send a notification message with the given title, message, and priority."""
        try:
            response = requests.post(
                self.url,
                json={
                    "title": title,
                    "message": message,
                    "priority": priority,
                },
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
