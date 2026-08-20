# Quandra OS

Quandra OS is the multi-agent operating system that runs Quandra's client-facing
operations. Quandra serves two overlapping audiences:

- **Beauty professionals** (salon owners, independent stylists, booth renters, etc.)
- **General clients** seeking one of four outcomes: **credit restoration**,
  **funding**, **business growth**, or **life insurance**

Quandra OS is built as a set of narrowly-scoped agents that hand off to one
another through a well-defined contract, rather than one monolithic agent
trying to do everything. This repo is the source of truth for every agent's
instructions, the shared knowledge base they draw from, and the test
scenarios used to validate their behavior before they go live.

## What exists today

### Lead-routed agents (handle live contacts, via the Master Router)

| Agent | Status | Folder |
|---|---|---|
| Master Routing Agent | **Active** | [`agents/master-router/`](agents/master-router) |
| Sales Agent | **Active** | [`agents/sales-agent/`](agents/sales-agent) |
| Business Growth Agent | **Active** | [`agents/business-growth-agent/`](agents/business-growth-agent) |
| Credit Agent | Not built — placeholder | [`agents/_placeholders/credit-agent/`](agents/_placeholders/credit-agent) |
| Funding Agent | Not built — placeholder | [`agents/_placeholders/funding-agent/`](agents/_placeholders/funding-agent) |
| Insurance Agent | Not built — placeholder | [`agents/_placeholders/insurance-agent/`](agents/_placeholders/insurance-agent) |
| Existing Client Support Agent | Not built — placeholder | [`agents/_placeholders/existing-client-support-agent/`](agents/_placeholders/existing-client-support-agent) |

Until the remaining specialist agents are built, the Master Router sends
their traffic to a human-staffed holding queue (routed as `human_review`,
tagged with the intended destination) so no lead is ever dropped on the
floor. See [`routing/routing-targets.yaml`](routing/routing-targets.yaml)
for the canonical list of routing destinations and their build status.

### Internal agents (task-triggered, never lead-routed)

| Agent | Status | Folder |
|---|---|---|
| COO Agent | **Active** | [`agents/internal/coo-agent/`](agents/internal/coo-agent) |
| Research Agent | **Active** | [`agents/internal/research-agent/`](agents/internal/research-agent) |
| Content Repurposing Agent | **Active** | [`agents/internal/content-repurposing-agent/`](agents/internal/content-repurposing-agent) |

These don't appear in `routing/routing-targets.yaml` and the Master Router
never dispatches a lead to them — they run on a schedule or on-demand for
internal operations, research, and content work. See
[`agents/internal/README.md`](agents/internal/README.md) for how they
differ from the lead-routed agents above.

## How the lead-routed agents fit together

```
                 ┌─────────────────────┐
  inbound lead → │  Master Routing      │
  or contact     │  Agent               │
                 └──────────┬───────────┘
                             │ new / unclassified contact
                             ▼
                 ┌─────────────────────┐
                 │  Sales Agent          │
                 │  - ID end goal        │
                 │  - light qualify      │
                 │  - collect CRM fields │
                 │  - decide route       │
                 └──────────┬───────────┘
                             │ structured handoff (routing/handoff-schema.yaml)
                             ▼
                 ┌─────────────────────┐
                 │  Master Routing      │
                 │  Agent (dispatch)     │
                 └──────────┬───────────┘
                             │
        ┌───────┬───────┬───┴───┬────────────────┬───────────────┐
        ▼       ▼       ▼       ▼                ▼               ▼
     Credit  Funding  Business Insurance   Existing Client   Human Review
     (stub)  (stub)   Growth    (stub)       Support (stub)   (live, staffed)
                      (live)
```

The Master Router is the only agent that talks to every other lead-routed
agent. The Sales Agent never routes directly to a specialist — it always
hands its decision back to the Master Router, which is the single place
routing logic is enforced and logged. The Business Growth Agent is the
first specialist to go live: it receives the handoff, deepens discovery
within its own tight question budget, and hands off to a human strategist
(or escalates) — it never routes to another specialist itself.

## Internal agents (separate flow, no lead involved)

