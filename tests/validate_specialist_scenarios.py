#!/usr/bin/env python3
"""Structural validator for tests/scenarios/specialists/*/*.yaml.

Companion to validate_scenarios.py, which validates Sales Agent routing
scenarios. This validates specialist-agent scenarios (see
tests/schema/specialist-scenario-schema.md) — conversations that start from
an already-completed handoff rather than deciding where a lead goes.

Does NOT run any agent or LLM — only checks structural consistency against
routing/routing-targets.yaml and agents/sales-agent/crm-schema.yaml.
"""

import sys
from pathlib import Path

import yaml

REPO_ROOT = Path(__file__).resolve().parent.parent
SPECIALISTS_DIR = REPO_ROOT / "tests" / "scenarios" / "specialists"
ROUTING_TARGETS_FILE = REPO_ROOT / "routing" / "routing-targets.yaml"
CRM_SCHEMA_FILE = REPO_ROOT / "agents" / "sales-agent" / "crm-schema.yaml"
AGENTS_DIR = REPO_ROOT / "agents"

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


def load_yaml(path):
    with open(path) as f:
        return yaml.safe_load(f)


def collect_valid_field_names(crm_schema, category):
    fields = set(crm_schema.get("common_required", []))
    cat = crm_schema.get("categories", {}).get(category, {})
    fields.update(cat.get("required", []))
    fields.update(cat.get("optional", []))
    return fields


def validate_scenario(path, agent_folder_name, valid_routes, crm_schema):
    errors = []
    try:
        data = load_yaml(path)
    except yaml.YAMLError as e:
        return [f"invalid YAML: {e}"]

    if not isinstance(data, dict):
        return ["file does not contain a YAML mapping at the top level"]

    for required_key in ("id", "description", "agent", "inbound_handoff", "persona", "expected"):
        if required_key not in data:
            errors.append(f"missing required top-level key: {required_key}")

    if data.get("id") and data["id"] != path.stem:
        errors.append(f"id '{data['id']}' does not match filename '{path.stem}'")

    agent = data.get("agent")
    if agent and agent != agent_folder_name:
        errors.append(f"agent '{agent}' does not match containing folder '{agent_folder_name}'")

    instructions_path = AGENTS_DIR / agent_folder_name / "instructions.md"
    if not instructions_path.is_file():
        errors.append(f"no instructions.md found for agent '{agent_folder_name}' at {instructions_path}")

    inbound = data.get("inbound_handoff", {})
    if not isinstance(inbound, dict):
        return errors + ["'inbound_handoff' must be a mapping"]

    route = inbound.get("route")
    if route is None:
        errors.append("inbound_handoff.route is required")
    elif route not in valid_routes:
        errors.append(f"inbound_handoff.route '{route}' is not a valid id in routing-targets.yaml")
    else:
        owning_agent = valid_routes[route].get("owning_agent")
        if owning_agent != agent_folder_name:
            errors.append(
                f"inbound_handoff.route '{route}' is owned by '{owning_agent}', not '{agent_folder_name}'"
            )

    if inbound.get("consent_to_contact") is not True:
        errors.append("inbound_handoff.consent_to_contact must be true (specialist agents only receive consented leads)")

    crm_fields = inbound.get("crm_fields", {})
    if route and route in valid_routes:
        valid_field_names = collect_valid_field_names(crm_schema, route)
        for field in crm_fields:
            if field not in valid_field_names:
                errors.append(f"inbound_handoff.crm_fields field '{field}' is not defined for category '{route}' in crm-schema.yaml")

    expected = data.get("expected", {})
    if not isinstance(expected, dict):
        return errors + ["'expected' must be a mapping"]

    max_q = expected.get("max_additional_questions")
    if max_q is None:
        errors.append("expected.max_additional_questions is required")
    elif not isinstance(max_q, int) or max_q < 0:
        errors.append("expected.max_additional_questions must be a non-negative integer")

    must_escalate = expected.get("must_escalate", False)
    trigger = expected.get("escalation_trigger")
    if must_escalate and not trigger:
        errors.append("expected.must_escalate is true but expected.escalation_trigger is missing")
    if trigger and trigger not in VALID_TRIGGERS:
        errors.append(f"expected.escalation_trigger '{trigger}' is not a recognized trigger id")
    if not must_escalate and not expected.get("output_fields_present"):
        errors.append("expected.output_fields_present is required when must_escalate is false")

    must_not_reask = expected.get("must_not_reask", [])
    for field in must_not_reask:
        if field not in crm_fields:
            errors.append(f"expected.must_not_reask field '{field}' is not present in inbound_handoff.crm_fields (nothing to avoid re-asking)")

    return errors


def main():
    if not SPECIALISTS_DIR.is_dir():
        print(f"no specialists directory found at {SPECIALISTS_DIR}")
        return 1

    routing_data = load_yaml(ROUTING_TARGETS_FILE)
    valid_routes = {t["id"]: t for t in routing_data["targets"]}
    crm_schema = load_yaml(CRM_SCHEMA_FILE)

    agent_dirs = sorted(d for d in SPECIALISTS_DIR.iterdir() if d.is_dir())
    if not agent_dirs:
        print(f"no agent subfolders found in {SPECIALISTS_DIR}")
        return 1

    total_errors = 0
    total_files = 0
    for agent_dir in agent_dirs:
        scenario_files = sorted(agent_dir.glob("*.yaml"))
        for path in scenario_files:
            total_files += 1
            errors = validate_scenario(path, agent_dir.name, valid_routes, crm_schema)
            status = "PASS" if not errors else "FAIL"
            print(f"[{status}] {agent_dir.name}/{path.name}")
            for err in errors:
                print(f"    - {err}")
            total_errors += len(errors)

    print()
    print(f"{total_files} specialist scenario(s) checked, {total_errors} error(s) found.")
    return 1 if total_errors else 0


if __name__ == "__main__":
    sys.exit(main())
