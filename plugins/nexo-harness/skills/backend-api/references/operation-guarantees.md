# Nexo Backend Intelligence — operation guarantees
Version 0.2.0 | 2026-12-09

Select only affected guarantees. Do not impose HTTP, ORM, microservices or broker. No production data for behavior verification.

## Composition and business logic
Identify command/query, actor, scope, authority, consumers, consistency unit and invariants. Keep domain rules in responsible service, not scattered across UI/adapters. Model precondition, transition, effect and rejection. Use exact precision for money, units and approved temporal rules. Separate facts from pending policies; never invent taxes, rounding, discounts or limits.
Queries must not mutate business state. Commands confirm only when authority contract holds. Preserve semantic result across transports.

## API Intelligence
Define input/output/errors, IDs, units, limits and compatibility. HTTP: verify semantics/version; async acceptance is not business confirmation. IPC/Tauri, CLI or local calls: typed contract and equivalent authorization, without pretending HTTP. Validate structure and business separately. Derive actor/scope from trusted context, not client-supplied fields. Check old/new consumers. Do not expose internals, secrets or existence of others' resources.

## Transaction Intelligence
Check constraints, state and effect in one consistent unit. Prior reads, in-memory locks or ORM do not guarantee cross-process invariants. Choose unique constraint, conditional operation, expected version, lock or transaction by actual engine. Define concurrency, rollback, durability and observable effect; coordinate physical guarantees with Prisma. Across authorities, never assume distributed atomicity; separate steps and business compensation.

### Identity and uncertain outcome
Stable semantic identity = authorized scope + operation class + idempotency ID. Compare normalized intent (fields, units, currency, meaningful defaults). Same identity/intent: return authorized state/result without repeating effect. Same identity, different intent: conflict without mutation. Transport version does not create a new deduplication namespace. Reauthorize even cached results. Define record retention; no deduplication promise after expiry.
Distinguish receipt, pending, confirmed, definitive rejection and unknown outcome. Timeout or cancelled observation does not prove absence of effect. Retain all uncertain identities; reconcile at authority. Retry only with current authorization AND (verified absence of effect and of any prior executor capable of producing it OR effective, unexpired deduplication of same identity/intent). Never replace identity to evade reconciliation.

## Security Engineering
Authorize object, actor, tenant and operation at actual authority, including result queries, exports and alternate routes. Use existing controls, parameterized queries, input validation, limits and safe errors. No unvalidated claims or reliance on UI filters. No custom cryptography. Exclude private data from logs, fixtures and correlations. Test allowed, denied, cross-tenant and revoked access.

## Performance, Async and Reliability
Measure latency/resources on representative scenario before changing queries, indexes, cache or concurrency. Stable pagination/order when contractual. Derived cache is not authority. Deferred work: admission, identity, durable state, claim/expired claim, recovery, limits, cancellation and terminal outcome. Prior worker may remain active; no effect reassignment without effective protection. No exactly-once promise. Avoid multiplicative retries; bound backoff, timeout and resources. Optional dependency down: explicit degraded result. Startup requires actual readiness; health 200 does not prove integrity. After abrupt stop, recover pending work before issuing new effects.

## Oracles and delivery
Risk-based cases: rejection without mutation; concurrent same key; same key/different content; lost response after commit; two uncertain operations; revocation before result recovery; dependency failure; restart/recovery; saturation. Verify effect at authority, not response code alone. Record contract, version, environment, evidence, changes and NOT_RUN criteria. Reviewer who fixes requires separate verification.
