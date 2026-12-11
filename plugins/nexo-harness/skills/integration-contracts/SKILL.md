---
name: integration-contracts
description: "Define API, IPC, messaging, file and system boundaries across distinct authorities."
---

<!-- Version 0.4.0 | 2026-12-09 -->

# Integration contracts

## Construct and verify a boundary
1. Inspect actual producer/consumer versions, deployment, authorized channels, trust boundaries and data/effect owners. Trace one representative operation end to end. Choose direct call, typed IPC, synchronous API, deferred message or file/table exchange by actual needs; no extra service or broker without a demonstrated gap.
2. Specify producer, consumer, operation, authority, actor/scope, schema, types, units, precision, timezone, nullability, limits, errors, ordering and compatibility. Separate semantic operation identity, message identity and correlation. Define mappings explicitly and reject invalid input rather than silently discard data.
3. Define receipt, persistence, acceptance, execution and confirmation separately. Establish retry/deduplication scope and retention. If writes span authorities, use consistent local record/outbox/inbox or equivalent only as needed; local commit does not prove remote effect. Compensation is a separate authorized operation and may fail.
4. Implement or specify adapters and contract checks for both sides. Same operation/intent must not repeat effect; conflicting intent rejects without mutation. Retry only with current authorization AND (effective unexpired same-identity/intent deduplication OR verified absence of effect and of any prior executor capable of producing it). Retain each uncertain identity across versions/channels. If guarantee unavailable, block affected repeat, reconcile at authority and continue unrelated authorized work.
5. For evolution, check actual old/new consumers including strict parsing, defaults and error semantics. Set write authority per phase; define coexistence, cutover, reconciliation and retirement evidence. No unprotected dual writes or unauthorized access to private tables/equipment.

## Verification and return
Use actual existing endpoints, IPC harness, contract fixtures or isolated simulators as available. Test compatible/incompatible versions, invalid mappings, cross-scope access, repeated/reordered messages, lost response after effect and partial failures. Distinguish isolated simulation from real provider or physical equipment. Deliver contract, examples, adapter delta, observable effect/error map, compatibility evidence and limits.

Respect AGENTS.md, scope and effective permissions. Use necessary tools only; select other skills only for distinct gaps. Report evidence and limits; never fabricate execution.

## On-demand knowledge

Cross-authority boundaries, API/IPC/database contracts, repeated delivery, reconciliation and version compatibility. Consult [specialized reference](references/architecture-integration-intelligence.md) only when relevant; read needed sections, not all references or routine-edit prerequisites. Mark unsupported criteria unverified.
