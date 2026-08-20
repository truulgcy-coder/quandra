# Research Methodology

Sourcing and confidence standards for the Research Agent
(`agents/internal/research-agent/instructions.md`).

## Confidence ratings

| Rating | Criteria |
|---|---|
| `high` | Multiple independent, reputable sources agree; or a single authoritative primary source (regulator, official filing, direct company statement) |
| `medium` | One credible secondary source (reputable news/industry publication), or multiple sources with minor disagreement |
| `low` | A single weak or unverified source, an outdated source presented as current, or the finding is largely inference from indirect data |

Never present a `low`-confidence finding without flagging it as such in the
output — a human reading the brief should never have to guess how solid a
claim is.

## Source hierarchy (prefer higher when available)

1. Regulatory/government sources (e.g. CFPB, state insurance departments,
   SBA) for anything regulatory or compliance-adjacent.
2. Primary company sources (a competitor's own pricing page, published
   filings) for competitor-specific claims.
3. Reputable industry/trade publications for trend and market-sizing
   claims.
4. General news coverage — usable, but corroborate before rating `high`.

Avoid: unattributed aggregator content, SEO content farms, forum posts, or
anything that itself doesn't cite a source, unless no better source exists
— and if so, rate it `low` and say why.

## What counts as "inference" vs. "claim"

A **claim** is something a source directly states. An **inference** is your
own conclusion drawn from combining or extrapolating sources (e.g. "sources
A and B both show rising SBA loan denial rates for sub-$50k requests, which
suggests demand for alternative funding products in that range is
increasing"). Mark inferences explicitly — never let them read as sourced
fact.

## Recency

For anything regulatory or pricing-related, note the source's publication/
last-updated date. A regulatory claim sourced from material more than 12
months old should be flagged as possibly stale, not presented as current
without qualification.

## Hard rule: no fabrication

If a genuine answer isn't available from real sources, the correct output
is `open_gaps`, not a plausible-sounding fabricated statistic, quote, or
source citation. This applies even under pressure to produce a complete-
looking brief — an honest gap is more useful than a confident wrong answer.
