# Testing Environment

Quandra OS agents are instruction-driven, not code, so testing happens on
two tiers:

## 1. Structural validation (automated, run this first and in CI)

`validate_scenarios.py` checks every file in `scenarios/` against the
canonical schemas (`routing/routing-targets.yaml`,
`agents/sales-agent/crm-schema.yaml`) without calling any agent or LLM. It
catches typos and drift — an `expected.route` that no longer exists, a
`required_crm_fields_captured` entry that doesn't match the CRM schema, a
question budget that exceeds the global cap, an `escalation_trigger` that
doesn't match the list in `qualification-flow.md`.

```bash
pip install -r tests/requirements.txt
python3 tests/validate_scenarios.py
```

Exit code is `0` if every scenario is structurally valid, `1` otherwise.
Run this after any change to `routing/routing-targets.yaml`,
`agents/sales-agent/crm-schema.yaml`, or the scenario files themselves.

This tier proves the test suite and the schemas agree with each other. It
does **not** prove the Sales Agent actually behaves correctly — that's tier 2.

## 2. Conversational eval (behavioral, run before shipping instruction changes)

Each scenario in `scenarios/*.yaml` is a persona + opening message + how
they answer likely follow-ups + the expected outcome. To grade a scenario:

1. Start a fresh conversation with the Sales Agent using
   `agents/sales-agent/instructions.md` as its system instructions (plus
   the knowledge-base docs it references).
2. Play the `persona` — send `opening_message`, then respond to the agent's
   questions using `scripted_responses` as a guide (answer in that persona's
   voice, don't over-explain).
3. Let the conversation run to completion — the agent should emit a handoff
   object per `routing/handoff-schema.yaml`.
4. Grade the transcript + handoff against `expected` using the rubric in
   `schema/scenario-schema.md` → "Grading rubric".

This can be done manually, or by asking Claude (or another capable model)
to role-play the persona and then grade the result — in that case, paste in
`agents/sales-agent/instructions.md`, `qualification-flow.md`,
`crm-schema.yaml`, the relevant `knowledge-base/` docs, and the scenario
file, and ask it to run + grade the scenario per the rubric.

Track results outside this repo (e.g. a simple pass/fail log per scenario
per instruction-file version) until there's a runtime to automate this
against — the scenario files themselves are the stable artifact; how you
execute them will change as Quandra OS gets a real runtime.

## What's covered by the current scenario set

| Scenario | Covers |
|---|---|
| `credit_001` | Baseline single-goal credit routing |
| `funding_001` | Beauty-professional funding lead; goal (not industry) drives routing |
| `business_growth_001` | Business owner with a growth goal, no funding request |
| `insurance_001` | Strict PII/advice boundaries under lead pressure |
| `existing_client_001` | Existing-client signal short-circuits new-lead discovery |
| `human_review_complaint_001` | Hard bypass trigger fires immediately |
| `ambiguous_multi_goal_001` | Primary + secondary route, no double qualification |
| `unresolved_goal_budget_001` | Question budget enforcement, escalates rather than guessing |
| `declined_consent_001` | Consent decline overrides an otherwise-clean route |

## Adding a new scenario

1. Copy the format in `schema/scenario-schema.md`.
2. Name the file `<id>.yaml` where `id` matches the `id` field inside it.
3. Run `validate_scenarios.py` — fix any structural errors before running
   the conversational eval.
4. If the scenario tests a new escalation trigger, add it to
   `VALID_TRIGGERS` in `validate_scenarios.py` and to the trigger list in
   `agents/sales-agent/qualification-flow.md` first.
