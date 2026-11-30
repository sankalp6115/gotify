from __future__ import annotations

import io
import os
import unittest
from contextlib import redirect_stderr
from unittest.mock import MagicMock, patch

import requests

from gotify import Gotify, NotificationError
from gotify.gotify_cli import main


class TestGotifyClient(unittest.TestCase):
    def test_init_normalizes_server_url(self) -> None:
        client = Gotify("https://gotify.example.com/", "app-token")
        self.assertEqual(client.server, "https://gotify.example.com")
        self.assertEqual(client.url, "https://gotify.example.com/message")
        self.assertEqual(client.headers["Authorization"], "Bearer app-token")

    def test_init_falls_back_to_env_vars(self) -> None:
        with patch.dict(
            os.environ,
            {"GOTIFY_SERVER": "http://localhost:8080/", "GOTIFY_TOKEN": "env-token"},
            clear=True,
        ):
            client = Gotify()
        self.assertEqual(client.url, "http://localhost:8080/message")
        self.assertEqual(client.token, "env-token")

    def test_init_raises_on_missing_credentials(self) -> None:
        with patch.dict(os.environ, {}, clear=True):
            with self.assertRaises(NotificationError):
                Gotify()
            with self.assertRaises(NotificationError):
                Gotify("https://gotify.example.com", None)

    def test_init_raises_on_invalid_scheme(self) -> None:
        with self.assertRaises(NotificationError):
            Gotify("gotify.example.com", "app-token")

    @patch("gotify.gotify.requests.post")
    def test_send_posts_expected_payload(self, mock_post: MagicMock) -> None:
        mock_response = MagicMock()
        mock_post.return_value = mock_response

        client = Gotify("https://gotify.example.com", "app-token", timeout=10.0)
        client.send("Backup", "Completed", priority=8)

        mock_post.assert_called_once_with(
            "https://gotify.example.com/message",
            json={"title": "Backup", "message": "Completed", "priority": 8},
            timeout=10.0,
            headers={"Authorization": "Bearer app-token", "Accept": "application/json"},
        )
        mock_response.raise_for_status.assert_called_once()

    @patch("gotify.gotify.requests.post")
    def test_level_helpers_send_expected_prefix_and_priority(self, mock_post: MagicMock) -> None:
        client = Gotify("https://gotify.example.com", "app-token")
        cases = [
            ("success", "[SUCCESS]: ok", 4),
            ("info", "[INFO]: ok", 3),
            ("warning", "[WARNING]: ok", 7),
            ("error", "[ERROR]: ok", 10),
        ]
        for method_name, expected_msg, expected_priority in cases:
            mock_post.reset_mock()
            getattr(client, method_name)("Host", "ok")
            _, kwargs = mock_post.call_args
            self.assertEqual(
                kwargs["json"],
                {"title": "Host", "message": expected_msg, "priority": expected_priority},
            )

    @patch("gotify.gotify.requests.post")
    def test_send_wraps_request_exception_in_notification_error(self, mock_post: MagicMock) -> None:
        mock_post.side_effect = requests.Timeout("timed out")
        client = Gotify("https://gotify.example.com", "app-token")

        with self.assertRaises(NotificationError):
            client.send("Host", "Down")


class TestGotifyCLI(unittest.TestCase):
    @patch("gotify.gotify_cli.load_dotenv")
    @patch("gotify.gotify.requests.post")
    def test_cli_send_with_env_and_priority(self, mock_post: MagicMock, _mock_dotenv: MagicMock) -> None:
        with patch.dict(
            os.environ,
            {"GOTIFY_SERVER": "https://gotify.example.com", "GOTIFY_TOKEN": "cli-token"},
            clear=True,
        ):
            exit_code = main(["-t", "Server", "-m", "Hello", "-p", "7"])

        self.assertEqual(exit_code, 0)
        _, kwargs = mock_post.call_args
        self.assertEqual(kwargs["json"], {"title": "Server", "message": "Hello", "priority": 7})

    @patch("gotify.gotify_cli.load_dotenv")
    @patch("gotify.gotify.requests.post")
    def test_cli_level_option(self, mock_post: MagicMock, _mock_dotenv: MagicMock) -> None:
        exit_code = main(
            [
                "-t",
                "Storage",
                "-m",
                "90% full",
                "-l",
                "warning",
                "--server",
                "https://gotify.example.com",
                "--token",
                "flag-token",
            ]
        )

        self.assertEqual(exit_code, 0)
        _, kwargs = mock_post.call_args
        self.assertEqual(
            kwargs["json"],
            {"title": "Storage", "message": "[WARNING]: 90% full", "priority": 7},
        )

    @patch("gotify.gotify_cli.load_dotenv")
    def test_cli_missing_credentials_returns_error(self, _mock_dotenv: MagicMock) -> None:
        stderr = io.StringIO()
        with patch.dict(os.environ, {}, clear=True), redirect_stderr(stderr):
            exit_code = main(["-t", "Server", "-m", "Hello"])

        self.assertEqual(exit_code, 1)
        self.assertIn("Error:", stderr.getvalue())

    @patch("gotify.gotify_cli.load_dotenv")
    @patch("gotify.gotify.requests.post")
    def test_cli_request_failure_returns_error(self, mock_post: MagicMock, _mock_dotenv: MagicMock) -> None:
        mock_post.side_effect = requests.ConnectionError("refused")
        stderr = io.StringIO()
        with patch.dict(
            os.environ,
            {"GOTIFY_SERVER": "https://gotify.example.com", "GOTIFY_TOKEN": "cli-token"},
            clear=True,
        ), redirect_stderr(stderr):
            exit_code = main(["-t", "Server", "-m", "Hello"])

        self.assertEqual(exit_code, 1)
        self.assertIn("Failed to send Gotify notification", stderr.getvalue())


if __name__ == "__main__":
    unittest.main()
