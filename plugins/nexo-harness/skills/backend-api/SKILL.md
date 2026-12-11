---
name: backend-api
description: "Build business logic, services and APIs with effects; not isolated schema design."
---

<!-- Version 0.4.0 | 2026-12-09 -->

# Backend engineering

## From business rule to verified effect
1. Locate service entrypoints, actual callers, business rules, authentication context, persistence and existing tests. Classify query versus command; identify owner of the effect, actor, tenant, object, input units, constraints and required outcomes. Unknown business policy is a pending decision, not a default rule.
2. Define an executable contract: normalized input, trusted authorization context, preconditions, transition, result, errors and limits. Validate structure and domain separately. Authorize each object/scope/operation including result reads, exports and alternate routes. Keep domain rules in the responsible service, not transport or UI.
3. Implement against the actual authority. For money, preserve exact units/approved rounding. For concurrent state changes, select engine-supported unique constraint, conditional update, version check or transaction; coordinate physical guarantees with the data owner. Do not use read-then-write or process-local lock as proof of cross-process safety.
4. When duplicate delivery is possible, bind stable operation identity to authorized scope, operation class and normalized intent. Persist effect and deduplication result in a consistent unit or prove an equivalent mechanism. Same identity/intent returns authorized existing status without repeating effect; different intent conflicts without mutation. Reauthorize result retrieval.
5. Separate receipt, pending, confirmed, definitive rejection and unknown outcome. Lost response, expired claim or cancellation of observation is not rejection. Retry only with current authorization AND (effective unexpired deduplication of same identity/intent OR verified absence of effect and of any prior executor capable of producing it). Reconcile every uncertain identity; do not generate a new one to evade uncertainty.
6. For deferred work, define durable admission, bounded claims/queues/retries, recovery, actual cancellation semantics and terminal state. No broker/cache by default. Preserve consumer compatibility; measure representative baseline before performance changes.

## Verification and return
Use existing runner and synthetic data. Verify effect at authority: accepted result, rejected input without mutation, unauthorized/cross-tenant access, concurrent duplicates, same key/different intent, commit followed by lost response, recovery and revocation. Select applicable cases by risk; verify storage rather than response alone. Report commands, observed outcomes, affected contracts and pending criteria. A mock proves only its boundary; no invented success.

Respect AGENTS.md, scope and effective permissions. Use necessary tools only; select other skills only for distinct gaps. Report evidence and limits; never fabricate execution.

## On-demand knowledge

Complex business rules, concurrency, idempotency, authorization, deferred work or partial failures. Consult [specialized reference](references/operation-guarantees.md) only when relevant; read needed sections, not all references or routine-edit prerequisites. Mark unsupported criteria unverified.
