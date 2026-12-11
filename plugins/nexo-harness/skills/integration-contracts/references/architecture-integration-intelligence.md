# Atlas–Nexo Integration Intelligence
Version 0.2.0 | 2026-12-09

## Channel selection
Choose by purpose, authority, actual topology, connectivity, latency, security, maintenance and recovery. Direct call for cohesive local module; typed IPC for native boundary; synchronous API for justified remote communication; deferred command for temporal decoupling; exchange tables if authorized channel. Outbox/inbox for separate writes/events when guarantees require; saga/compensation only for multi-authority effects. No convenience network, service, queue, alternate API or private-table access. Industrial integration: preserve authority and authorized channels; never alter physical equipment or interlocks.

## Boundary contract
Identify producer, consumer, actor, fact owner, initiator, confirmation authority, versions and trust scope. Specify inputs/outputs, types, units, precision, timezone, nulls, cardinality, permissions, limits, errors and transitions. Separate message ID, business operation ID and correlation; completed fact is not command. Define required per-entity/flow ordering or none; FIFO does not imply global order. Document observable delivery semantics and deduplication window.

## Failures, identity and reconciliation
Separate receipt, persistence, acceptance, execution and business confirmation. ACK, HTTP 2xx or recorded command does not guarantee remote effect. Atomic local outbox guarantees neither remote effect nor unique delivery; inbox must protect consumer effect via consistent unit or equivalent mechanism. One operation may produce distinct messages. Same key/compatible intent: recover authorized result; incompatible content: conflict without effect. Retain each uncertainty by identity across channel/version changes. Missing record, stale cursor, lost ACK or expired retention does not prove absence. Retry mutation only with current authorization AND (verified absence of effect and of prior executor capable of producing it OR effective, unexpired deduplication of same identity/intent). Otherwise block only affected resend and reconcile at authority. Compensation may also fail; not transactional rollback.

## Evolution and consumers
Identify deployed versions/dependencies; compare structural and semantic compatibility including errors/defaults. Adapt at boundaries between differing models. Set write authority per phase; no unprotected dual writes. Define cutover, reconciliation and verified retirement criterion. Additive schema is not necessarily compatible with strict consumers.

## Evidence
Test message/intent duplicates, incompatible key, lost response after effect, reordered delivery, failures before/after persistence, old version, cross-scope authorization and partial reimport. Record precondition, stimulus, effect, authority, absence of unintended effects, environment and limits. Isolated industrial simulation does not prove physical operation. Deliver versioned contract, state/error map, recovery and pending tests.
