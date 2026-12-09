---
name: data-migrations
description: "Design migrations, imports, backfills and recovery of existing data."
---

<!-- Version 0.4.0 | 2026-12-09 -->

# Data migration

## Prepare and execute safely
1. Fix source/target identity, schema version, migration history, drift, consumers, volume, space, lock behavior and authorized scope. Identify data invariants, loss risks and recovery objective. Never edit an applied migration silently or test against production by default.
2. Choose direct compatible evolution for small changes; expand/backfill/validate/cutover/contract for necessary coexistence. Define deterministic mapping, stable keys, transform version, explicit rejects and checkpoints tied to commit or safe replay. Prevent stale backfill overwriting newer writes using actual version/capture/cutover mechanism. No silent truncation, discard or invented defaults.
3. Before irreversible change verify consistent backup and isolated restore, destination identity, capacity, compatibility and single executor. Active SQLite backup must include required journal state via supported mechanism, not a raw main-file copy. Rehearse on synthetic/anonymized data within authorization, without activating consumers or external effects.
4. Run versioned migration using existing tooling. Verify keys, field mappings, references, aggregates, precision, nulls, invariants and consumer compatibility, not counts alone. Test interruption before/after checkpoint and safe repetition. If executor/effect uncertain, reconcile before relaunch; never overwrite source to test.
5. Define release gate and stop condition: target validated, affected consumers adapted, pending operations reconciled and destructive phase separately authorized. Distinguish transaction rollback, binary rollback, forward fix, restore and compensation. Lost information cannot be recreated by a down script.
6. After restore reconcile subsequent writes, pending identities, queues/cursors, replicas, current revocations/removals and retention with authorized authority before serving. If a guarantee is missing keep affected routes isolated; do not revive revoked access.

## Verification and return
Provide actual plan/version, affected consumers, rehearsal commands, source/target checks, rejected rows, interruption/return evidence and untested conditions. Distinguish planned, implemented, rehearsed and executed. No production migration/restore without specific authorization and prior verification.

Respect AGENTS.md, scope and effective permissions. Use necessary tools only; select other skills only for distinct gaps. Report evidence and limits; never fabricate execution.

## On-demand knowledge

Migration, import, backfill, restore, version coexistence or interrupted recovery. Consult [specialized reference](references/migration-recovery.md) only when relevant; read needed sections, not all references or routine-edit prerequisites. Mark unsupported criteria unverified.
