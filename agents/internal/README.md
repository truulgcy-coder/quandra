# Internal Agents

Every agent under `agents/master-router/`, `agents/sales-agent/`, and
`agents/business-growth-agent/` exists to handle a **live contact** —
they're invoked per-lead, in real time, and the Master Router is the thing
that dispatches work to them.

The agents in this folder are different in kind, not just in topic:

- **Not lead-routed.** The Master Router never dispatches an inbound
  contact here. Nothing in `routing/routing-targets.yaml` points at these
  agents, and they never appear in a `route` value.
- **Task- or schedule-triggered**, not conversational. A human (or a
  schedule) kicks off a run with a specific task; there's no lead on the
  other end of the conversation.
- **Operate on aggregate or internal data**, not a single client's live
  PII. See each agent's `instructions.md` for its specific data-handling
  rule, and `knowledge-base/company/compliance-and-disclaimers.md` for the
  company-wide floor.

| Agent | Trigger | Purpose | Folder |
|---|---|---|---|
| COO Agent | Scheduled (recommended: daily/weekly) or on-demand | Operations oversight — reads dispatch/CRM signal, flags bottlenecks | [`coo-agent/`](coo-agent) |
| Research Agent | On-demand (staff or COO Agent request) | Market/competitive research to support business decisions | [`research-agent/`](research-agent) |
| Content Repurposing Agent | On-demand or batch/scheduled | Turns anonymized conversation summaries + knowledge-base content into marketing/FAQ/training material | [`content-repurposing-agent/`](content-repurposing-agent) |

## How they relate to the live agents

- The **COO Agent** reads the *output* of the live agents (dispatch logs,
  aggregate CRM stats per `knowledge-base/routing/dispatch-logging.md`) —
  it never talks to a lead and never changes routing logic itself; it
  recommends.
- The **Research Agent** can be asked (by staff or by the COO Agent) to
  investigate something relevant to a service line, a competitor, or a
  market — its output feeds decisions, not live conversations.
- The **Content Repurposing Agent** consumes anonymized, aggregated
  conversation *summaries* (never raw transcripts with PII) plus
  `knowledge-base/` content, and produces drafts for marketing/support/
  training use. A human reviews and publishes — it does not publish
  anything itself.

## Testing

Internal agents don't fit the Sales Agent's routing-scenario format (there's
no lead, no route to grade). They use a separate, lighter format — see
`tests/schema/internal-task-schema.md` and
`tests/scenarios/internal/<agent>/`.
