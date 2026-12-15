import copy
import json
import unittest

from app.agents.mule_log_analyzer import MuleLogAnalyzer
from app.agents.debugging_recommendation_agent import (
    DebuggingRecommendationAgent,
)


# (name, log line, expected rule)
#   rule name  -> a matched recommendation is expected
#   "FALLBACK" -> an unmatched finding with generic guidance is expected
#   None       -> no findings and no recommendations are expected
SCENARIOS = [
    ("Database connectivity",
     "2026-12-03 10:30:04 ERROR DB:CONNECTIVITY", "DB:CONNECTIVITY"),
    ("SQL exception",
     "2026-12-03 10:30:05 ERROR Database java.sql.SQLException: Connection refused",
     "SQLException"),
    ("HTTP connectivity",
     "2026-12-03 10:30:06 ERROR HTTP:CONNECTIVITY", "HTTP:CONNECTIVITY"),
    ("HTTP timeout",
     "2026-12-03 10:30:07 ERROR HTTP:TIMEOUT", "HTTP:TIMEOUT"),
    ("DataWeave expression",
     "2026-12-03 10:30:08 ERROR MULE:EXPRESSION", "MULE:EXPRESSION"),
    ("Retry exhausted",
     "2026-12-03 10:30:09 ERROR MULE:RETRY_EXHAUSTED", "MULE:RETRY_EXHAUSTED"),
    ("Null pointer exception",
     "2026-12-03 10:30:10 ERROR Application java.lang.NullPointerException: Unexpected null",
     "NullPointerException"),
    ("Missing Java class",
     "2026-12-03 10:30:11 ERROR Application java.lang.ClassNotFoundException: MissingClass",
     "ClassNotFoundException"),
    ("Out of memory",
     "2026-12-03 10:30:12 ERROR Application java.lang.OutOfMemoryError: Java heap space",
     "OutOfMemoryError"),
    ("Unknown error fallback",
     "2026-12-03 10:30:13 ERROR Application UNKNOWN_RUNTIME_FAILURE", "FALLBACK"),
    ("INFO-only log",
     "2026-12-03 10:30:14 INFO Application Application started successfully", None),
]


class DebuggingScenarioTests(unittest.TestCase):

    def run_scenario(self, name, log_line, expected_rule):
        analysis = MuleLogAnalyzer().analyze_content(
            log_line, source=f"{name}.log"
        )
        original_findings = copy.deepcopy(analysis["findings"])

        result = DebuggingRecommendationAgent().analyze(analysis)
        recommendations = result.get("recommendations", [])

        self.assertEqual(
            analysis["findings"], original_findings,
            "recommendation agent modified the original findings",
        )

        if expected_rule is None:
            self.assertEqual(analysis["total_findings"], 0)
            self.assertEqual(len(recommendations), 0)
            return

        if expected_rule == "FALLBACK":
            self.assertEqual(analysis["total_findings"], 1)
            self.assertEqual(result["findings_without_matched_rules"], 1)
            finding_id = analysis["findings"][0]["id"]
            fallback = next(
                (r for r in recommendations if r.get("finding_id") == finding_id),
                None,
            )
            self.assertIsNotNone(fallback)
            self.assertFalse(fallback.get("matched_rules"))
            self.assertTrue(fallback.get("troubleshooting_steps"))
            self.assertTrue(fallback.get("note"))
            return

        matched = [
            r for r in recommendations
            if expected_rule in r.get("matched_rules", [])
        ]
        self.assertTrue(matched, f"rule {expected_rule!r} was not matched")
        for key in ("possible_causes", "components_to_inspect",
                    "troubleshooting_steps", "verification_steps", "note"):
            self.assertTrue(matched[0].get(key), key)

    def test_scenarios(self):
        for name, log_line, expected_rule in SCENARIOS:
            with self.subTest(scenario=name):
                self.run_scenario(name, log_line, expected_rule)

    def test_sensitive_data_is_redacted(self):
        secret = "MADA_TEST_SECRET_987654"
        email = "test@example.com"
        content = (
            "2026-12-03 10:30:04 ERROR Database "
            f"password={secret} user={email} DB:CONNECTIVITY"
        )
        result = MuleLogAnalyzer().analyze_content(
            content, source="redaction-test.log"
        )
        serialized = json.dumps(result)
        self.assertNotIn(secret, serialized)
        self.assertNotIn(email, serialized)
        self.assertIn("[REDACTED]", serialized)


if __name__ == "__main__":
    unittest.main()