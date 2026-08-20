# Dispatch Logging

What the Master Routing Agent should log for every dispatch (see
`agents/master-router/instructions.md` → Responsibilities #5). This is
guidance for whatever CRM/analytics system Quandra OS is wired into — it
doesn't prescribe a specific implementation, just the fields that matter.

| Field | Why it matters |
|---|---|
| `handoff_id` | Ties the log entry back to the specific handoff object |
| `timestamp` | When dispatch happened |
| `source` | New contact vs. an existing handoff being forwarded |
| `route` | Where the Sales Agent (or a bypass trigger) said this should go |
| `target` | Where it was actually dispatched (may differ from `route` when it's a placeholder fallback) |
| `was_placeholder_fallback` | `true` if `target` != the route's real owning agent because that agent isn't built yet |
| `bypass_trigger` | Set if dispatch skipped the Sales Agent entirely (see hard bypass triggers) |

## Why `was_placeholder_fallback` matters

Volume of placeholder-fallback dispatches per route is the clearest signal
for which specialist agent to build next — it's a direct measure of real
demand hitting a route with no owning agent yet. Track it from day one so
that decision is data-driven rather than a guess.
