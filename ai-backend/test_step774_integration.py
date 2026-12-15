import unittest

from app.stdlib_server import analyze_log_content


SAMPLE_LOG = """
2026-12-03 10:30:04 ERROR DB:CONNECTIVITY
2026-12-03 10:30:05 ERROR Database java.sql.SQLException: Connection refused
"""


class LogAnalysisIntegrationTests(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.result = analyze_log_content("database-test.log", SAMPLE_LOG)

    def test_static_analysis_finds_both_errors(self):
        self.assertEqual(self.result["total_findings"], 2)
        self.assertIn(
            "DB:CONNECTIVITY", self.result["findings"][0]["mule_error_codes"]
        )
        self.assertIn(
            "SQLException", self.result["findings"][1]["java_exceptions"][0]
        )

    def test_debugging_recommendations_are_attached(self):
        debugging = self.result["debugging_recommendations"]
        self.assertEqual(debugging["findings_with_matched_rules"], 2)
        self.assertEqual(debugging["findings_without_matched_rules"], 0)

    def test_every_recommendation_has_guidance(self):
        for item in self.result["debugging_recommendations"]["recommendations"]:
            self.assertTrue(item["possible_causes"])
            self.assertTrue(item["components_to_inspect"])
            self.assertTrue(item["troubleshooting_steps"])
            self.assertTrue(item["verification_steps"])

    def test_unsupported_file_type_is_rejected(self):
        with self.assertRaises(ValueError):
            analyze_log_content("notes.pdf", SAMPLE_LOG)

    def test_empty_log_is_rejected(self):
        with self.assertRaises(ValueError):
            analyze_log_content("empty.log", "   ")


if __name__ == "__main__":
    unittest.main()