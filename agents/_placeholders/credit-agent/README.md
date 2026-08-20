# Credit Agent — Placeholder

**Status:** Not built yet.

Owns route: `credit` (see `routing/routing-targets.yaml`)

## Current handling

Until this agent exists, the Master Routing Agent sends `credit`-routed
handoffs to **Human Review**, tagged `intended_route: credit`, so a human
picks up the lead with the full context the Sales Agent already collected
(see `agents/sales-agent/crm-schema.yaml` → `categories.credit`).

## When this agent is built, it should expect

An inbound `routing/handoff-schema.yaml` object with `route: credit` and
`crm_fields` populated per `agents/sales-agent/crm-schema.yaml` →
`categories.credit` (`credit_goal`, `credit_type`, `approx_score_range`, and
optionally `known_negative_items`, `state`).

## Not in scope for this pass

Its own instructions, knowledge base content, and test scenarios. This stub
exists only so the routing table has a real folder to point to.
