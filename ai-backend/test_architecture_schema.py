import unittest

from app.schemas.architecture_schema import (
    create_architecture_plan,
    create_architecture_item,
    create_traceability_item,
    create_missing_information_item,
    create_clarification_item,
)


class TestArchitectureSchema(unittest.TestCase):

    def test_create_empty_architecture_plan(self):
        plan = create_architecture_plan(
            original_request="Read CSV files from SFTP and store them in PostgreSQL.",
            application_name="employee-integration",
        )

        self.assertEqual(plan["schema_version"], "1.0")
        self.assertEqual(
            plan["application_name"],
            "employee-integration",
        )
        self.assertEqual(plan["planning_status"], "pending")
        self.assertFalse(plan["ready_for_review"])

    def test_create_architecture_item(self):
        item = create_architecture_item(
            item_id="FLOW-001",
            category="flow",
            title="Employee file ingestion",
            description="Read employee files from SFTP.",
            decision_type="requirement_driven",
            evidence_type="explicit",
            confidence="high",
            requirement_ids=["REQ-001"],
            rationale="The requirement explicitly identifies SFTP as the source.",
        )

        self.assertEqual(item["id"], "FLOW-001")
        self.assertEqual(item["decision_type"], "requirement_driven")
        self.assertEqual(item["requirement_ids"], ["REQ-001"])

    def test_create_recommendation(self):
        item = create_architecture_item(
            item_id="FLOW-002",
            category="flow",
            title="File processing flow",
            description="A flow to process retrieved files.",
            decision_type="recommendation",
        )

        self.assertEqual(item["decision_type"], "recommendation")

    def test_invalid_decision_type(self):
        with self.assertRaises(ValueError):
            create_architecture_item(
                item_id="FLOW-001",
                category="flow",
                title="Test",
                description="Test flow.",
                decision_type="invented",
            )

    def test_invalid_evidence_type(self):
        with self.assertRaises(ValueError):
            create_architecture_item(
                item_id="FLOW-001",
                category="flow",
                title="Test",
                description="Test flow.",
                evidence_type="fabricated",
            )

    def test_empty_architecture_item_id(self):
        with self.assertRaises(ValueError):
            create_architecture_item(
                item_id="",
                category="flow",
                title="Test",
                description="Test flow.",
            )

    def test_create_traceability_item(self):
        item = create_traceability_item(
            architecture_item_id="FLOW-001",
            requirement_ids=["REQ-001", "REQ-002"],
            relationship="satisfies",
            explanation="This flow implements the identified requirements.",
        )

        self.assertEqual(
            item["requirement_ids"],
            ["REQ-001", "REQ-002"],
        )

    def test_traceability_requires_requirement_ids(self):
        with self.assertRaises(ValueError):
            create_traceability_item(
                architecture_item_id="FLOW-001",
                requirement_ids=[],
                relationship="supports",
                explanation="No requirement was supplied.",
            )

    def test_invalid_traceability_relationship(self):
        with self.assertRaises(ValueError):
            create_traceability_item(
                architecture_item_id="FLOW-001",
                requirement_ids=["REQ-001"],
                relationship="invented",
                explanation="Test.",
            )

    def test_create_missing_information(self):
        item = create_missing_information_item(
            field="database_schema",
            description="Database table structure is unknown.",
            impact="SQL operations cannot be finalized.",
            priority="high",
        )

        self.assertEqual(item["field"], "database_schema")
        self.assertEqual(item["evidence_type"], "unknown")

    def test_create_clarification(self):
        item = create_clarification_item(
            question="What is the employee table structure?",
            reason="The database mapping depends on its columns.",
            priority="high",
        )

        self.assertEqual(item["priority"], "high")

    def test_empty_original_request(self):
        with self.assertRaises(ValueError):
            create_architecture_plan(original_request="")

    def test_deduplicate_requirement_ids(self):
        item = create_architecture_item(
            item_id="FLOW-001",
            category="flow",
            title="Test",
            description="Test flow.",
            requirement_ids=["REQ-001", "REQ-001", "REQ-002"],
        )

        self.assertEqual(
            item["requirement_ids"],
            ["REQ-001", "REQ-002"],
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
