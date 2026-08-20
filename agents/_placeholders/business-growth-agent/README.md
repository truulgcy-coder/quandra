# Business Growth Agent — Placeholder

**Status:** Not built yet.

Owns route: `business_growth` (see `routing/routing-targets.yaml`)

## Current handling

Until this agent exists, the Master Routing Agent sends
`business_growth`-routed handoffs to **Human Review**, tagged
`intended_route: business_growth`, so a human picks up the lead with the
full context the Sales Agent already collected (see
`agents/sales-agent/crm-schema.yaml` → `categories.business_growth`).

## When this agent is built, it should expect

An inbound `routing/handoff-schema.yaml` object with `route: business_growth`
and `crm_fields` populated per `agents/sales-agent/crm-schema.yaml` →
`categories.business_growth` (`business_type`, `growth_goal`,
`current_stage`, and optionally `current_monthly_revenue_range`,
`team_size`).

## Not in scope for this pass

Its own instructions, knowledge base content, and test scenarios. This stub
exists only so the routing table has a real folder to point to.
