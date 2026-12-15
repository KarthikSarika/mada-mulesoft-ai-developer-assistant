import unittest

from app.agents.mule_log_analyzer import MuleLogAnalyzer


SAMPLE_LOG = """
2026-11-26 10:15:01 INFO [main] org.mule.runtime INFO: Application starting
2026-11-26 10:15:03 INFO [main] org.mule.runtime INFO: Application started successfully
2026-11-26 10:16:10 WARN [worker-1] org.mule.runtime WARN: Retry attempt in progress
2026-11-26 10:17:20 ERROR [worker-2] org.mule.runtime ERROR: DB:CONNECTIVITY Unable to connect to database
java.sql.SQLException: Connection refused
    at org.postgresql.Driver.connect(Driver.java:123)
Caused by: java.net.ConnectException: Connection refused
    at java.net.Socket.connect(Socket.java:456)
2026-11-26 10:18:30 ERROR [worker-3] org.mule.runtime ERROR: HTTP:TIMEOUT Request timed out
2026-11-26 10:19:40 ERROR [worker-4] org.mule.runtime ERROR: MULE:EXPRESSION DataWeave expression failed
java.lang.NullPointerException: Cannot invoke method on null
    at com.example.Transform.execute(Transform.java:45)
2026-11-26 10:20:50 FATAL [main] org.mule.runtime FATAL: Application startup failed
"""


class MuleLogAnalyzerTests(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.analyzer = MuleLogAnalyzer()
        cls.result = cls.analyzer.analyze_content(
            SAMPLE_LOG, "sample-mule-runtime.log"
        )
        cls.codes = set()
        cls.exceptions = set()
        for finding in cls.result["findings"]:
            cls.codes.update(finding["mule_error_codes"])
            cls.exceptions.update(finding["java_exceptions"])

    def test_findings_are_detected(self):
        self.assertGreaterEqual(self.result["total_findings"], 4)

    def test_log_levels_are_summarised(self):
        self.assertIn("ERROR", self.result["log_level_summary"])
        self.assertIn("FATAL", self.result["log_level_summary"])

    def test_mule_error_codes_are_extracted(self):
        for code in ("DB:CONNECTIVITY", "HTTP:TIMEOUT", "MULE:EXPRESSION"):
            self.assertIn(code, self.codes)

    def test_java_exceptions_are_extracted(self):
        self.assertTrue(
            any("NullPointerException" in item for item in self.exceptions)
        )
        self.assertTrue(
            any("SQLException" in item for item in self.exceptions)
        )

    def test_report_can_be_generated(self):
        self.assertTrue(self.analyzer.get_report())


if __name__ == "__main__":
    unittest.main()