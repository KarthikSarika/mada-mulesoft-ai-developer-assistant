import unittest
from pathlib import Path

from app.agents.flow_analysis_agent import FlowAnalysisAgent


SAMPLE_XML = Path(__file__).resolve().parent / "sample-mule.xml"


class FlowAnalysisTests(unittest.TestCase):

    def test_sample_mule_xml(self):
        result = FlowAnalysisAgent().analyze_file(str(SAMPLE_XML))

        self.assertEqual(result["flow_count"], 1)
        self.assertEqual(result["subflow_count"], 1)

        names = [flow["name"] for flow in result["flows"]]
        self.assertEqual(names, ["getEmployeeFlow", "fetchEmployeeSubflow"])

        steps = {flow["name"]: flow["step_count"] for flow in result["flows"]}
        self.assertEqual(steps["getEmployeeFlow"], 4)
        self.assertEqual(steps["fetchEmployeeSubflow"], 1)


if __name__ == "__main__":
    unittest.main()