---
name: team-coordination
description: "Coordinate active native agents, exclusive resources, dependencies, integration and uncertain effects."
---

<!-- Version 0.7.1 | 2026-12-09 -->

# Active coordination

Use only exposed native subagent/plan tools. No Task, Swarm, polling, duplicate board or external engine. Lead owns assignments, dependencies, integration and state. Keep native IDs only when available and needed.

Unit record in native plan: objective, owner, pending inputs, write resource, state. No per-agent tracking files. Shared guarantee does not justify duplicate runner, fixture or evidence. Resources include ports, databases, fixtures, lockfiles, migrations and generated artifacts. One writer/resource; textual assignment is not a technical lock. If isolation is missing, sequence the conflict only.

Dispatch ready units with accepted inputs and effective capacity (at most four open spawned threads beyond lead; use lower observed limit). Release dependents on stable partial results; no full-wave barrier. Lead works on nonoverlapping tasks or uses native wait; no progress polling or artificial loops. Use native tracking, messages, wait and close if exposed. Reuse threads only for related work with valid context/authority; close unneeded finished threads after verified return and effect reconciliation. Confirm capacity before spawning; silence does not release slots. Integrate each useful return and dispatch next ready unit. If subagents unavailable, work directly/sequentially and disclose.

State: distinguish observed operation, accepted result, write ownership. Error, silence or cancellation request proves neither cessation nor absence of effects. Uncertain operation: no resend/reassign until verified cessation/isolation AND reconciled effects. Retry mutation only with current authorization AND (verified absence of effect and of any prior executor capable of producing it OR effective unexpired same-identity/intent deduplication), subject also to safe writer ownership. Block affected dependents only.

Contract change: communicate delta to owner; invalidate affected evidence; sent message is not receipt. Integrate against criteria, run cross-cutting checks, continue to authorized objective or real blocker. Close only with conflicting writers resolved and required guarantees declared. Lead owns Goal state/acceptance; no child Goal. Honor user pause/cancel: no new units; reconcile active writers and effects before resuming. Insufficient runtime evidence: keep affected resource blocked; never feign certainty.

## Parallel execution and exchange

- Lead maintains a compact dependency graph in the native plan: ready, active, blocked, accepted; prioritize critical-path units and independent risk checks. Use 0–4 threads by net benefit; avoid slot filling and redundant investigations. Keep lead work disjoint. Two Git work branches maximum remains independent of thread count. Use one canonical checkout by default; do not clone or allocate a worktree per agent. Lead may authorize exceptional isolation only within explicit user scope and git-workflow cleanup conditions.
- Each resource has one writer (files, ports, database, migrations, fixtures, generated outputs, index/refs). Readers/reviewers use an identified stable revision/snapshot; no shared mutable fixture contention. Lead owns commits, integration and PR. Close only completed, reconciled threads; replace a slot only after observed release.
- Exchange through available native messages/returns mediated by lead: unit ID if available, revision or artifact identity, contract delta, evidence reference, accepted/pending criterion, blocker and next consumer. Receiver confirms current input; producer reports stable partial interface as soon as useful. Share authoritative artifact references, not full chats or duplicated file bodies; do not invent a peer transport.
- Lead forwards accepted minimal handoffs to affected consumers, updates dependencies, invalidates stale checks on contract change and dispatches newly ready units without waiting for unrelated threads. While waiting, integrate independent outputs or work disjointly. No busy polling; use native wait only when no useful ready action exists. Independent quality/security checks start on stable inputs; no author self-certification.
- Record only exposed elapsed time, usage, repeated reads/tests, accepted results and rework for comparable tasks. Missing metrics are NOT_MEASURED; four slots do not imply speed or token savings.

## Dispatch and integrate by readiness

1. From current objective and native state, identify each unit's accepted inputs, dependent consumers, output contract, exclusive write resources and actual capacity. Choose owner by competence. Classify ready only when inputs and authority hold and resources are not conflicting; a planned release is not an observed release.
2. Start ready independent units with native tools if exposed. Keep lead work disjoint. A partial return releases a consumer only after its needed contract/result is stable and accepted; it does not by itself release writer ownership or a thread slot. If native tooling is absent, execute sequentially and disclose.
3. On return inspect changed paths/artifact identity, commands/results, unverified criteria and actual thread state. Accept, request bounded correction or mark blocked based on evidence. Do not treat silence or textual success as proof. Verify write ownership and completion/isolation before another writer takes that resource. Use native wait/message/close only where available; no custom polling.
4. On error, pause or cancellation preserve operation identity and inspect actual effects and writer state. Reassignment requires confirmed cessation/isolation AND reconciled effects; a mutation retry additionally requires current authorization AND (verified absence of effect and of any prior executor capable of producing it OR effective unexpired same-identity/intent deduplication). Block affected dependencies only. Do not dispatch during user pause/cancel.
5. On changed shared contract notify affected owners via native capability, confirm receipt/updated inputs before accepting dependent work, and revalidate affected evidence. Integrate exact returned deltas, preserving unrelated work.

Acceptance: each accepted result is tied to actual inputs/revision, no overlapping writer on a resource, no duplicate effect, ready independent units progress, and integration/closure accounts for unresolved threads and criteria. No duplicate tracking files or invented native capabilities.
