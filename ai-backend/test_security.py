"""
Regression tests for the MADA local-server hardening.

Covers:
  1. Host / Content-Type request guard
  2. Secret redaction on the /chat project context
  3. Safe XML parsing (DOCTYPE / ENTITY declarations are rejected)

No external AI API or Ollama request is made.
"""

import http.client
import json
import threading
import unittest
from http.server import ThreadingHTTPServer
from unittest.mock import MagicMock, patch

from app import stdlib_server
from app.stdlib_server import MADARequestHandler, analyze_xml_content


class RequestGuardTests(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), MADARequestHandler)
        cls.port = cls.server.server_address[1]
        cls.thread = threading.Thread(
            target=cls.server.serve_forever, daemon=True
        )
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join(timeout=5)

    def request(self, method, path, body=None, headers=None):
        connection = http.client.HTTPConnection("127.0.0.1", self.port)
        connection.request(method, path, body, headers or {})
        response = connection.getresponse()
        data = response.read()
        connection.close()
        return response.status, data

    def test_normal_get_is_allowed(self):
        status, _ = self.request("GET", "/health")
        self.assertEqual(status, 200)

    def test_foreign_host_header_is_rejected_on_get(self):
        status, _ = self.request(
            "GET", "/health", headers={"Host": "evil.example.com:8000"}
        )
        self.assertEqual(status, 403)

    def test_foreign_host_header_is_rejected_on_post(self):
        status, _ = self.request(
            "POST", "/chat/clear", "{}",
            {"Host": "evil.example.com", "Content-Type": "application/json"},
        )
        self.assertEqual(status, 403)

    def test_localhost_host_header_is_allowed(self):
        status, _ = self.request(
            "GET", "/health", headers={"Host": f"localhost:{self.port}"}
        )
        self.assertEqual(status, 200)

    def test_text_plain_post_is_rejected(self):
        status, _ = self.request(
            "POST", "/chat/clear", "{}", {"Content-Type": "text/plain"}
        )
        self.assertEqual(status, 415)

    def test_missing_content_type_post_is_rejected(self):
        status, _ = self.request("POST", "/chat/clear", "{}")
        self.assertEqual(status, 415)

    def test_json_post_with_charset_is_allowed(self):
        status, _ = self.request(
            "POST", "/chat/clear", "{}",
            {"Content-Type": "application/json; charset=utf-8"},
        )
        self.assertEqual(status, 200)

    def test_chat_project_context_is_redacted_before_provider(self):
        secret = "MADA_CHAT_SECRET_123456"
        provider = MagicMock()
        provider.generate_response.return_value = "ok"

        body = json.dumps({
            "message": "Explain this config",
            "project_context": (
                f'<db:config password="{secret}" user="scott"/>\n'
                f"db.password={secret}"
            ),
        })

        with patch.dict(
            stdlib_server.ACTIVE_CONFIG,
            {"provider": "ollama", "model": "test-model", "api_key": None},
        ), patch.object(
            stdlib_server, "get_active_provider", return_value=provider
        ):
            status, _ = self.request(
                "POST", "/chat", body, {"Content-Type": "application/json"}
            )

        self.assertEqual(status, 200)
        sent = json.dumps(provider.generate_response.call_args[0][0])
        self.assertNotIn(secret, sent)
        self.assertIn("[REDACTED]", sent)

        stdlib_server.CHAT_HISTORY.clear()


class SafeXmlParsingTests(unittest.TestCase):

    DOCTYPE_XML = (
        '<?xml version="1.0"?>'
        '<!DOCTYPE x [<!ENTITY a "aaa">]>'
        "<mule>&a;</mule>"
    )

    def test_doctype_is_rejected_by_every_analyzer(self):
        result = analyze_xml_content("bad.xml", self.DOCTYPE_XML)

        self.assertEqual(result["status"], "partial")
        self.assertEqual(result["analyses"], {})

        failed = {item["analyzer"] for item in result["errors"]}
        self.assertEqual(
            failed,
            {
                "xml_structure",
                "flow_analysis",
                "connector_analysis",
                "dataweave_analysis",
                "error_handling_analysis",
            },
        )

    def test_normal_mule_xml_still_analyzes(self):
        xml = (
            '<?xml version="1.0" encoding="UTF-8"?>'
            '<mule xmlns="http://www.mulesoft.org/schema/mule/core">'
            '<flow name="demoFlow"><logger message="hi"/></flow>'
            "</mule>"
        )
        result = analyze_xml_content("demo.xml", xml)
        self.assertEqual(result["status"], "success")
        self.assertEqual(result["errors"], [])


if __name__ == "__main__":
    unittest.main()