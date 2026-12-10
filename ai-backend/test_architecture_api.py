
"""
Tests for the MADA Architecture Planning HTTP API.

Uses a local test server and mocked AI provider.
No external AI API or Ollama request is made.
"""

import json
import threading
import unittest

from http.server import ThreadingHTTPServer
from urllib.error import HTTPError
from urllib.request import Request, urlopen
from unittest.mock import MagicMock, patch

from app.stdlib_server import MADARequestHandler


class ArchitecturePlanningAPITests(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.server = ThreadingHTTPServer(
            ("127.0.0.1", 0),
            MADARequestHandler
        )

        cls.port = cls.server.server_address[1]
        cls.base_url = f"http://127.0.0.1:{cls.port}"

        cls.server_thread = threading.Thread(
            target=cls.server.serve_forever,
            daemon=True
        )

        cls.server_thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.server_thread.join(timeout=5)

    def setUp(self):
        self.requirement_specification = {
            "schema_version": "1.0",
            "application_name": "Employee Integration API",
            "original_request": (
                "Read employee files and store records."
            ),
            "requirements": [
                {
                    "id": "REQ-001",
                    "description": "Read employee files."
                }
            ],
            "ready_for_architecture": True,
            "missing_information": [],
            "clarification_questions": []
        }

        self.architecture_plan = {
            "schema_version": "1.0",
            "application_name": "Employee Integration API",
            "planning_status": "completed",
            "ready_for_review": True,
            "applications": [],
            "flows": [],
            "connectors": []
        }

        self.mock_provider = MagicMock()

        self.mock_agent = MagicMock()

        self.mock_agent.analyze.return_value = {
            "success": True,
            "architecture_plan": self.architecture_plan
        }

        self.provider_config = patch(
            "app.stdlib_server.ACTIVE_CONFIG",
            {
                "provider": "ollama",
                "model": "qwen2.5-coder:1.5b",
                "api_key": None
            }
        )

        self.provider_config.start()
        self.addCleanup(self.provider_config.stop)

    def post_json(self, path, payload):

        request = Request(
            self.base_url + path,
            data=json.dumps(payload).encode("utf-8"),
            headers={
                "Content-Type": "application/json"
            },
            method="POST"
        )

        try:
            with urlopen(request, timeout=10) as response:
                return (
                    response.status,
                    json.loads(response.read().decode("utf-8"))
                )

        except HTTPError as error:
            return (
                error.code,
                json.loads(error.read().decode("utf-8"))
            )

    def test_valid_architecture_request(self):

        with patch(
            "app.stdlib_server.get_active_provider",
            return_value=self.mock_provider
        ), patch(
            "app.stdlib_server.ArchitecturePlanningAgent",
            return_value=self.mock_agent
        ):

            status, response = self.post_json(
                "/analyze/architecture",
                {
                    "requirement_specification":
                        self.requirement_specification
                }
            )

        self.assertEqual(status, 200)
        self.assertTrue(response["success"])

        result = response["result"]

        self.assertEqual(result["provider"], "ollama")
        self.assertEqual(result["model"], "qwen2.5-coder:1.5b")

        self.assertEqual(
            result["architecture_plan"],
            self.architecture_plan
        )

        self.mock_agent.analyze.assert_called_once_with(
            self.requirement_specification,
            self.mock_provider,
            "qwen2.5-coder:1.5b"
        )

    def test_missing_requirement_specification(self):

        status, response = self.post_json(
            "/analyze/architecture",
            {}
        )

        self.assertEqual(status, 400)
        self.assertFalse(response["success"])
        self.assertIn(
            "JSON object",
            response["error"]
        )

    def test_empty_requirement_specification(self):

        status, response = self.post_json(
            "/analyze/architecture",
            {
                "requirement_specification": {}
            }
        )

        self.assertEqual(status, 400)
        self.assertFalse(response["success"])
        self.assertIn(
            "cannot be empty",
            response["error"]
        )

    def test_non_dictionary_requirement_specification(self):

        status, response = self.post_json(
            "/analyze/architecture",
            {
                "requirement_specification": "invalid"
            }
        )

        self.assertEqual(status, 400)
        self.assertFalse(response["success"])
        self.assertIn(
            "JSON object",
            response["error"]
        )

    def test_missing_provider_configuration(self):

        with patch(
            "app.stdlib_server.ACTIVE_CONFIG",
            {
                "provider": None,
                "model": None,
                "api_key": None
            }
        ):

            status, response = self.post_json(
                "/analyze/architecture",
                {
                    "requirement_specification":
                        self.requirement_specification
                }
            )

        self.assertEqual(status, 502)
        self.assertFalse(response["success"])
        self.assertIn(
            "Configure an AI provider",
            response["error"]
        )

    def test_architecture_agent_failure(self):

        self.mock_agent.analyze.return_value = {
            "success": False,
            "error": "Mock architecture planning failure."
        }

        with patch(
            "app.stdlib_server.get_active_provider",
            return_value=self.mock_provider
        ), patch(
            "app.stdlib_server.ArchitecturePlanningAgent",
            return_value=self.mock_agent
        ):

            status, response = self.post_json(
                "/analyze/architecture",
                {
                    "requirement_specification":
                        self.requirement_specification
                }
            )

        self.assertEqual(status, 502)
        self.assertFalse(response["success"])
        self.assertEqual(
            response["error"],
            "Mock architecture planning failure."
        )

    def test_architecture_agent_invalid_result(self):

        self.mock_agent.analyze.return_value = {
            "success": True,
            "architecture_plan": None
        }

        with patch(
            "app.stdlib_server.get_active_provider",
            return_value=self.mock_provider
        ), patch(
            "app.stdlib_server.ArchitecturePlanningAgent",
            return_value=self.mock_agent
        ):

            status, response = self.post_json(
                "/analyze/architecture",
                {
                    "requirement_specification":
                        self.requirement_specification
                }
            )

        self.assertEqual(status, 502)
        self.assertFalse(response["success"])
        self.assertIn(
            "invalid architecture plan",
            response["error"]
        )


if __name__ == "__main__":
    unittest.main()
