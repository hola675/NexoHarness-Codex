---
name: data-migrations
description: "Design migrations, imports, backfills and recovery of existing data."
---

<!-- Version 0.3.0 | 2026-12-09 -->

# Data migration

- Fix source/target versions, volume, invariants, consumers and change window.
- Before irreversible change: obtain consistent backup and demonstrate restore in a safe environment.
- Deterministic transforms, invalid-row handling, transactions or restartable batches, durable identity; no duplicates on retry.
- Rehearse on synthetic/anonymized data; compare counts, keys, aggregates, edge cases, compatibility and performance.
- Define cutover, rollback or forward fix by actual effects. Never claim rollback if information was lost.
- Production execution requires authorization and prior verification.

Respect AGENTS.md, scope and effective permissions. Use necessary tools only; select other skills only for distinct gaps. Report evidence and limits; never fabricate execution.

## On-demand knowledge

Migration, import, backfill, restore, version coexistence or interrupted recovery. Consult [specialized reference](references/migration-recovery.md) only when relevant; read needed sections, not all references or routine-edit prerequisites. Mark unsupported criteria unverified.
