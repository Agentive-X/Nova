# Nova product overview

## Status and source

This working product brief is based on the public product page reviewed on 2026-11-30. It describes intended behavior, not proof of implementation or production readiness. See https://www.agentivex.online/agents/nova.

## MVP implementation status

The current local MVP accepts a research question and up to 20 user-provided sources with excerpts. It returns each excerpt unchanged, ordered by count of distinct query terms found in the excerpt, with a source label and the user-provided HTTPS URL. The overlap count is a simple ordering aid, not a relevance or confidence score.

It also checks up to 20 claims against the same excerpts (`POST /api/v1/claim-checks`), quoting the closest source sentence and labeling each claim supported, partial, conflict (numbers disagree), or not found. Matching is lexical, not semantic. See [HANDOFF](../HANDOFF.md).

The MVP does not search the web, fetch or verify URLs, synthesize conclusions, store data, authenticate users, or use an AI/model provider. Inputs are held in browser memory and the local API process. The MVP is for local evaluation with public or synthetic material only; it is not production-ready.

## Users and outcome

Research assistant that produces market, competitor, and academic briefs by reading broadly, cross-checking evidence, and citing claims.

## Target primary workflows

- Define a research question, scope, sources, and deadline.
- Gather permitted public sources and customer-selected documents.
- Return an executive brief with claim-level references, confidence, conflicts, and follow-up questions.

## MVP workflow

1. Enter a question and one or more titles, HTTPS citation URLs, and excerpts.
2. Review exact excerpts ordered by basic query-term overlap.
3. Optionally enter claims and review each status with its quoted source sentence.
4. Use the citation links to independently consult sources.

This MVP does not provide the target workflow's research, semantic cross-checking, confidence, conflict detection, or executive conclusions.

## Guardrails and non-goals

- Separate sourced facts from inference.
- Preserve source URL, date, and relevant excerpt/provenance; flag stale or conflicting evidence.
- Restrict sources to public materials and documents explicitly supplied by the workspace.

## Acceptance conditions

- The user can review inputs, evidence, output, and uncertainty before relying on consequential results.
- Every action is authorized for the current workspace and actor; cross-tenant access is denied and tested.
- External effects are disabled by default until the product owner approves a scoped policy and human-review path.
- Failures, incomplete data, and escalation are visible; retries do not duplicate irreversible work.
- Domain evaluation uses reviewed synthetic cases and named acceptance thresholds.

## Open product decisions

- Approve source providers, licensing, freshness policy, and handling of customer-supplied documents.
- Set evidence-quality and citation-validity thresholds for each research workflow.
