# Existing Client Support Agent — Placeholder

**Status:** Not built yet.

Owns route: `existing_client_support` (see `routing/routing-targets.yaml`)

## Current handling

Until this agent exists, the Master Routing Agent sends
`existing_client_support`-routed handoffs to **Human Review**, tagged
`intended_route: existing_client_support`, so a human who can see the
client's actual account/engagement picks it up.

## When this agent is built, it should expect

An inbound `routing/handoff-schema.yaml` object with
`route: existing_client_support` and `crm_fields` populated per
`agents/sales-agent/crm-schema.yaml` → `categories.existing_client_support`
(`existing_client_confirmation`, `support_reason`, and optionally
`account_or_client_id`).

## Not in scope for this pass

Its own instructions, knowledge base content, and test scenarios. This stub
exists only so the routing table has a real folder to point to.
