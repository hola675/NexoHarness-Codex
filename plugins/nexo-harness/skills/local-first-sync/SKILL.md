---
name: local-first-sync
description: "Design offline operation and durable replica synchronization; not local storage alone."
---

<!-- Version 0.3.0 | 2026-12-09 -->

# Local-first synchronization

- Define offline capabilities, authority per datum/operation, identity and conflict rules.
- Persist local change and outbox atomically where supported; record progress and deduplication at the responsible authority.
- Distinguish local save, pending, confirmed, rejected and uncertain. Never send a new identity to conceal timeout.
- Define causality/versions, tombstones, deterministic or human resolution, restart recovery, limits and tenant isolation.
- Test disconnection, duplication, reordering, conflicts, lost ACK and restart. Preserve evidence of convergence and unresolved operations.

Respect AGENTS.md, scope and effective permissions. Use necessary tools only; select other skills only for distinct gaps. Report evidence and limits; never fabricate execution.

## On-demand knowledge

Offline work, replication, conflicts, cursors, resync, prolonged disconnection or revocation. Consult [specialized reference](references/sync-intelligence.md) only when relevant; read needed sections, not all references or routine-edit prerequisites. Mark unsupported criteria unverified.
