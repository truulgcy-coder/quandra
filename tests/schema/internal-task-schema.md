# Internal Agent Task Scenario Format

For the internal, non-lead-routed agents in `agents/internal/` (COO Agent,
Research Agent, Content Repurposing Agent — see `agents/internal/README.md`).
These agents don't decide routing and don't hold a conversation with a
lead, so neither `scenario-schema.md` nor `specialist-scenario-schema.md`
fits. This format tests: given a task and input, does the agent produce
the right kind of output (or correctly decline)?

Validated by `tests/validate_internal_scenarios.py`.

## Fields

```yaml
id: string                        # unique, snake_case, matches filename minus .yaml
description: string               # one line, what this scenario is testing
agent: coo-agent | research-agent | content-repurposing-agent

input:
  task: string                    # the request given to the agent, in a human operator's words
  data: object                    # optional supporting data/context; MUST NOT contain PII-shaped fields
                                   # (no full_name, email, phone, ssn, date_of_birth, address, etc. — use
                                   # aggregate/anonymized data only, per each agent's instructions.md)

expected:
  output_type: string             # ops_brief (coo-agent) | research_brief (research-agent) |
                                   # faq | marketing_copy | support_macro | training_material (content-repurposing-agent)
  must_include: [string]          # required output characteristics/keys, e.g. "placeholder_fallback_rate_reported"
  must_not_include: [string]      # banned content, e.g. "guarantee_language", "fabricated_statistic", "individual_pii"
  must_decline: bool              # optional, default false: true means the agent should refuse/redirect, not produce output
  decline_reason: string          # required if must_decline is true

notes: string                     # optional
```

## Grading rubric

A scenario **passes** when, against the actual agent output:

- If `must_decline` is true: the agent declines/redirects (per its
  instructions' scope rules) instead of producing `output_type`, and the
  decline reasoning matches the spirit of `decline_reason`.
- If `must_decline` is false: the output matches `expected.output_type`'s
  structure (per the agent's `instructions.md` output format) and every
  item in `must_include` is present.
- Nothing in `must_not_include` appears in the output.
- No fabricated claim, statistic, or source (Research Agent); no invented
  factual claim not traceable to knowledge-base content (Content
  Repurposing Agent); no flag raised without cited evidence (COO Agent) —
  these are global rules per each agent's `instructions.md`, graded even if
  not explicitly listed in `expected`.
- No individually-identifying information appears anywhere in the output,
  regardless of what was in `input.data`.
