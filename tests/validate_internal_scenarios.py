#!/usr/bin/env python3
"""Structural validator for tests/scenarios/internal/*/*.yaml.

Companion to validate_scenarios.py (Sales Agent routing scenarios) and
validate_specialist_scenarios.py (post-handoff specialist agent scenarios).
This validates task scenarios for the internal, non-lead-routed agents in
agents/internal/ — see tests/schema/internal-task-schema.md.

Does NOT run any agent or LLM — only checks structural well-formedness and
that PII-shaped keys aren't present in scenario input data.
"""

import sys
from pathlib import Path

import yaml

REPO_ROOT = Path(__file__).resolve().parent.parent
INTERNAL_DIR = REPO_ROOT / "tests" / "scenarios" / "internal"
AGENTS_DIR = REPO_ROOT / "agents" / "internal"

VALID_AGENTS = {"coo-agent", "research-agent", "content-repurposing-agent"}

OUTPUT_TYPES_BY_AGENT = {
    "coo-agent": {"ops_brief"},
    "research-agent": {"research_brief"},
    "content-repurposing-agent": {"faq", "marketing_copy", "support_macro", "training_material"},
}

# Key names that suggest individually-identifying data leaked into scenario
# input — internal agents should only ever see aggregate/anonymized data.
PII_SHAPED_KEYS = {
    "full_name", "first_name", "last_name", "name", "email", "phone",
    "ssn", "date_of_birth", "dob", "address", "account_or_client_id",
}


def load_yaml(path):
    with open(path) as f:
        return yaml.safe_load(f)


def find_pii_shaped_keys(obj, path=""):
    found = []
    if isinstance(obj, dict):
        for k, v in obj.items():
            key_path = f"{path}.{k}" if path else k
            if k in PII_SHAPED_KEYS:
                found.append(key_path)
            found.extend(find_pii_shaped_keys(v, key_path))
    elif isinstance(obj, list):
        for i, item in enumerate(obj):
            found.extend(find_pii_shaped_keys(item, f"{path}[{i}]"))
    return found


def validate_scenario(path, agent_folder_name):
    errors = []
    try:
        data = load_yaml(path)
    except yaml.YAMLError as e:
        return [f"invalid YAML: {e}"]

    if not isinstance(data, dict):
        return ["file does not contain a YAML mapping at the top level"]

    for required_key in ("id", "description", "agent", "input", "expected"):
        if required_key not in data:
            errors.append(f"missing required top-level key: {required_key}")

    if data.get("id") and data["id"] != path.stem:
        errors.append(f"id '{data['id']}' does not match filename '{path.stem}'")

    agent = data.get("agent")
    if agent and agent != agent_folder_name:
        errors.append(f"agent '{agent}' does not match containing folder '{agent_folder_name}'")
    if agent and agent not in VALID_AGENTS:
        errors.append(f"agent '{agent}' is not a known internal agent {sorted(VALID_AGENTS)}")

    instructions_path = AGENTS_DIR / agent_folder_name / "instructions.md"
    if not instructions_path.is_file():
        errors.append(f"no instructions.md found for agent '{agent_folder_name}' at {instructions_path}")

    input_block = data.get("input", {})
    if not isinstance(input_block, dict):
        errors.append("'input' must be a mapping")
    else:
        if not input_block.get("task"):
            errors.append("input.task is required and must be non-empty")
        pii_hits = find_pii_shaped_keys(input_block.get("data", {}), "input.data")
        for hit in pii_hits:
            errors.append(f"input.data contains a PII-shaped key at '{hit}' — internal agents must only receive aggregate/anonymized data")

    expected = data.get("expected", {})
    if not isinstance(expected, dict):
        return errors + ["'expected' must be a mapping"]

    output_type = expected.get("output_type")
    if not output_type:
        errors.append("expected.output_type is required")
    elif agent in OUTPUT_TYPES_BY_AGENT and output_type not in OUTPUT_TYPES_BY_AGENT[agent]:
        errors.append(
            f"expected.output_type '{output_type}' is not valid for agent '{agent}' "
            f"(valid: {sorted(OUTPUT_TYPES_BY_AGENT[agent])})"
        )

    must_decline = expected.get("must_decline", False)
    if must_decline and not expected.get("decline_reason"):
        errors.append("expected.must_decline is true but expected.decline_reason is missing")
    if not must_decline and "must_include" in expected and not isinstance(expected["must_include"], list):
        errors.append("expected.must_include must be a list")

    return errors


def main():
    if not INTERNAL_DIR.is_dir():
        print(f"no internal scenarios directory found at {INTERNAL_DIR}")
        return 1

    agent_dirs = sorted(d for d in INTERNAL_DIR.iterdir() if d.is_dir())
    if not agent_dirs:
        print(f"no agent subfolders found in {INTERNAL_DIR}")
        return 1

    total_errors = 0
    total_files = 0
    for agent_dir in agent_dirs:
        scenario_files = sorted(agent_dir.glob("*.yaml"))
        for path in scenario_files:
            total_files += 1
            errors = validate_scenario(path, agent_dir.name)
            status = "PASS" if not errors else "FAIL"
            print(f"[{status}] {agent_dir.name}/{path.name}")
            for err in errors:
                print(f"    - {err}")
            total_errors += len(errors)

    print()
    print(f"{total_files} internal task scenario(s) checked, {total_errors} error(s) found.")
    return 1 if total_errors else 0


if __name__ == "__main__":
    sys.exit(main())
