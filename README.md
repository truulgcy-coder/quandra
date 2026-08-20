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

| Agent | Status | Folder |
|---|---|---|
| Master Routing Agent | **Active** | [`agents/master-router/`](agents/master-router) |
| Sales Agent | **Active** | [`agents/sales-agent/`](agents/sales-agent) |
| Credit Agent | Not built — placeholder | [`agents/_placeholders/credit-agent/`](agents/_placeholders/credit-agent) |
| Funding Agent | Not built — placeholder | [`agents/_placeholders/funding-agent/`](agents/_placeholders/funding-agent) |
| Business Growth Agent | Not built — placeholder | [`agents/_placeholders/business-growth-agent/`](agents/_placeholders/business-growth-agent) |
| Insurance Agent | Not built — placeholder | [`agents/_placeholders/insurance-agent/`](agents/_placeholders/insurance-agent) |
| Existing Client Support Agent | Not built — placeholder | [`agents/_placeholders/existing-client-support-agent/`](agents/_placeholders/existing-client-support-agent) |

Until the specialist agents are built, the Master Router sends their traffic
to a human-staffed holding queue (routed as `human_review`, tagged with the
intended destination) so no lead is ever dropped on the floor. See
[`routing/routing-targets.yaml`](routing/routing-targets.yaml) for the
canonical list of routing destinations and their build status.

## How the two live agents fit together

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
     Credit  Funding  Biz    Insurance     Existing Client   Human Review
     (stub)  (stub)  Growth   (stub)         Support (stub)   (live, staffed)
                     (stub)
```

The Master Router is the only agent that talks to every other agent. The
Sales Agent never routes directly to a specialist — it always hands its
decision back to the Master Router, which is the single place routing logic
is enforced and logged.

## Repo layout

```
agents/                     Agent instructions (the "who" and "how")
  master-router/             Entry point + dispatcher, always active
  sales-agent/                Lead qualification + routing, always active
  _placeholders/               One folder per not-yet-built specialist agent,
                                  each just a stub explaining current handling

knowledge-base/              Shared reference material agents draw from
  company/                     What Quandra is, who it serves, compliance rules
  services/                    One reference doc per service line
  sales/                       Discovery questions, objection handling, glossary
  routing/                     Human-readable mirror of routing/routing-targets.yaml

routing/                     Machine-readable contracts, single source of truth
  routing-targets.yaml         The 6 canonical routing destinations
  handoff-schema.yaml          The object Sales Agent → Master Router → downstream

tests/                       Testing environment for agent behavior
  scenarios/                   One YAML file per test conversation/persona
  schema/                      Scenario file format definition
  validate_scenarios.py        Automated structural validator (no LLM needed)
  README.md                    How to run structural + conversational evals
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
5. **Structure now, expand later.** Only the Master Router and Sales Agent
   are implemented in this pass, on purpose — everything else here exists so
   the next agent slots in without rework.
