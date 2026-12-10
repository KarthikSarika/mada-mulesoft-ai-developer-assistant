
"""
Tests for MADA Architecture Planning Agent.

Uses a mock AI provider. No external API calls are made.
"""

import unittest
from copy import deepcopy

from app.agents.architecture_planning_agent import (
    ArchitecturePlanningAgent,
)


class MockProvider:
    """Mock provider implementing the MADA AI provider interface."""

    def __init__(self, response):
        self.response = response
        self.last_messages = None
        self.last_model = None
        self.last_max_output_tokens = None

    def generate_response(
        self,
        messages,
        model,
        max_output_tokens=None,
    ):
        self.last_messages = messages
        self.last_model = model
        self.last_max_output_tokens = max_output_tokens
        return self.response


class ArchitecturePlanningAgentTests(unittest.TestCase):


    def test_unknown_connector_reference_is_removed(self):
        response = deepcopy(self.valid_response)

        response["architecture_decisions"] = [
            {
                "id": "DEC-001",
                "title": "Employee integration decision",
                "description": "Use SFTP and PostgreSQL connectors.",
                "decision_type": "requirement_driven",
                "evidence_type": "explicit",
                "confidence": "high",
                "connector_ids": ["CONN-001", "CONN-999"],
                "requirement_ids": ["REQ-001", "REQ-002"],
                "rationale": "Both systems are explicitly requested.",
            }
        ]

        result = self.agent._normalize_architecture_plan(
            response,
            self.requirements,
        )

        decision = result["architecture_decisions"][0]

        self.assertEqual(
            decision["connector_ids"],
            ["CONN-001"],
        )

        self.assertTrue(
            any(
                "CONN-999" in warning
                for warning in result["validation_warnings"]
            )
        )

        self.assertFalse(result["ready_for_review"])

    def test_valid_architecture_references_are_preserved(self):
        response = deepcopy(self.valid_response)

        response["architecture_decisions"] = [
            {
                "id": "DEC-001",
                "title": "Employee integration decision",
                "description": "Use SFTP and PostgreSQL connectors.",
                "decision_type": "requirement_driven",
                "evidence_type": "explicit",
                "confidence": "high",
                "connector_ids": ["CONN-001", "CONN-002"],
                "requirement_ids": ["REQ-001", "REQ-002"],
                "rationale": "Both systems are explicitly requested.",
            }
        ]

        result = self.agent._normalize_architecture_plan(
            response,
            self.requirements,
        )

        self.assertEqual(
            result["connectors"][0]["flow_ids"],
            ["FLOW-001"],
        )

        self.assertEqual(
            result["architecture_decisions"][0]["connector_ids"],
            ["CONN-001", "CONN-002"],
        )


    def test_unknown_flow_reference_is_removed(self):
        response = deepcopy(self.valid_response)

        response["connectors"][0]["flow_ids"] = [
            "FLOW-001",
            "FLOW-999",
        ]

        result = self.agent._normalize_architecture_plan(
            response,
            self.requirements,
        )

        connector = result["connectors"][0]

        self.assertEqual(
            connector["flow_ids"],
            ["FLOW-001"],
        )

        self.assertTrue(
            any(
                "FLOW-999" in warning
                for warning in result["validation_warnings"]
            )
        )

        self.assertFalse(result["ready_for_review"])



    def setUp(self):
        self.agent = ArchitecturePlanningAgent()

        self.requirements = {
            "schema_version": "1.0",
            "application_name": "Employee Integration API",
            "original_request": (
                "Read employee CSV files from SFTP and store "
                "valid records in PostgreSQL."
            ),
            "business_objectives": [
                "Automate employee data ingestion."
            ],
            "requirements": [
                {
                    "id": "REQ-001",
                    "category": "functional",
                    "description": (
                        "Read employee CSV files from SFTP."
                    ),
                    "evidence_type": "explicit",
                    "confidence": "high",
                    "source_text": (
                        "Read employee CSV files from SFTP"
                    ),
                },
                {
                    "id": "REQ-002",
                    "category": "integration",
                    "description": (
                        "Store valid employee records in PostgreSQL."
                    ),
                    "evidence_type": "explicit",
                    "confidence": "high",
                    "source_text": (
                        "store valid records in PostgreSQL"
                    ),
                },
            ],
            "source_systems": [
                {
                    "name": "SFTP",
                    "system_type": "file_transfer",
                    "evidence_type": "explicit",
                    "description": "Employee CSV source",
                }
            ],
            "target_systems": [
                {
                    "name": "PostgreSQL",
                    "system_type": "database",
                    "evidence_type": "explicit",
                    "description": "Employee data target",
                }
            ],
            "data_formats": ["CSV"],
            "mulesoft_connectors": [
                "SFTP Connector",
                "Database Connector",
            ],
            "processing_requirements": [],
            "error_handling_requirements": [],
            "security_requirements": [],
            "assumptions": [],
            "missing_information": [],
            "clarification_questions": [],
            "constraints": [],
            "acceptance_criteria": [],
            "evidence_summary": {
                "explicit": 2,
                "inferred": 0,
                "unknown": 0,
            },
            "analysis_status": "completed",
            "ready_for_architecture": True,
        }

        self.valid_response = {
            "application_overview": {
                "purpose": (
                    "Integrate employee files with PostgreSQL."
                ),
                "architecture_style": "Integration application",
                "design_summary": (
                    "Read employee files and persist records."
                ),
            },
            "api_led_architecture": [],
            "applications": [
                {
                    "id": "APP-001",
                    "title": "Employee Integration Application",
                    "description": (
                        "Processes employee files and writes "
                        "employee data to PostgreSQL."
                    ),
                    "application_type": "integration",
                    "responsibilities": [
                        "Read employee files",
                        "Persist employee records",
                    ],
                    "deployment_notes": "",
                    "decision_type": "requirement_driven",
                    "evidence_type": "explicit",
                    "confidence": "high",
                    "requirement_ids": ["REQ-001", "REQ-002"],
                    "rationale": (
                        "Directly supports the requested integration."
                    ),
                }
            ],
            "flows": [
                {
                    "id": "FLOW-001",
                    "title": "Employee File Processing Flow",
                    "description": (
                        "Reads and processes employee CSV files."
                    ),
                    "flow_name": "employee-file-processing-flow",
                    "trigger": "SFTP file listener",
                    "steps": [
                        "Read file",
                        "Transform records",
                        "Insert records",
                    ],
                    "connector_ids": [
                        "CONN-001",
                        "CONN-002",
                    ],
                    "decision_type": "requirement_driven",
                    "evidence_type": "explicit",
                    "confidence": "high",
                    "requirement_ids": [
                        "REQ-001",
                        "REQ-002",
                    ],
                    "rationale": (
                        "Implements the stated source-to-target integration."
                    ),
                }
            ],
            "connectors": [
                {
                    "id": "CONN-001",
                    "title": "SFTP Connector",
                    "description": (
                        "Connects to the employee file source."
                    ),
                    "connector_type": "SFTP",
                    "system_name": "SFTP",
                    "role": "source",
                    "flow_ids": ["FLOW-001"],
                    "decision_type": "requirement_driven",
                    "evidence_type": "explicit",
                    "confidence": "high",
                    "requirement_ids": ["REQ-001"],
                    "rationale": "SFTP is explicitly requested.",
                },
                {
                    "id": "CONN-002",
                    "title": "Database Connector",
                    "description": (
                        "Writes employee records to PostgreSQL."
                    ),
                    "connector_type": "Database",
                    "system_name": "PostgreSQL",
                    "role": "target",
                    "flow_ids": ["FLOW-001"],
                    "decision_type": "requirement_driven",
                    "evidence_type": "explicit",
                    "confidence": "high",
                    "requirement_ids": ["REQ-002"],
                    "rationale": "PostgreSQL is explicitly requested.",
                },
            ],
            "dataweave_transformations": [],
            "error_handling": [],
            "security_design": [],
            "architecture_decisions": [],
            "requirement_traceability": [
                {
                    "architecture_item_id": "FLOW-001",
                    "requirement_ids": [
                        "REQ-001",
                        "REQ-002",
                    ],
                    "relationship": "satisfies",
                    "explanation": (
                        "The flow implements the requested integration."
                    ),
                }
            ],
            "assumptions": [],
            "missing_information": [],
            "clarification_questions": [],
            "readiness": {
                "status": "completed",
                "ready_for_review": True,
                "blocking_items": [],
                "summary": "Architecture is ready for review.",
            },
            "planning_status": "completed",
            "ready_for_review": True,
        }

    def test_traceability_for_rejected_placeholder_is_skipped(self):
        response = dict(self.valid_response)

        response["flows"] = [
            {
                "id": "FLOW-001",
                "title": "Flows 1",
                "description": "Reads employee CSV files from SFTP.",
                "steps": ["Read employee CSV files"],
                "requirement_ids": ["REQ-001"],
            }
        ]

        result = self.agent._normalize_architecture_plan(
            response,
            self.requirements,
        )

        self.assertEqual(result["flows"], [])
        self.assertEqual(result["requirement_traceability"], [])

        self.assertTrue(
            any(
                "TRACEABILITY-001" in warning
                for warning in result["validation_warnings"]
            )
        )

    # -----------------------------------------------------
    # Parsing tests
    # -----------------------------------------------------

    def test_normal_json_parsing(self):
        result = self.agent._parse_json_response(
            '{"application_overview": {"purpose": "Test"}}'
        )

        self.assertEqual(
            result["application_overview"]["purpose"],
            "Test",
        )

    def test_markdown_json_parsing(self):
        response = """
```json
{
    "application_overview": {
        "purpose": "Employee integration"
    }
}
```
"""

        result = self.agent._parse_json_response(response)

        self.assertEqual(
            result["application_overview"]["purpose"],
            "Employee integration",
        )

    def test_json_surrounded_by_text(self):
        response = """
Here is the architecture plan:

{
    "application_overview": {
        "purpose": "Integration"
    }
}

End of response.
"""

        result = self.agent._parse_json_response(response)

        self.assertEqual(
            result["application_overview"]["purpose"],
            "Integration",
        )

    def test_invalid_json_is_rejected(self):
        with self.assertRaises(ValueError):
            self.agent._parse_json_response(
                '{"application_overview": invalid}'
            )

    def test_empty_json_response_is_rejected(self):
        with self.assertRaises(ValueError):
            self.agent._parse_json_response("   ")

    def test_json_array_is_rejected(self):
        with self.assertRaises(ValueError):
            self.agent._parse_json_response(
                '[{"id": "FLOW-001"}]'
            )

    # -----------------------------------------------------
    # Input validation tests
    # -----------------------------------------------------

    def test_invalid_requirement_specification_is_rejected(self):
        provider = MockProvider(self.valid_response)

        result = self.agent.analyze(
            requirement_specification=None,
            provider=provider,
            model="test-model",
        )

        self.assertFalse(result["success"])
        self.assertIsNone(result["architecture_plan"])

    def test_missing_original_request_is_rejected(self):
        specification = dict(self.requirements)
        specification["original_request"] = ""

        result = self.agent.analyze(
            specification,
            MockProvider(self.valid_response),
            "test-model",
        )

        self.assertFalse(result["success"])

    def test_missing_model_is_rejected(self):
        result = self.agent.analyze(
            self.requirements,
            MockProvider(self.valid_response),
            "",
        )

        self.assertFalse(result["success"])

    # -----------------------------------------------------
    # Architecture normalization tests
    # -----------------------------------------------------


    def test_generic_numbered_architecture_title_is_rejected(self):
        response = dict(self.valid_response)
        response["requirement_traceability"] = []
        response["flows"] = [
            {
                "id": "FLOW-001",
                "title": "Flows 1",
                "description": "Reads employee CSV files from SFTP.",
                "steps": ["Read employee CSV files"],
                "requirement_ids": ["REQ-001"],
            }
        ]

        result = self.agent._normalize_architecture_plan(
            response,
            self.requirements,
        )

        self.assertEqual(result["flows"], [])
        self.assertTrue(
            any(
                "ARCH-PLACEHOLDER-001" in warning
                for warning in result["validation_warnings"]
            )
        )
        self.assertFalse(result["ready_for_review"])

    def test_generic_placeholder_description_is_rejected(self):
        response = dict(self.valid_response)
        response["requirement_traceability"] = []
        response["flows"] = [
            {
                "id": "FLOW-001",
                "title": "Employee Processing Flow",
                "description": "Description 1",
                "steps": ["Read employee CSV files"],
                "requirement_ids": ["REQ-001"],
            }
        ]

        result = self.agent._normalize_architecture_plan(
            response,
            self.requirements,
        )

        self.assertEqual(result["flows"], [])
        self.assertTrue(
            any(
                "ARCH-PLACEHOLDER-001" in warning
                for warning in result["validation_warnings"]
            )
        )

    def test_meaningful_architecture_title_and_description_are_preserved(self):
        response = dict(self.valid_response)
        response["flows"] = [
            {
                "id": "FLOW-001",
                "title": "Employee Processing Flow",
                "description": (
                    "Reads employee CSV files from SFTP "
                    "and prepares records for PostgreSQL."
                ),
                "steps": ["Read employee CSV files"],
                "requirement_ids": ["REQ-001"],
            }
        ]

        result = self.agent._normalize_architecture_plan(
            response,
            self.requirements,
        )

        self.assertEqual(len(result["flows"]), 1)
        self.assertEqual(
            result["flows"][0]["title"],
            "Employee Processing Flow",
        )


    def test_unsupported_security_design_is_removed(self):
        response = dict(self.valid_response)
        response["security_design"] = [
            {
                "id": "SEC-001",
                "title": "OAuth Security",
                "description": "Use OAuth 2.0 client credentials.",
                "security_area": "authentication",
                "proposed_control": "OAuth 2.0",
                "requirement_ids": [],
            }
        ]

        result = self.agent._normalize_architecture_plan(
            response,
            self.requirements,
        )

        self.assertEqual(result["security_design"], [])
        self.assertTrue(
            any(
                "SECURITY_DESIGN-001" in warning
                for warning in result["validation_warnings"]
            )
        )
        self.assertFalse(result["ready_for_review"])

    def test_unsupported_error_handling_is_removed(self):
        response = dict(self.valid_response)
        response["error_handling"] = [
            {
                "id": "ERR-001",
                "title": "Retry Strategy",
                "description": "Retry failed database operations.",
                "retry_strategy": "Three retries with exponential backoff.",
                "requirement_ids": [],
            }
        ]

        result = self.agent._normalize_architecture_plan(
            response,
            self.requirements,
        )

        self.assertEqual(result["error_handling"], [])
        self.assertTrue(
            any(
                "ERROR_HANDLING-001" in warning
                for warning in result["validation_warnings"]
            )
        )
        self.assertFalse(result["ready_for_review"])

    def test_security_and_error_handling_with_step9_evidence_are_preserved(self):
        specification = dict(self.requirements)
        specification["security_requirements"] = [
            {
                "id": "SEC-REQ-001",
                "description": "Require OAuth authentication.",
                "evidence_type": "explicit",
            }
        ]
        specification["error_handling_requirements"] = [
            {
                "id": "ERR-REQ-001",
                "description": "Retry transient database failures.",
                "evidence_type": "explicit",
            }
        ]

        response = dict(self.valid_response)
        response["security_design"] = [
            {
                "id": "SEC-001",
                "title": "OAuth Authentication",
                "description": "Authenticate API access using OAuth.",
                "security_area": "authentication",
                "proposed_control": "OAuth authentication",
                "requirement_ids": [],
            }
        ]
        response["error_handling"] = [
            {
                "id": "ERR-001",
                "title": "Database Retry",
                "description": "Retry transient database failures.",
                "retry_strategy": "Retry transient failures.",
                "requirement_ids": [],
            }
        ]

        result = self.agent._normalize_architecture_plan(
            response,
            specification,
        )

        self.assertEqual(len(result["security_design"]), 1)
        self.assertEqual(len(result["error_handling"]), 1)



    def test_valid_architecture_plan_is_normalized(self):
        provider = MockProvider(self.valid_response)

        result = self.agent.analyze(
            self.requirements,
            provider,
            "test-model",
        )

        self.assertTrue(result["success"])

        plan = result["architecture_plan"]

        self.assertEqual(
            plan["application_name"],
            "Employee Integration API",
        )

        self.assertEqual(
            plan["original_request"],
            self.requirements["original_request"],
        )

        self.assertEqual(
            plan["schema_version"],
            "1.0",
        )

        self.assertEqual(
            len(plan["applications"]),
            1,
        )

        self.assertEqual(
            len(plan["flows"]),
            1,
        )

        self.assertEqual(
            len(plan["connectors"]),
            2,
        )

        self.assertEqual(
            plan["flows"][0]["flow_name"],
            "employee-file-processing-flow",
        )

    def test_unknown_requirement_ids_are_rejected(self):
        response = dict(self.valid_response)

        response["flows"] = [
            {
                "id": "FLOW-001",
                "title": "Employee Flow",
                "description": "Processes employee records.",
                "requirement_ids": [
                    "REQ-001",
                    "REQ-UNKNOWN",
                ],
            }
        ]

        result = self.agent.analyze(
            self.requirements,
            MockProvider(response),
            "test-model",
        )

        self.assertFalse(result["success"])
        self.assertIsNone(result["architecture_plan"])
        self.assertIn("REQ-UNKNOWN", result["error"])
        self.assertIn("unknown", result["error"].lower())

    def test_unknown_traceability_architecture_item_is_rejected(self):
        response = dict(self.valid_response)

        response["requirement_traceability"] = [
            {
                "architecture_item_id": "UNKNOWN-FLOW",
                "requirement_ids": ["REQ-001"],
                "relationship": "supports",
                "explanation": "Invalid reference",
            }
        ]

        result = self.agent.analyze(
            self.requirements,
            MockProvider(response),
            "test-model",
        )

        self.assertFalse(result["success"])
        self.assertIsNone(result["architecture_plan"])
        self.assertIn("unknown", result["error"].lower())

    def test_unknown_traceability_requirement_id_is_rejected(self):
        response = dict(self.valid_response)

        response["requirement_traceability"] = [
            {
                "architecture_item_id": "FLOW-001",
                "requirement_ids": [
                    "REQ-001",
                    "REQ-UNKNOWN",
                ],
                "relationship": "supports",
                "explanation": "Flow supports employee integration.",
            }
        ]

        result = self.agent.analyze(
            self.requirements,
            MockProvider(response),
            "test-model",
        )

        self.assertFalse(result["success"])
        self.assertIsNone(result["architecture_plan"])
        self.assertIn("REQ-UNKNOWN", result["error"])
        self.assertIn("unknown", result["error"].lower())

    # -----------------------------------------------------
    # Step 9 preservation tests
    # -----------------------------------------------------

    def test_step9_missing_information_is_preserved(self):
        specification = dict(self.requirements)

        specification["missing_information"] = [
            {
                "field": "csv_columns",
                "description": "Employee CSV columns are unknown.",
                "impact": "Mapping cannot be finalized.",
                "priority": "high",
                "evidence_type": "unknown",
            }
        ]

        result = self.agent.analyze(
            specification,
            MockProvider(self.valid_response),
            "test-model",
        )

        self.assertTrue(result["success"])

        missing = result["architecture_plan"]["missing_information"]

        self.assertTrue(
            any(
                item["field"] == "csv_columns"
                for item in missing
            )
        )

    def test_step9_clarification_questions_are_preserved(self):
        specification = dict(self.requirements)

        specification["clarification_questions"] = [
            {
                "question": "What are the employee CSV columns?",
                "reason": "The source schema is not provided.",
                "priority": "high",
            }
        ]

        result = self.agent.analyze(
            specification,
            MockProvider(self.valid_response),
            "test-model",
        )

        self.assertTrue(result["success"])

        questions = result["architecture_plan"][
            "clarification_questions"
        ]

        self.assertTrue(
            any(
                item["question"]
                == "What are the employee CSV columns?"
                for item in questions
            )
        )

    # -----------------------------------------------------
    # Readiness tests
    # -----------------------------------------------------

    def test_ai_cannot_override_step9_not_ready(self):
        specification = dict(self.requirements)
        specification["ready_for_architecture"] = False

        result = self.agent.analyze(
            specification,
            MockProvider(self.valid_response),
            "test-model",
        )

        self.assertTrue(result["success"])

        plan = result["architecture_plan"]

        self.assertFalse(plan["ready_for_review"])
        self.assertFalse(plan["readiness"]["ready_for_review"])

        self.assertEqual(
            plan["readiness"]["status"],
            "needs_clarification",
        )

    def test_missing_information_blocks_review_readiness(self):
        specification = dict(self.requirements)

        specification["missing_information"] = [
            {
                "field": "csv_columns",
                "description": "CSV column definitions are unknown.",
                "impact": "Data mapping cannot be finalized.",
                "priority": "high",
            }
        ]

        result = self.agent.analyze(
            specification,
            MockProvider(self.valid_response),
            "test-model",
        )

        self.assertTrue(result["success"])

        plan = result["architecture_plan"]

        self.assertFalse(plan["ready_for_review"])
        self.assertFalse(plan["readiness"]["ready_for_review"])

        self.assertEqual(
            plan["readiness"]["status"],
            "needs_clarification",
        )

    def test_clarification_questions_block_review_readiness(self):
        specification = dict(self.requirements)

        specification["clarification_questions"] = [
            {
                "question": "What is the database schema?",
                "reason": "Database structure is not specified.",
                "priority": "medium",
            }
        ]

        result = self.agent.analyze(
            specification,
            MockProvider(self.valid_response),
            "test-model",
        )

        self.assertTrue(result["success"])

        plan = result["architecture_plan"]

        self.assertFalse(plan["ready_for_review"])
        self.assertEqual(
            plan["readiness"]["status"],
            "needs_clarification",
        )

    def test_architecture_is_not_ready_without_ai_readiness(self):
        response = dict(self.valid_response)

        response["readiness"] = {
            "status": "provisional",
            "ready_for_review": False,
            "blocking_items": [],
            "summary": "Still provisional.",
        }

        response["ready_for_review"] = False

        result = self.agent.analyze(
            self.requirements,
            MockProvider(response),
            "test-model",
        )

        self.assertTrue(result["success"])

        plan = result["architecture_plan"]

        self.assertFalse(plan["ready_for_review"])
        self.assertEqual(
            plan["readiness"]["status"],
            "provisional",
        )

    def test_architecture_ready_for_review_when_all_checks_pass(self):
        result = self.agent.analyze(
            self.requirements,
            MockProvider(self.valid_response),
            "test-model",
        )

        self.assertTrue(result["success"])

        plan = result["architecture_plan"]

        self.assertTrue(plan["ready_for_review"])
        self.assertTrue(plan["readiness"]["ready_for_review"])
        self.assertEqual(
            plan["readiness"]["status"],
            "completed",
        )

        self.assertIn(
            "not been approved",
            plan["readiness"]["summary"],
        )

    # -----------------------------------------------------
    # Provider integration behavior
    # -----------------------------------------------------

    def test_provider_receives_system_and_user_messages(self):
        provider = MockProvider(self.valid_response)

        result = self.agent.analyze(
            self.requirements,
            provider,
            "test-model",
        )

        self.assertTrue(result["success"])

        self.assertEqual(len(provider.last_messages), 2)
        self.assertEqual(
            provider.last_messages[0]["role"],
            "system",
        )
        self.assertEqual(
            provider.last_messages[1]["role"],
            "user",
        )

        self.assertEqual(
            provider.last_model,
            "test-model",
        )

        self.assertEqual(
            provider.last_max_output_tokens,
            4096,
        )

    def test_ollama_uses_conservative_output_limit(self):
        class MockOllamaProvider(MockProvider):
            pass

        provider = MockOllamaProvider(self.valid_response)

        result = self.agent.analyze(
            self.requirements,
            provider,
            "qwen2.5-coder:1.5b",
        )

        self.assertTrue(result["success"])

        self.assertEqual(
            provider.last_max_output_tokens,
            2048,
        )

    def test_provider_error_is_returned_safely(self):
        class FailingProvider:
            def generate_response(
                self,
                messages,
                model,
                max_output_tokens=None,
            ):
                raise RuntimeError("Provider unavailable")

        result = self.agent.analyze(
            self.requirements,
            FailingProvider(),
            "test-model",
        )

        self.assertFalse(result["success"])
        self.assertIsNone(result["architecture_plan"])
        self.assertIn("Provider unavailable", result["error"])


