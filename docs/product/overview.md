# Nova product overview

## Status and source

This working product brief is based on the public product page reviewed on 2026-11-30. It describes intended behavior, not proof of implementation or production readiness. See https://www.agentivex.online/agents/nova.

## Users and outcome

Research assistant that produces market, competitor, and academic briefs by reading broadly, cross-checking evidence, and citing claims.

## Primary workflows

- Define a research question, scope, sources, and deadline.
- Gather permitted public sources and customer-selected documents.
- Return an executive brief with claim-level references, confidence, conflicts, and follow-up questions.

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
