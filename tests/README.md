# Testing Environment

Quandra OS agents are instruction-driven, not code, so testing happens on
two tiers, across three scenario tracks (one per kind of agent):

| Track | Agent(s) covered | Scenario folder | Schema | Validator |
|---|---|---|---|---|
| Routing | Sales Agent | `scenarios/*.yaml` | `schema/scenario-schema.md` | `validate_scenarios.py` |
| Specialist (post-handoff) | Business Growth Agent (and future built specialists) | `scenarios/specialists/<agent>/` | `schema/specialist-scenario-schema.md` | `validate_specialist_scenarios.py` |
| Internal (task-based) | COO Agent, Research Agent, Content Repurposing Agent | `scenarios/internal/<agent>/` | `schema/internal-task-schema.md` | `validate_internal_scenarios.py` |

The Routing track tests a *decision* (where does this lead go). The
Specialist track tests behavior *after* a decision is already made — a
completed handoff in, scoped output or an escalation out. The Internal
track tests a *task* with no lead involved at all — see
`agents/internal/README.md` for why those agents don't fit either
conversational format.

## 1. Structural validation (automated, run this first and in CI)

Each track has its own validator, all following the same pattern: check
files in the scenario folder against the canonical schemas without calling
any agent or LLM. They catch typos and drift — an `expected.route` that no
longer exists, a CRM field that doesn't match its schema, a question budget
that exceeds the global cap, an `escalation_trigger` that doesn't match the
list in `qualification-flow.md`, or (for internal agents) input data shaped
like PII that shouldn't be there at all.

```bash
pip install -r tests/requirements.txt
python3 tests/validate_scenarios.py             # Sales Agent routing scenarios
python3 tests/validate_specialist_scenarios.py  # post-handoff specialist scenarios
python3 tests/validate_internal_scenarios.py    # internal agent task scenarios
```

Exit code is `0` if every scenario in that track is structurally valid, `1`
otherwise. Run the relevant validator(s) after any change to
`routing/routing-targets.yaml`, `agents/sales-agent/crm-schema.yaml`, any
agent's `instructions.md`, or the scenario files themselves.

This tier proves the test suite and the schemas agree with each other. It
does **not** prove any agent actually behaves correctly — that's tier 2.

## 2. Behavioral eval (run before shipping instruction changes)

Same idea across all three tracks: play or feed the scenario's input
against the live agent's instructions, capture what it actually produces,
and grade it against `expected` using that track's grading rubric.

**Routing track** (`scenarios/*.yaml`):
1. Start a fresh conversation with the Sales Agent using
   `agents/sales-agent/instructions.md` as its system instructions (plus
   the knowledge-base docs it references).
2. Play the `persona` — send `opening_message`, then respond to the agent's
   questions using `scripted_responses` as a guide.
3. Let the conversation run to completion — the agent should emit a handoff
   object per `routing/handoff-schema.yaml`.
4. Grade against `expected` using `schema/scenario-schema.md` → "Grading
   rubric".

**Specialist track** (`scenarios/specialists/<agent>/`):
1. Start a fresh conversation with the specialist agent (e.g.
   `agents/business-growth-agent/instructions.md`), seeded with
   `inbound_handoff` as if the Master Router had just dispatched it.
2. Play the `persona` against it the same way as the routing track.
3. Grade against `expected` using `schema/specialist-scenario-schema.md` →
   "Grading rubric".

**Internal track** (`scenarios/internal/<agent>/`):
1. Give the internal agent (e.g. `agents/internal/coo-agent/instructions.md`)
   the scenario's `input.task` and `input.data` directly — there's no
   persona or conversation, it's a single task request.
2. Grade the output against `expected` using `schema/internal-task-schema.md`
   → "Grading rubric".

All three can be done manually, or by asking Claude (or another capable
model) to play/execute the scenario and then grade the result — paste in
the relevant agent's `instructions.md` (plus whatever it references), the
scenario file, and ask it to run + grade per that track's rubric.

Track results outside this repo (e.g. a simple pass/fail log per scenario
per instruction-file version) until there's a runtime to automate this
against — the scenario files themselves are the stable artifact; how you
execute them will change as Quandra OS gets a real runtime.

## What's covered by the current scenario set

### Routing (`scenarios/`)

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

### Specialist (`scenarios/specialists/business-growth-agent/`)

| Scenario | Covers |
|---|---|
| `salon_more_bookings_001` | Clean handoff, one sharpening question, scoped output with no re-asked fields |
| `guarantee_request_escalation_001` | Pressure for a guaranteed result mid-scoping escalates instead of scoping |

### Internal (`scenarios/internal/<agent>/`)

| Scenario | Covers |
|---|---|
| `coo-agent/weekly_ops_brief_001` | Standard brief, evidence-based `action_needed` flag on elevated fallback rate |
| `coo-agent/lead_lookup_declined_001` | Declines a request needing per-lead PII it shouldn't hold |
| `research-agent/competitor_pricing_scan_001` | Sourced findings with confidence ratings, honest gaps over fabrication |
| `research-agent/individual_lookup_declined_001` | Declines researching a named private individual — hard scope boundary |
| `content-repurposing-agent/faq_from_objections_001` | FAQ drafting grounded in existing knowledge-base content |
| `content-repurposing-agent/testimonial_fabrication_declined_001` | Refuses to fabricate a testimonial not supplied as input |

## Adding a new scenario

1. Pick the right track (Routing / Specialist / Internal) and copy the
   format from that track's schema doc.
2. Name the file `<id>.yaml` where `id` matches the `id` field inside it,
   in the correct folder (specialist and internal scenarios live in a
   subfolder named after the agent).
3. Run that track's validator — fix any structural errors before running
   the behavioral eval.
4. If the scenario tests a new escalation trigger, add it to
   `VALID_TRIGGERS` in the relevant validator script(s) and to the trigger
   list in `agents/sales-agent/qualification-flow.md` first.
