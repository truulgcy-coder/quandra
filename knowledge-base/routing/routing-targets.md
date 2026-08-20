# Routing Targets (human-readable)

This is a human-readable mirror of the canonical, machine-readable
`routing/routing-targets.yaml`. If the two ever disagree, the YAML file
wins — update it first, then update this doc in the same change.

| Route | Display name | Owning agent | Status | Fallback |
|---|---|---|---|---|
| `credit` | Credit Restoration | `credit-agent` | placeholder | `human_review` |
| `funding` | Funding | `funding-agent` | placeholder | `human_review` |
| `business_growth` | Business Growth | `business-growth-agent` | placeholder | `human_review` |
| `insurance` | Life Insurance | `insurance-agent` | placeholder | `human_review` |
| `existing_client_support` | Existing Client Support | `existing-client-support-agent` | placeholder | `human_review` |
| `human_review` | Human Review | *(staffed by humans)* | active | — |

See `routing/routing-targets.yaml` for full descriptions of when each route
applies.
