import unittest
from copy import deepcopy

from app.agents.debugging_recommendation_agent import (
    DebuggingRecommendationAgent,
)


SAMPLE_ANALYSIS = {
    "source": "sample-db-error.log",
    "findings": [
        {
            "id": "MADA-LOG-001",
            "severity": "HIGH",
            "mule_error_codes": ["DB:CONNECTIVITY"],
            "java_exceptions": ["java.sql.SQLException"],
            "evidence": "DB:CONNECTIVITY java.sql.SQLException: Connection refused",
        },
        {
            "id": "MADA-LOG-002",
            "severity": "HIGH",
            "mule_error_codes": [],
            "java_exceptions": ["java.lang.NullPointerException"],
            "evidence": "Transform Message NullPointerException",
        },
        {
            "id": "MADA-LOG-003",
            "severity": "HIGH",
            "mule_error_codes": [],
            "java_exceptions": [],
            "evidence": "Unknown runtime error",
        },
    ],
}


class DebuggingRecommendationAgentTests(unittest.TestCase):

    def setUp(self):
        self.analysis = deepcopy(SAMPLE_ANALYSIS)
        self.result = DebuggingRecommendationAgent().analyze(self.analysis)

    def test_counts(self):
        self.assertEqual(self.result["total_findings"], 3)
        self.assertEqual(self.result["findings_with_matched_rules"], 2)
        self.assertEqual(self.result["findings_without_matched_rules"], 1)

    def test_database_recommendation(self):
        db = self.result["recommendations"][0]
        self.assertIn("DB:CONNECTIVITY", db["matched_rules"])
        self.assertIn("SQLException", db["matched_rules"])
        for key in ("possible_causes", "components_to_inspect",
                    "troubleshooting_steps", "verification_steps"):
            self.assertTrue(db[key], key)

    def test_null_pointer_recommendation(self):
        npe = self.result["recommendations"][1]
        self.assertIn("NullPointerException", npe["matched_rules"])

    def test_unknown_error_gets_low_confidence_fallback(self):
        fallback = self.result["recommendations"][2]
        self.assertEqual(fallback["confidence"], "low")
        self.assertTrue(fallback["troubleshooting_steps"])

    def test_input_is_not_modified(self):
        self.assertEqual(self.analysis, SAMPLE_ANALYSIS)


if __name__ == "__main__":
    unittest.main()