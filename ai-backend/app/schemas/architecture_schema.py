
"""
MADA Architecture Planning Schema.

Defines the structured output produced by the
Architecture Planning Agent.

Uses standard Python only.

The schema distinguishes:
- Requirement-driven architecture decisions
- AI recommendations
- Assumptions
- Unresolved architecture decisions

It does not create or modify MuleSoft project files.
"""

from typing import Any


ARCHITECTURE_SCHEMA_VERSION = "1.0"

EVIDENCE_TYPES = (
    "explicit",
    "inferred",
    "unknown",
)

CONFIDENCE_LEVELS = (
    "high",
    "medium",
    "low",
)

DECISION_TYPES = (
    "requirement_driven",
    "recommendation",
    "assumption",
    "unresolved",
)

PRIORITY_LEVELS = (
    "high",
    "medium",
    "low",
)

TRACEABILITY_RELATIONSHIPS = (
    "satisfies",
    "supports",
    "depends_on",
    "addresses_gap",
)


def _required_string(value: Any, field_name: str) -> str:
    """Validate and normalize a required string."""

    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field_name} is required.")

    return value.strip()


def _optional_string(value: Any, field_name: str) -> str:
    """Validate and normalize an optional string."""

    if value is None:
        return ""

    if not isinstance(value, str):
        raise TypeError(f"{field_name} must be a string.")

    return value.strip()


def _normalize_string_list(
    values: list,
    field_name: str,
) -> list[str]:
    """Validate and deduplicate a list of strings."""

    if not isinstance(values, list):
        raise TypeError(f"{field_name} must be a list.")

    normalized = []
    seen = set()

    for index, value in enumerate(values, start=1):
        if not isinstance(value, str):
            raise TypeError(
                f"{field_name} entry {index} must be a string."
            )

        value = value.strip()

        if not value:
            continue

        key = value.casefold()

        if key not in seen:
            normalized.append(value)
            seen.add(key)

    return normalized


def create_architecture_item(
    item_id: str,
    category: str,
    title: str,
    description: str,
    decision_type: str = "recommendation",
    evidence_type: str = "inferred",
    confidence: str = "medium",
    requirement_ids: list[str] | None = None,
    rationale: str = "",
) -> dict[str, Any]:
    """
    Create a normalized architecture decision or component.

    decision_type describes why the item exists.
    evidence_type describes the evidence supporting it.
    """

    item_id = _required_string(item_id, "Architecture item ID")
    category = _required_string(category, "Architecture category")
    title = _required_string(title, "Architecture title")
    description = _required_string(
        description,
        "Architecture description",
    )

    if decision_type not in DECISION_TYPES:
        raise ValueError(
            f"Unsupported architecture decision type: {decision_type}"
        )

    if evidence_type not in EVIDENCE_TYPES:
        raise ValueError(
            f"Unsupported evidence type: {evidence_type}"
        )

    if confidence not in CONFIDENCE_LEVELS:
        raise ValueError(
            f"Unsupported confidence level: {confidence}"
        )

    if requirement_ids is None:
        requirement_ids = []

    requirement_ids = _normalize_string_list(
        requirement_ids,
        "requirement_ids",
    )

    rationale = _optional_string(rationale, "rationale")

    return {
        "id": item_id,
        "category": category,
        "title": title,
        "description": description,
        "decision_type": decision_type,
        "evidence_type": evidence_type,
        "confidence": confidence,
        "requirement_ids": requirement_ids,
        "rationale": rationale,
    }


def create_traceability_item(
    architecture_item_id: str,
    requirement_ids: list[str],
    relationship: str,
    explanation: str,
) -> dict[str, Any]:
    """Connect an architecture item to its supporting requirements."""

    architecture_item_id = _required_string(
        architecture_item_id,
        "Architecture item ID",
    )

    requirement_ids = _normalize_string_list(
        requirement_ids,
        "requirement_ids",
    )

    if not requirement_ids:
        raise ValueError(
            "At least one requirement ID is required for traceability."
        )

    if relationship not in TRACEABILITY_RELATIONSHIPS:
        raise ValueError(
            f"Unsupported traceability relationship: {relationship}"
        )

    explanation = _required_string(
        explanation,
        "Traceability explanation",
    )

    return {
        "architecture_item_id": architecture_item_id,
        "requirement_ids": requirement_ids,
        "relationship": relationship,
        "explanation": explanation,
    }


def create_missing_information_item(
    field: str,
    description: str,
    impact: str,
    priority: str = "medium",
) -> dict[str, str]:
    """Create an unresolved architecture information entry."""

    field = _required_string(field, "Missing-information field")
    description = _required_string(
        description,
        "Missing-information description",
    )
    impact = _optional_string(impact, "Missing-information impact")

    if priority not in PRIORITY_LEVELS:
        raise ValueError(
            f"Unsupported missing-information priority: {priority}"
        )

    return {
        "field": field,
        "description": description,
        "impact": impact,
        "priority": priority,
        "evidence_type": "unknown",
    }


def create_clarification_item(
    question: str,
    reason: str,
    priority: str = "medium",
) -> dict[str, str]:
    """Create a question requiring developer clarification."""

    question = _required_string(
        question,
        "Clarification question",
    )
    reason = _optional_string(reason, "Clarification reason")

    if priority not in PRIORITY_LEVELS:
        raise ValueError(
            f"Unsupported clarification priority: {priority}"
        )

    return {
        "question": question,
        "reason": reason,
        "priority": priority,
    }


def create_architecture_plan(
    original_request: str,
    application_name: str = "",
    source_requirement_schema_version: str = "1.0",
) -> dict[str, Any]:
    """Create an empty architecture plan."""

    original_request = _required_string(
        original_request,
        "Original request",
    )

    application_name = _optional_string(
        application_name,
        "Application name",
    )

    source_requirement_schema_version = _required_string(
        source_requirement_schema_version,
        "Source requirement schema version",
    )

    return {
        "schema_version": ARCHITECTURE_SCHEMA_VERSION,
        "source_requirement_schema_version": (
            source_requirement_schema_version
        ),
        "application_name": application_name,
        "original_request": original_request,

        "application_overview": {
            "purpose": "",
            "architecture_style": "",
            "design_summary": "",
        },

        "api_led_architecture": [],
        "applications": [],
        "flows": [],
        "connectors": [],
        "dataweave_transformations": [],
        "error_handling": [],
        "security_design": [],

        "architecture_decisions": [],
        "requirement_traceability": [],

        "assumptions": [],
        "missing_information": [],
        "clarification_questions": [],

        "readiness": {
            "status": "pending",
            "ready_for_review": False,
            "blocking_items": [],
            "summary": "",
        },

        "planning_status": "pending",
        "ready_for_review": False,
    }