```
        human operator / schedule
                │
                ▼
   ┌─────────────────────────────┐        reads dispatch/CRM
   │  COO Agent                    │◄──── aggregate signal
   │  ops oversight, flags issues  │
   └───────────────┬───────────────┘
                    │ may request research
                    ▼
   ┌─────────────────────────────┐
   │  Research Agent                │
   │  market/competitive research   │
   └─────────────────────────────┘

   ┌─────────────────────────────┐
   │  Content Repurposing Agent     │◄──── knowledge-base/ +
   │  drafts marketing/FAQ/training │      anonymized summaries
   └───────────────┬───────────────┘
                    │ draft only
                    ▼
              human review → publish
```

These three never sit in the lead-routing path above and are never dispatch
targets in `routing/routing-targets.yaml`. See
[`agents/internal/README.md`](agents/internal/README.md).

## Repo layout

```
agents/                     Agent instructions (the "who" and "how")
  master-router/             Entry point + dispatcher, always active
  sales-agent/                Lead qualification + routing, always active
  business-growth-agent/      First live specialist: post-handoff scoping for business_growth
  internal/                    Task-triggered agents, never lead-routed (see internal/README.md)
    coo-agent/                   Ops oversight — reads aggregate dispatch/CRM signal
    research-agent/              Market/competitive research, on-demand
    content-repurposing-agent/   Drafts marketing/FAQ/training content from kb + anonymized data
  _placeholders/               One folder per not-yet-built specialist agent,
                                  each just a stub explaining current handling

knowledge-base/              Shared reference material agents draw from
  company/                     What Quandra is, who it serves, compliance rules
  services/                    One reference doc per service line
  sales/                       Discovery questions, objection handling, glossary
  routing/                     Human-readable mirror of routing/routing-targets.yaml
  operations/                  Metrics/thresholds the COO Agent evaluates against
  research/                    Sourcing standards for the Research Agent
  content/                     Brand voice + format guidelines for the Content Repurposing Agent

routing/                     Machine-readable contracts, single source of truth
  routing-targets.yaml         The 6 canonical routing destinations (lead-routed agents only)
  handoff-schema.yaml          The object Sales Agent → Master Router → downstream

tests/                       Testing environment for agent behavior, three tracks
  scenarios/                   Routing scenarios (Sales Agent)
  scenarios/specialists/       Post-handoff scenarios, one subfolder per specialist agent
  scenarios/internal/          Task scenarios, one subfolder per internal agent
  schema/                      Scenario file format definitions, one per track
  validate_scenarios.py            Structural validator — routing track
  validate_specialist_scenarios.py Structural validator — specialist track
  validate_internal_scenarios.py   Structural validator — internal track
  README.md                    How to run structural + behavioral evals, all tracks
```

## Design principles

1. **One source of truth for routing.** Both agents and every test scenario
   reference `routing/routing-targets.yaml` instead of hardcoding the list of
   destinations. Add a category once, everywhere picks it up.
2. **Minimal viable qualification.** The Sales Agent has a hard question
   budget (see `agents/sales-agent/qualification-flow.md`) so leads are
   routed quickly instead of interrogated.
3. **Human Review is always reachable.** Every agent can escalate to
   `human_review` directly — it is never blocked behind another agent.
4. **Placeholders are real routes, not dead ends.** Until a specialist agent
   is built, its route still resolves to a staffed queue with full context
   attached, so build order never blocks lead flow.
5. **Structure now, expand later.** Each pass builds a deliberately small
   slice — the next agent slots in without rework because the contracts
   (routing targets, handoff schema, test schemas) were designed to be
   extended, not rewritten.
6. **Lead-routed and internal agents are architecturally separate.** An
   internal agent (COO, Research, Content Repurposing) is never a dispatch
   target and never touches live lead PII beyond aggregate/anonymized data
   — see `agents/internal/README.md`. This isn't a naming convention, it's
   enforced by keeping them out of `routing/routing-targets.yaml` entirely
   and giving them a distinct test format that structurally rejects
   PII-shaped input.
7. **Every agent's test track matches how it's actually invoked.** A
   routing decision, a post-handoff conversation, and a standalone task are
   different shapes of "correct," so each gets its own scenario schema and
   validator rather than forcing everything into one format.
