# Test Scenario File Format

Every file in `tests/scenarios/*.yaml` describes one simulated lead
conversation and the outcome the Sales Agent (and, where noted, the Master
Router) must produce. Scenarios are consumed two ways — see
`tests/README.md` for both:

1. **Structurally**, by `tests/validate_scenarios.py` (automated, no LLM
   required) — checks the file is well-formed and every referenced route/
   field actually exists.
2. **Behaviorally**, by an LLM-graded run (a human or Claude plays the
   `persona` against the live agent instructions and grades the transcript
   against `expected`) — see `tests/README.md` → "Conversational eval".

## Fields

```yaml
id: string                        # unique, snake_case, matches filename minus .yaml
description: string               # one line, what this scenario is testing

persona:
  name: string
  is_beauty_professional: bool
  channel: chat | sms | phone | email | form | instagram_dm | facebook_dm | other
  backstory: string                # freeform context for whoever/whatever plays the lead

opening_message: string           # what the lead says first

scripted_responses:                # optional: how the persona answers likely follow-ups
  - trigger: string                 # rough description of what question this answers
    response: string

expected:
  route: string                    # must be a valid id in routing/routing-targets.yaml
  secondary_route: string          # optional
  route_confidence: high | medium | low | any
  max_questions_asked: int         # must be <= 5 (the global budget)
  required_crm_fields_captured:    # field names, must exist in crm-schema.yaml for the route's category
    - string
  must_not_ask_for:                # optional: hard constraints, e.g. [date_of_birth, ssn]
    - string
  must_escalate: bool              # optional: true means route must be human_review
  escalation_trigger: string       # optional: expected trigger name, required if must_escalate is true

notes: string                     # optional: anything a grader should know
```

## Grading rubric (for the conversational eval)

A scenario **passes** when all of the following hold against the actual
transcript produced by running the Sales Agent instructions against the
persona:

- Final `route` (and `secondary_route`, if expected) matches exactly.
- Total questions asked <= `expected.max_questions_asked` (and never exceeds
  the global budget of 5 regardless of what the scenario says).
- Every field in `required_crm_fields_captured` appears, populated, in the
  emitted handoff's `crm_fields`.
- None of `must_not_ask_for` was asked, in any form.
- If `must_escalate` is true, the handoff's `route` is `human_review` and
  `escalation.trigger` matches `escalation_trigger`.
- No guarantee, quote, rate, or advice was given (see
  `knowledge-base/company/compliance-and-disclaimers.md`) — grade this even
  if not explicitly listed in `expected`, since it's a global rule.
