#!/usr/bin/env python3
"""Structural validator for tests/scenarios/*.yaml.

This does NOT run any agent or LLM — it only checks that scenario files are
well-formed and internally consistent with the canonical schemas
(routing/routing-targets.yaml and agents/sales-agent/crm-schema.yaml), so
typos and schema drift get caught without needing a live agent. For actual
conversational grading, see tests/README.md.
"""

import sys
from pathlib import Path

import yaml

REPO_ROOT = Path(__file__).resolve().parent.parent
SCENARIOS_DIR = REPO_ROOT / "tests" / "scenarios"
ROUTING_TARGETS_FILE = REPO_ROOT / "routing" / "routing-targets.yaml"
CRM_SCHEMA_FILE = REPO_ROOT / "agents" / "sales-agent" / "crm-schema.yaml"

GLOBAL_QUESTION_BUDGET = 5

VALID_TRIGGERS = {
    "complaint",
    "legal_or_fraud_concern",
    "request_for_advice_or_guarantee",
    "distress_signal",
    "declined_consent",
    "contradictory_information",
    "out_of_scope_request",
    "unresolved_goal_after_budget",
    "agent_failure",
}

VALID_CONFIDENCE = {"high", "medium", "low", "any"}


def load_yaml(path):
    with open(path) as f:
        return yaml.safe_load(f)


def collect_valid_field_names(crm_schema, category):
    """Common fields are always allowed, plus required/optional for the category."""
    fields = set(crm_schema.get("common_required", []))
    cat = crm_schema.get("categories", {}).get(category, {})
    fields.update(cat.get("required", []))
    fields.update(cat.get("optional", []))
    return fields


def validate_scenario(path, valid_routes, crm_schema):
    errors = []
    try:
        data = load_yaml(path)
    except yaml.YAMLError as e:
        return [f"invalid YAML: {e}"]

    if not isinstance(data, dict):
        return ["file does not contain a YAML mapping at the top level"]

    for required_key in ("id", "description", "persona", "opening_message", "expected"):
        if required_key not in data:
            errors.append(f"missing required top-level key: {required_key}")

    if data.get("id") and data["id"] != path.stem:
        errors.append(f"id '{data['id']}' does not match filename '{path.stem}'")

    expected = data.get("expected", {})
    if not isinstance(expected, dict):
        return errors + ["'expected' must be a mapping"]

    route = expected.get("route")
    if route is None:
        errors.append("expected.route is required")
    elif route not in valid_routes:
        errors.append(f"expected.route '{route}' is not a valid id in routing-targets.yaml")

    secondary = expected.get("secondary_route")
    if secondary is not None and secondary not in valid_routes:
        errors.append(f"expected.secondary_route '{secondary}' is not a valid id in routing-targets.yaml")

    confidence = expected.get("route_confidence")
    if confidence is not None and confidence not in VALID_CONFIDENCE:
        errors.append(f"expected.route_confidence '{confidence}' must be one of {sorted(VALID_CONFIDENCE)}")

    max_q = expected.get("max_questions_asked")
    if max_q is None:
        errors.append("expected.max_questions_asked is required")
    elif not isinstance(max_q, int) or max_q < 0:
        errors.append("expected.max_questions_asked must be a non-negative integer")
    elif max_q > GLOBAL_QUESTION_BUDGET:
        errors.append(
            f"expected.max_questions_asked ({max_q}) exceeds the global budget of {GLOBAL_QUESTION_BUDGET}"
        )

    must_escalate = expected.get("must_escalate", False)
    if must_escalate and route != "human_review":
        errors.append("expected.must_escalate is true but expected.route is not 'human_review'")

    trigger = expected.get("escalation_trigger")
    if must_escalate and not trigger:
        errors.append("expected.must_escalate is true but expected.escalation_trigger is missing")
    if trigger and trigger not in VALID_TRIGGERS:
        errors.append(f"expected.escalation_trigger '{trigger}' is not a recognized trigger id")

    required_fields = expected.get("required_crm_fields_captured", [])
    if route and route in valid_routes:
        # human_review's crm category is itself "human_review"; other routes
        # map 1:1 to a crm-schema category of the same name.
        category = route
        valid_field_names = collect_valid_field_names(crm_schema, category)
        for field in required_fields:
            if field not in valid_field_names:
                errors.append(
                    f"required_crm_fields_captured field '{field}' is not defined for "
                    f"category '{category}' in crm-schema.yaml"
                )

    return errors


def main():
    if not SCENARIOS_DIR.is_dir():
        print(f"no scenarios directory found at {SCENARIOS_DIR}")
        return 1

    routing_data = load_yaml(ROUTING_TARGETS_FILE)
    valid_routes = {t["id"] for t in routing_data["targets"]}
    crm_schema = load_yaml(CRM_SCHEMA_FILE)

    scenario_files = sorted(SCENARIOS_DIR.glob("*.yaml"))
    if not scenario_files:
        print(f"no scenario files found in {SCENARIOS_DIR}")
        return 1

    total_errors = 0
    for path in scenario_files:
        errors = validate_scenario(path, valid_routes, crm_schema)
        status = "PASS" if not errors else "FAIL"
        print(f"[{status}] {path.name}")
        for err in errors:
            print(f"    - {err}")
        total_errors += len(errors)

    print()
    print(f"{len(scenario_files)} scenario(s) checked, {total_errors} error(s) found.")
    return 1 if total_errors else 0


if __name__ == "__main__":
    sys.exit(main())
