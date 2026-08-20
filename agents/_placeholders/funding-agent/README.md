# Funding Agent — Placeholder

**Status:** Not built yet.

Owns route: `funding` (see `routing/routing-targets.yaml`)

## Current handling

Until this agent exists, the Master Routing Agent sends `funding`-routed
handoffs to **Human Review**, tagged `intended_route: funding`, so a human
picks up the lead with the full context the Sales Agent already collected
(see `agents/sales-agent/crm-schema.yaml` → `categories.funding`).

## When this agent is built, it should expect

An inbound `routing/handoff-schema.yaml` object with `route: funding` and
`crm_fields` populated per `agents/sales-agent/crm-schema.yaml` →
`categories.funding` (`funding_purpose`, `amount_needed_range`,
`business_or_personal`, and optionally `time_in_business`,
`monthly_revenue_range`, `has_existing_debt_or_loans`).

## Not in scope for this pass

Its own instructions, knowledge base content, and test scenarios. This stub
exists only so the routing table has a real folder to point to.
