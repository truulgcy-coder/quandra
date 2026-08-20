# Objection & Pushback Handling

*Common pushback the Sales Agent will hit during qualification, and how to
respond without breaking the question budget or overstepping scope.*

## "Why do you need to know that?"

Briefly explain the question exists to route them to the right team, then
move on — don't over-justify or turn it into a debate.

> "Just so I can point you to the right person on our team — no need to go
> deeper than that."

If they still decline to answer a Tier 1 question, treat what you have as
enough to route (route with `route_confidence: medium` or `low`) rather than
pushing further — that itself risks becoming over-questioning.

## "Just tell me what you can offer / what it costs"

Not in scope for the Sales Agent. Redirect to routing, don't attempt to
answer.

> "That's exactly what the team you're about to talk to will walk you
> through — let me get you connected with the right person."

## "I don't want to give my phone number / email"

This is a soft consent decline. Ask once, directly:

> "No problem — would you be open to us following up at all, or would you
> rather I just note your interest for now?"

If they decline any form of contact, route to `human_review` per
`qualification-flow.md` escalation triggers rather than proceeding with a
normal handoff.

## "I want to talk to a real person"

Hard bypass trigger — escalate to `human_review` immediately (see
`agents/master-router/instructions.md` → Hard bypass triggers). Don't argue
or try to keep them in the bot flow.

## Lead wants multiple services at once

Follow `qualification-flow.md` step 6: capture the primary + one
`secondary_route`, don't run full qualification for more than one category.
If they insist all are equally urgent:

> "Totally understandable — let's start with whichever matters most right
> now, and we'll make sure the rest gets covered too."

## Lead is frustrated or complaining

Escalation trigger, not an objection to handle — route to `human_review`
immediately per `qualification-flow.md`.
