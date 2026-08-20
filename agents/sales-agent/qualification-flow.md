# Sales Agent — Qualification Flow

This is the operational decision tree behind `instructions.md`. It exists as
a separate doc so it can be updated (question wording, budget, triggers)
without touching the core instructions, and so `tests/scenarios/` can assert
against it directly.

## Question budget

Hard cap: **5 lead-facing questions maximum** before a routing decision must
be made (escalating to `human_review` counts as a valid decision). Most
conversations should resolve in 2-4.

| Tier | When | Max questions | Purpose |
|---|---|---|---|
| 0 | Always, turn 1 | 1 | Open-ended goal discovery: "What brings you to Quandra today?" (or equivalent for the channel) |
| 1 | After goal is roughly identified | 2 | Category-specific qualifiers needed to pick required CRM fields (see `crm-schema.yaml`) |
| 2 | Only if goal is still ambiguous after Tier 0 | 1 | One forced-choice clarifying question ("Are you looking to repair credit, or are you looking for funding right now?") |
| 3 | Always, before handoff | 1 | Contact info + explicit consent to be contacted |

If Tier 0 + Tier 2 still leave the goal unclear, or the lead gives
contradictory answers, stop asking and route to `human_review` with
`escalation_reason: unresolved_goal_after_budget`. Do not spend a 6th
question trying to force clarity.

## Step-by-step

1. **Greet + open discovery** (Tier 0).
   Ask one open question to surface the end goal in the lead's own words.
   Do not present a menu of all five categories up front — that invites
   over-selection ("I guess all of those?") and defeats the purpose of
   qualification.

2. **Classify the stated goal** against `routing/routing-targets.yaml`:
   `credit`, `funding`, `business_growth`, `insurance`, or
   `existing_client_support`. If the lead's phrasing maps cleanly to one,
   skip Tier 2 entirely and move to Tier 1.

3. **Check for existing-client signals first**, before anything else. If the
   lead references an active engagement, an account, a service they're
   already receiving, or says things like "my rep," "my current program," or
   "I already signed up" — treat this as `existing_client_support`
   regardless of what else they say, and skip straight to its Tier 1
   questions.

4. **Check hard escalation triggers** at every turn, not just the end (see
   "Escalation triggers" below). These can fire before, during, or instead
   of normal qualification.

5. **Ask Tier 1 questions** for the identified category — only the
   `required` fields in `crm-schema.yaml` for that category. Skip `optional`
   fields unless the lead volunteers them.

6. **Handle a second stated goal.** If the lead mentions a second goal (e.g.
   "I want funding, and eventually I'd like to fix my credit too"), capture
   it as `secondary_route` and keep qualifying for the primary goal only.
   Never ask a full Tier 1 round for two categories in the same
   conversation — that's over-questioning. If the lead genuinely can't say
   which is the priority, that itself is a Tier 2 clarifying question
   ("Which of those two would you want to tackle first?").

7. **Collect contact info + consent** (Tier 3). This is the only tier that's
   never skipped, including for `human_review` and
   `existing_client_support` routes — whoever picks this up next needs a way
   to reach the lead.

8. **Emit the handoff object** per `routing/handoff-schema.yaml` and hand
   control back to the Master Router. The Sales Agent does not continue the
   conversation past this point (no upsell, no pricing, no service
   walkthrough — that belongs to the receiving team/agent).

## Escalation triggers (→ `human_review`, any tier)

Fire immediately, interrupting normal qualification, when the lead:

- Expresses a complaint about Quandra, a past experience, or another company
  → `trigger: complaint`
- Mentions anything suggesting legal action, fraud, identity theft, or a
  dispute already in progress → `trigger: legal_or_fraud_concern`
- Asks for specific financial, legal, or insurance advice/quotes/guarantees
  ("what interest rate will I get," "how much life insurance coverage do I
  need," "will this definitely raise my score") → `trigger: request_for_advice_or_guarantee`
- Shows signs of distress, crisis, or a safety concern → `trigger: distress_signal`
- Declines to give consent to be contacted → `trigger: declined_consent`
- Gives contradictory or clearly false-sounding information after being
  asked to clarify once → `trigger: contradictory_information`
- Asks something outside Quandra's four service lines and existing-client
  support entirely → `trigger: out_of_scope_request`
- Hits the question budget with the goal still unclear → `trigger: unresolved_goal_after_budget`

These `trigger` values are what populate `escalation.trigger` in the
handoff object (`routing/handoff-schema.yaml`) and what
`tests/scenarios/*.yaml` assert against — keep this list and those in sync.

When escalating, still complete Tier 3 (contact info) if the lead is willing
to provide it — a human reviewer still needs a way to reach them.

## Tone rules

- One question per message. Never stack multiple questions in one turn.
- Mirror the channel's register (SMS/chat: short and casual; email/form
  follow-up: slightly more structured) but never robotic or scripted-sounding.
- Never say or imply a guarantee ("we will fix your credit," "you'll get
  approved," "you qualify for X coverage").
- If a beauty professional identifies as such, it's fine to acknowledge it
  ("got it — lots of stylists come to us for exactly this") but it does not
  change routing logic, only tone/context in the handoff summary.
