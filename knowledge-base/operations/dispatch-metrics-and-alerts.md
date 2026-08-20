# Dispatch Metrics & Alert Thresholds

Reference for the COO Agent. Defines what to measure from
`knowledge-base/routing/dispatch-logging.md` output and when a metric earns
a `watch` or `action_needed` flag. Thresholds here are starting points —
update them as real volume gives better baselines, and note in the COO
Agent's report when a threshold itself looks wrong for current volume.

## Core metrics

| Metric | How to compute | `watch` | `action_needed` |
|---|---|---|---|
| Placeholder-fallback rate per route | `was_placeholder_fallback` count / total dispatches, per route | any route above 15% of total weekly volume | any route above 30%, or sustained 3+ weeks above 15% |
| Sales Agent avg. questions asked | mean `questions_asked` across handoffs | average > 4 (near the 5 cap) | average > 4.5, or any week where >20% of handoffs hit the full 5 |
| `human_review` escalation rate | escalated handoffs / total handoffs | > 20% of total volume | > 35%, or any single `escalation.trigger` type is >50% of all escalations |
| `declined_consent` rate | count of that trigger / total handoffs | > 5% | > 10%, or a week-over-week doubling |
| `complaint` trigger volume | raw count, trend | any nonzero sustained trend up | any single week with 3x the prior 4-week average |
| Business Growth Agent escalation rate | escalations / total business_growth handoffs received | > 20% | > 35% |
| Bypass-trigger volume | `bypass_trigger` count, by trigger type | trend up on any single trigger type | `agent_failure` bypasses at all (should be rare — flag every occurrence) |

## Why these specific metrics

- **Placeholder-fallback rate** is the primary build-order signal — see
  `knowledge-base/routing/dispatch-logging.md`. Report this every period
  regardless of flag status, not just when it crosses a threshold.
- **Questions-asked average** close to the cap suggests the qualification
  flow needs tightening (either the flow itself, or the discovery-questions
  bank isn't sharp enough) — before leads start feeling interrogated.
- **Escalation rate composition** (which trigger dominates) tells you
  whether the issue is upstream (bad-fit leads reaching Quandra at all),
  mid-flow (agent instructions not handling a case well), or a real
  compliance signal that needs immediate human attention — `complaint`,
  `legal_or_fraud_concern`, and `distress_signal` spikes always warrant a
  human look even below the numeric threshold.
- **`agent_failure` bypasses** should be at or near zero in normal
  operation — any nonzero count in a period is worth a line in the report
  even if volume is otherwise fine.

## What NOT to flag

- Normal week-to-week noise in low-volume metrics (don't compute a "trend"
  off of single-digit counts without saying so).
- A single instance of any trigger, on its own, in an otherwise low-volume
  period — that's signal only in aggregate or in a spike.
