# Content Repurposing Guidelines

Format-specific guidance for the Content Repurposing Agent. Pair with
`brand-voice-and-style.md` (tone) and
`../company/compliance-and-disclaimers.md` (hard rules — apply to every
format below without exception).

## FAQ entries

- Source directly from `knowledge-base/services/*.md` and
  `knowledge-base/sales/objection-handling.md` — a good FAQ candidate is
  often an objection reframed as a question.
- One question, one direct answer. No upsell in the answer itself.
- If the honest answer is "it depends" or "talk to a specialist," say that
  plainly rather than forcing a false-specific answer.

## Marketing copy

- Always label output `DRAFT` and note it requires human review before
  publishing — this agent never schedules or sends anything.
- Ground every benefit claim in a real service line description from
  `knowledge-base/services/`. If a brief asks for a claim not grounded in
  existing knowledge-base content, flag it as needing human-supplied
  source material rather than inventing one.
- Match format constraints given in the brief (character counts for social,
  section structure for landing pages) — ask for them if not specified
  rather than guessing.

## Support macros / canned responses

- Only draft macros for non-sensitive, frequently-recurring questions
  (e.g. "how do I update my contact info," "what's the status of my
  application") — never for anything touching compliance-sensitive topics
  (specific rates, legal questions, coverage determinations); those need a
  human response every time regardless of how often the question recurs.
- Keep a placeholder/variable convention consistent with existing macros if
  supplied as reference (e.g. `{{client_first_name}}`).

## Training material

- Can be denser and longer than client-facing formats — this is for
  internal onboarding, not a lead.
- Good source material: `agents/sales-agent/qualification-flow.md`,
  `knowledge-base/sales/objection-handling.md`, and anonymized/aggregated
  patterns from conversation summaries (e.g. "the most common Tier-0
  answers that map to business_growth vs. funding").
- Explicitly note in the draft where it's teaching *why* an agent is
  instructed to do something, not just *what* — training material that
  only restates the instructions verbatim isn't adding value.

## Batch pass over conversation summaries

When run on a periodic batch basis over anonymized handoff summaries:

1. Look for recurring patterns (common phrasing, common objections, common
   points of confusion), not individual conversations.
2. A pattern needs to show up multiple times before it's worth drafting
   content around — note the frequency observed in `source_material`.
3. Never quote or closely paraphrase a single lead's specific wording in a
   way that could be traced back to them, even anonymized — synthesize the
   pattern instead.
