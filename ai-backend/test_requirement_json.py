import unittest

from app.agents.requirement_analysis_agent import RequirementAnalysisAgent


class RequirementJsonParsingTests(unittest.TestCase):

    def setUp(self):
        self.agent = RequirementAnalysisAgent()

    def test_normal_json(self):
        result = self.agent._parse_json_response(
            '{"application_name": "Employee Integration", "requirements": []}'
        )
        self.assertEqual(result["application_name"], "Employee Integration")

    def test_markdown_wrapped_json(self):
        result = self.agent._parse_json_response(
            '```json\n{"application_name": "Employee Integration", '
            '"requirements": []}\n```'
        )
        self.assertEqual(result["application_name"], "Employee Integration")

    def test_invalid_json_is_rejected(self):
        with self.assertRaises(ValueError):
            self.agent._parse_json_response(
                '{"application_name": "Employee Integration"'
            )

    def test_empty_response_is_rejected(self):
        with self.assertRaises(ValueError):
            self.agent._parse_json_response("")

    def test_json_array_is_rejected(self):
        with self.assertRaises(ValueError):
            self.agent._parse_json_response(
                '[{"application_name": "Employee Integration"}]'
            )


if __name__ == "__main__":
    unittest.main()