class ArchitecturePlanningStrictValidationTests(unittest.TestCase):
    """Tests for strict architecture response validation."""

    def setUp(self):
        self.agent = ArchitecturePlanningAgent()

        self.requirement_specification = {
            "schema_version": "1.0",
            "application_name": "Employee Integration API",
            "original_request": (
                "Read employee files and store valid records."
            ),
            "requirements": [
                {
                    "id": "REQ-001",
                    "description": "Read employee files.",
                }
            ],
            "ready_for_architecture": True,
            "missing_information": [],
            "clarification_questions": [],
        }

    def make_valid_response(self):
        return {
            "application_overview": {
                "purpose": "Employee integration",
                "architecture_style": "API-led",
                "design_summary": "Process employee data.",
            },
            "applications": [
                {
                    "id": "APP-001",
                    "title": "Employee Integration",
                    "description": "Processes employee data.",
                    "decision_type": "requirement_driven",
                    "evidence_type": "explicit",
                    "confidence": "high",
                    "requirement_ids": ["REQ-001"],
                }
            ],
            "readiness": {
                "status": "completed",
                "ready_for_review": True,
                "blocking_items": [],
            },
        }

    def test_invalid_step9_readiness_boolean_is_rejected(self):
        for invalid_value in ("true", 1, "false"):
            with self.subTest(value=invalid_value):
                specification = dict(self.requirement_specification)
                specification["ready_for_architecture"] = invalid_value

                with self.assertRaisesRegex(
                    ValueError,
                    "ready_for_architecture.*must be a Boolean",
                ):
                    self.agent._normalize_architecture_plan(
                        self.make_valid_response(),
                        specification,
                    )

    def test_invalid_nested_readiness_boolean_is_rejected(self):
        for invalid_value in ("true", 1, "false"):
            with self.subTest(value=invalid_value):
                response = self.make_valid_response()
                response["readiness"]["ready_for_review"] = invalid_value

                with self.assertRaisesRegex(
                    ValueError,
                    "ready_for_review.*must be a Boolean",
                ):
                    self.agent._normalize_architecture_plan(
                        response,
                        self.requirement_specification,
                    )

    def test_invalid_top_level_readiness_boolean_is_rejected(self):
        for invalid_value in ("true", 1, "false"):
            with self.subTest(value=invalid_value):
                response = self.make_valid_response()
                response["ready_for_review"] = invalid_value

                with self.assertRaisesRegex(
                    ValueError,
                    "ready_for_review.*must be a Boolean",
                ):
                    self.agent._normalize_architecture_plan(
                        response,
                        self.requirement_specification,
                    )

    def test_valid_readiness_booleans_are_accepted(self):
        for value in (True, False):
            with self.subTest(value=value):
                specification = dict(self.requirement_specification)
                specification["ready_for_architecture"] = value

                response = self.make_valid_response()
                response["readiness"]["ready_for_review"] = value

                result = self.agent._normalize_architecture_plan(
                    response,
                    specification,
                )

                self.assertIsInstance(result, dict)

    def test_invalid_missing_information_description_is_rejected(self):
        response = self.make_valid_response()
        response["missing_information"] = [
            {
                "field": "file_structure",
                "description": 123,
            }
        ]

        with self.assertRaisesRegex(
            ValueError,
            "description.*must be a string",
        ):
            self.agent._normalize_architecture_plan(
                response,
                self.requirement_specification,
            )

    def test_invalid_missing_information_impact_is_rejected(self):
        response = self.make_valid_response()
        response["missing_information"] = [
            {
                "field": "file_structure",
                "description": "CSV columns are unknown.",
                "impact": [],
            }
        ]

        with self.assertRaisesRegex(
            ValueError,
            "impact.*must be a string",
        ):
            self.agent._normalize_architecture_plan(
                response,
                self.requirement_specification,
            )

    def test_invalid_clarification_question_is_rejected(self):
        response = self.make_valid_response()
        response["clarification_questions"] = [
            {
                "question": True,
                "reason": "The trigger is unknown.",
            }
        ]

        with self.assertRaisesRegex(
            ValueError,
            "question.*must be a string",
        ):
            self.agent._normalize_architecture_plan(
                response,
                self.requirement_specification,
            )

    def test_invalid_clarification_reason_is_rejected(self):
        response = self.make_valid_response()
        response["clarification_questions"] = [
            {
                "question": "When should processing start?",
                "reason": [],
            }
        ]

        with self.assertRaisesRegex(
            ValueError,
            "reason.*must be a string",
        ):
            self.agent._normalize_architecture_plan(
                response,
                self.requirement_specification,
            )

    def test_assumptions_must_be_a_list(self):
        response = self.make_valid_response()
        response["assumptions"] = "not-a-list"

        with self.assertRaisesRegex(
            ValueError,
            "assumptions.*must be a list",
        ):
            self.agent._normalize_architecture_plan(
                response,
                self.requirement_specification,
            )

    def test_invalid_assumption_entry_is_rejected(self):
        response = self.make_valid_response()
        response["assumptions"] = [123]

        with self.assertRaisesRegex(
            ValueError,
            "must be a string or dictionary",
        ):
            self.agent._normalize_architecture_plan(
                response,
                self.requirement_specification,
            )

    def test_invalid_assumption_description_type_is_rejected(self):
        response = self.make_valid_response()
        response["assumptions"] = [
            {"description": 123}
        ]

        with self.assertRaisesRegex(
            ValueError,
            "description.*must be a string",
        ):
            self.agent._normalize_architecture_plan(
                response,
                self.requirement_specification,
            )

    def test_valid_assumption_formats_are_accepted(self):
        response = self.make_valid_response()
        response["assumptions"] = [
            "The source uses SFTP.",
            {"description": "The target uses PostgreSQL."},
            {"assumption": "Processing is sequential."},
            {"title": "Email notification is required."},
        ]

        result = self.agent._normalize_architecture_plan(
            response,
            self.requirement_specification,
        )

        self.assertEqual(len(result["assumptions"]), 4)

    def test_malformed_architecture_section_is_rejected(self):
        response = self.make_valid_response()
        response["applications"] = "not-a-list"

        with self.assertRaisesRegex(ValueError, "must be a list"):
            self.agent._normalize_architecture_plan(
                response,
                self.requirement_specification,
            )

    def test_non_dictionary_architecture_item_is_rejected(self):
        response = self.make_valid_response()
        response["flows"] = [None]

        with self.assertRaisesRegex(
            ValueError,
            "must be a dictionary",
        ):
            self.agent._normalize_architecture_plan(
                response,
                self.requirement_specification,
            )

    def test_invalid_architecture_item_id_type_is_rejected(self):
        response = self.make_valid_response()
        response["applications"][0]["id"] = 123

        with self.assertRaisesRegex(ValueError, "id.*string"):
            self.agent._normalize_architecture_plan(
                response,
                self.requirement_specification,
            )

    def test_invalid_architecture_item_title_type_is_rejected(self):
        response = self.make_valid_response()
        response["applications"][0]["title"] = 123

        with self.assertRaisesRegex(ValueError, "title.*string"):
            self.agent._normalize_architecture_plan(
                response,
                self.requirement_specification,
            )

    def test_invalid_architecture_item_description_type_is_rejected(self):
        response = self.make_valid_response()
        response["applications"][0]["description"] = 123

        with self.assertRaisesRegex(ValueError, "description.*string"):
            self.agent._normalize_architecture_plan(
                response,
                self.requirement_specification,
            )

    def test_invalid_architecture_item_rationale_type_is_rejected(self):
        response = self.make_valid_response()
        response["applications"][0]["rationale"] = 123

        with self.assertRaisesRegex(ValueError, "rationale.*string"):
            self.agent._normalize_architecture_plan(
                response,
                self.requirement_specification,
            )

    def test_invalid_decision_type_is_rejected(self):
        response = self.make_valid_response()
        response["applications"][0]["decision_type"] = "unknown_type"

        with self.assertRaisesRegex(
            ValueError,
            "decision_type",
        ):
            self.agent._normalize_architecture_plan(
                response,
                self.requirement_specification,
            )

    def test_invalid_evidence_type_is_rejected(self):
        response = self.make_valid_response()
        response["applications"][0]["evidence_type"] = "unsupported"

        with self.assertRaisesRegex(
            ValueError,
            "evidence_type",
        ):
            self.agent._normalize_architecture_plan(
                response,
                self.requirement_specification,
            )

    def test_invalid_confidence_is_rejected(self):
        response = self.make_valid_response()
        response["applications"][0]["confidence"] = "very_high"

        with self.assertRaisesRegex(
            ValueError,
            "confidence",
        ):
            self.agent._normalize_architecture_plan(
                response,
                self.requirement_specification,
            )

    def test_duplicate_architecture_ids_are_rejected(self):
        response = self.make_valid_response()

        response["flows"] = [
            {
                "id": "APP-001",
                "title": "Employee Flow",
                "description": "Processes employee records.",
                "steps": [
                    "Read employee file",
                    "Validate employee records",
                ],
            }
        ]

        with self.assertRaisesRegex(
            ValueError,
            "Duplicate architecture item ID",
        ):
            self.agent._normalize_architecture_plan(
                response,
                self.requirement_specification,
            )

    def test_unknown_requirement_id_is_rejected_and_blocks_review(self):
        response = self.make_valid_response()

        response["applications"][0]["requirement_ids"] = [
            "REQ-UNKNOWN"
        ]

        with self.assertRaisesRegex(
            ValueError,
            "REQ-UNKNOWN",
        ):
            self.agent._normalize_architecture_plan(
                response,
                self.requirement_specification,
            )

    def test_invalid_steps_type_is_rejected(self):
        response = self.make_valid_response()

        response["flows"] = [
            {
                "id": "FLOW-001",
                "title": "Employee Flow",
                "description": "Processes employee files.",
                "steps": "Read file, transform, insert",
            }
        ]

        with self.assertRaisesRegex(
            ValueError,
            "steps",
        ):
            self.agent._normalize_architecture_plan(
                response,
                self.requirement_specification,
            )

    def test_invalid_step_item_is_rejected(self):
        response = self.make_valid_response()

        response["flows"] = [
            {
                "id": "FLOW-001",
                "title": "Employee Flow",
                "description": "Processes employee files.",
                "steps": [
                    "Read employee file",
                    123,
                ],
            }
        ]

        with self.assertRaisesRegex(
            ValueError,
            "steps",
        ):
            self.agent._normalize_architecture_plan(
                response,
                self.requirement_specification,
            )


    def test_missing_flow_steps_are_rejected(self):
        response = self.make_valid_response()

        response["flows"] = [
            {
                "id": "FLOW-001",
                "title": "Employee Flow",
                "description": "Processes employee files.",
            }
        ]

        with self.assertRaisesRegex(
            ValueError,
            "implementation step",
        ):
            self.agent._normalize_architecture_plan(
                response,
                self.requirement_specification,
            )

    def test_empty_flow_steps_are_rejected(self):
        response = self.make_valid_response()

        response["flows"] = [
            {
                "id": "FLOW-001",
                "title": "Employee Flow",
                "description": "Processes employee files.",
                "steps": [],
            }
        ]

        with self.assertRaisesRegex(
            ValueError,
            "implementation step",
        ):
            self.agent._normalize_architecture_plan(
                response,
                self.requirement_specification,
            )

    def test_valid_flow_steps_are_accepted(self):
        response = self.make_valid_response()

        response["flows"] = [
            {
                "id": "FLOW-001",
                "title": "Employee Processing Flow",
                "description": "Processes employee files.",
                "steps": [
                    "Read employee CSV file from SFTP",
                    "Validate employee records",
                    "Transform valid records",
                    "Insert records into PostgreSQL",
                ],
            }
        ]

        result = self.agent._normalize_architecture_plan(
            response,
            self.requirement_specification,
        )

        self.assertEqual(len(result["flows"]), 1)
        self.assertEqual(
            result["flows"][0]["steps"],
            [
                "Read employee CSV file from SFTP",
                "Validate employee records",
                "Transform valid records",
                "Insert records into PostgreSQL",
            ],
        )


    def test_invalid_traceability_relationship_is_rejected(self):
        response = self.make_valid_response()

        response["flows"] = [
            {
                "id": "FLOW-001",
                "title": "Employee Flow",
                "description": "Processes employee files.",
                "steps": [
                    "Read employee file",
                    "Validate employee records",
                ],
            }
        ]

        response["requirement_traceability"] = [
            {
                "architecture_item_id": "FLOW-001",
                "requirement_ids": ["REQ-001"],
                "relationship": "invalid_relationship",
                "explanation": "Flow supports employee processing.",
            }
        ]

        with self.assertRaisesRegex(
            ValueError,
            "relationship",
        ):
            self.agent._normalize_architecture_plan(
                response,
                self.requirement_specification,
            )


if __name__ == "__main__":
    unittest.main()
