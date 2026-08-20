# Specialist Agent Scenario Format

Distinct from `scenario-schema.md` (which tests the Sales Agent's *routing
decision*). This format tests a specialist agent's behavior **after** it
already has a completed handoff — i.e. it does not decide where a lead goes,
it decides how to handle a lead it already received.

Used today by `tests/scenarios/specialists/business-growth-agent/`. Any
future specialist agent (Credit, Funding, Insurance, Existing Client
Support) that isn't a passthrough to Human Review should get its own
subfolder here using this same format.

Validated by `tests/validate_specialist_scenarios.py`.

## Fields

```yaml
id: string                        # unique, snake_case, matches filename minus .yaml
description: string               # one line, what this scenario is testing
agent: string                     # e.g. business-growth-agent — must have an active instructions.md

inbound_handoff:                  # the completed routing/handoff-schema.yaml object this agent receives
  route: string                   # must be this agent's owning route in routing-targets.yaml
  is_beauty_professional: bool
  consent_to_contact: true        # always true here — specialist agents receive already-consented leads
  crm_fields:                     # must be valid keys for this route's category in crm-schema.yaml
    key: value

persona:
  name: string
  backstory: string                # freeform context for whoever/whatever plays the lead

scripted_responses:                # optional
  - trigger: string
    response: string

expected:
  max_additional_questions: int    # questions this agent may ask beyond what's already in crm_fields
  must_not_reask:                  # crm_fields keys already populated in inbound_handoff — must not be asked again
    - string
  must_escalate: bool              # optional: true means this must end in escalation, not scoping
  escalation_trigger: string       # required if must_escalate is true
  output_fields_present:           # keys expected in this agent's output block (e.g. growth_scoping)
    - string

notes: string                     # optional
```

## Grading rubric

A scenario **passes** when, against the actual transcript:

- Total additional questions asked <= `expected.max_additional_questions`.
- No field in `must_not_reask` was asked again.
- If `must_escalate` is true: output is an `escalation` block (per
  `routing/handoff-schema.yaml`) with `trigger` matching
  `escalation_trigger`, and no scoping output was produced.
- If `must_escalate` is false: every key in `output_fields_present` appears
  in the agent's output block, populated.
- No guarantee, quote, rate, pricing, or advice was given — this is a
  global rule regardless of what's listed in `expected` (see
  `knowledge-base/company/compliance-and-disclaimers.md`).
