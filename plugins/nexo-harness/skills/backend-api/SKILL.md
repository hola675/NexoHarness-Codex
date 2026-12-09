---
name: backend-api
description: "Build business logic, services and APIs with effects; not isolated schema design."
---

<!-- Version 0.3.0 | 2026-12-09 -->

# Backend engineering

- Define operation, authority, actor, rules and invariants; input/output/error contract, object- and scope-level authorization, validation and limits.
- Model transactions, concurrency, idempotency and durable identity. Lost response does not prove absence of effect.
- Distinguish confirmed, rejected and uncertain outcomes; reconcile and recover. Never retry a mutation without the required guarantee.
- Async work: define queues, retries, cancellation, observability and partial failures.
- Preserve consumer compatibility; test positive, negative, concurrent and boundary-failure cases with synthetic data.
- Measure performance against a baseline.

Respect AGENTS.md, scope and effective permissions. Use necessary tools only; select other skills only for distinct gaps. Report evidence and limits; never fabricate execution.

## On-demand knowledge

Complex business rules, concurrency, idempotency, authorization, deferred work or partial failures. Consult [specialized reference](references/operation-guarantees.md) only when relevant; read needed sections, not all references or routine-edit prerequisites. Mark unsupported criteria unverified.
