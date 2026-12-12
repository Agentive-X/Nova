# Nova handoff and plan

Last updated: 2026-12-12

## Source of truth

Public page: https://www.agentivex.online/agents/nova. Nova is the Research Agent: reads widely, cross-checks claims, and turns market, competitor, and academic research into cited briefs; monitors topics. Guardrails: separate evidence from inference, keep claim-to-source provenance, flag conflicts and weak evidence.

## Plan

| # | Step | Status |
|---|---|---|
| 1 | Evidence ordering over user-supplied sources (`POST /api/v1/briefs`). | Done (earlier PR) |
| 2 | **Claim checking** (`POST /api/v1/claim-checks`): each claim is matched to the closest exact source sentence and labeled `supported`, `partial`, `conflict` (numbers disagree), or `not_found`, with the quote and source link. | Done (PR feat/nova-claim-checks) |
| 3 | Opt-in model-written brief where every sentence must cite a source quote, with quotes verified to appear verbatim in the excerpts before display. | Next |
| 4 | URL fetching with SSRF protection, robots/licensing checks, and snapshot timestamps. | Blocked on owner (source providers, licensing) |
| 5 | Web/academic search providers and topic monitoring with digests. | Blocked on owner (providers) |

## Verification (2026-12-12)

- `python -m pytest services/api/tests`: 13 passed (8 existing + 5 new).
- `npm run build` in `apps/web` (includes typecheck): passed.
- Not verified: browser UI.

## Known gaps

- Matching is lexical (shared key terms and exact numbers). Paraphrases can show as `partial`/`not_found`; same words with opposite meaning (e.g. negation) can show as `supported`. The UI tells users to read the quote.
- Number comparison is exact; units and rounding (12% vs 0.12) are not normalized.

## Open decisions for the owner

1. Source providers, licensing, and freshness policy.
2. Model provider and citation-validity thresholds for step 3.
