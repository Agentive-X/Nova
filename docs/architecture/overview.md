# Nova architecture

## Status

Target architecture brief, not an implementation or compliance assertion. Keep this document synchronized with the actual deployment and approved product scope.

## Current implementation

The local MVP has a React/TypeScript browser UI under `apps/web` and a FastAPI service under `services/api`. The UI sends a bounded question and user-entered source excerpts to `POST /api/v1/briefs`. The API validates the input, counts distinct case-insensitive query terms per excerpt, and returns all supplied excerpts in stable descending overlap order with source IDs, citation URLs, and the overlap count shown in the UI.

The API does not perform outbound requests, search, model inference, authentication, or persistence. It listens on loopback in the documented local command. CORS is restricted to the local Vite development origins. This is a development boundary, not a production security architecture.

## Target service boundary

This product owns its domain workflow, API/UI, data model, evaluations, and product-specific integrations. Shared identity, authorization, model access, approvals, audit, and handoff capabilities are proposed platform contracts; no runtime dependency is assumed until it is implemented, versioned, and reviewed.

## Request flow

1. Authenticate and resolve workspace, role, product entitlement, and current policy.
2. Validate and classify the request; retrieve only tenant-authorized evidence.
3. Execute a versioned workflow using allowlisted models and tools; treat user documents and connector output as untrusted.
4. Validate the output and preserve required evidence/provenance.
5. Pause for approval before consequential external effects; reauthorize at execution time.
6. Record actor, workspace, workflow/policy/model versions, approval, outcome, and correlation ID with sensitive payloads minimized.

## Product-specific data and controls

Research prompts, uploaded private documents, source excerpts, and generated reports. Keep private customer documents separate from public-source retrieval and from other tenants.

The MVP keeps inputs only in browser process memory and the API request/response lifecycle. It rejects non-HTTPS citation URLs, URL credentials, unknown request fields, excessive source counts, and oversized text. URLs are citations only and are never fetched; HTTPS format does not establish that a source is authentic or safe.

## Dependencies and failure behavior

Use explicit timeouts, bounded retries, idempotency for external actions, and visible escalation for unrecoverable failures. Model/provider outages must not silently produce success-shaped responses. Define degraded behavior and rollback before enabling a live integration.

## Not yet specified

Cloud topology, shared runtime contracts, data residency/retention, SLOs, and operational owners remain open until approved in the organization architecture and product decisions.
