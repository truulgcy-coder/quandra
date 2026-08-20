# Insurance Agent — Placeholder

**Status:** Not built yet.

Owns route: `insurance` (see `routing/routing-targets.yaml`)

## Current handling

Until this agent exists, the Master Routing Agent sends `insurance`-routed
handoffs to **Human Review**, tagged `intended_route: insurance`, so a
**licensed** human picks up the lead with the full context the Sales Agent
already collected (see `agents/sales-agent/crm-schema.yaml` →
`categories.insurance`). This matters more than most placeholders: insurance
is state-licensed and suitability-regulated, so this route must never be
handled by anyone (human or agent) without the appropriate license.

## When this agent is built, it should expect

An inbound `routing/handoff-schema.yaml` object with `route: insurance` and
`crm_fields` populated per `agents/sales-agent/crm-schema.yaml` →
`categories.insurance` (`insurance_interest`, `coverage_for`, and optionally
`state`, `rough_budget_range`). It will never contain date of birth, health
information, SSN, or a specific coverage quote — the Sales Agent is
explicitly barred from collecting those (`never_collect` in
`crm-schema.yaml`).

## Not in scope for this pass

Its own instructions, knowledge base content, and test scenarios. This stub
exists only so the routing table has a real folder to point to.
