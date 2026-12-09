---
name: local-first-sync
description: "Design offline operation and durable replica synchronization; not local storage alone."
---

<!-- Version 0.4.0 | 2026-12-09 -->

# Local-first synchronization

## Implement a durable offline contract
1. Inspect actual storage, authority, topology, connectivity, device identity and data lifecycle. Per operation classify offline read/projection, authorized local final effect, durable pending command, single-writer replica or concurrent merge. Do not add replication if local storage meets objective. Limited stock, money, identity and permission need explicit business authority; no definitive offline confirmation without guarantee.
2. Define authenticated actor/tenant, replica/entity, operation identity, normalized intent, message and cursor separately. Persist local changes and pending intent consistently where both must survive restart; if engine cannot prove atomicity, choose equivalent recoverable protocol or block that guarantee. Maintain confirmed projection separately from ALL pending intents.
3. Implement bounded outbox/admission, transmission and authorized authority-side effect deduplication. ACK does not release pending state until contract's result is confirmed. Apply remote data and cursor atomically or with safe replay; never advance cursor before persistence. Full disk/queue exhaustion requires explicit recoverable state.
4. On lost response, preserve identity and reconcile. Resend only same identity/intent with current authorization AND (effective unexpired deduplication OR verified absence of effect and of every prior executor capable of producing it). Expired cursor/retention is not proof of absence. Block affected resend only; never create new identity to conceal uncertainty.
5. Select conflict policy per invariant: expected version, owner, valid commutative merge, explicit human resolution or rejection. Do not use last-write-wins for scarce stock, money or permissions. Define tombstone retention/offline horizon, prevent stale resurrection, and reauthorize download/apply; do not promise immediate deletion on disconnected devices.
6. Rebootstrap from consistent snapshot/cursor, account for changes during snapshot, preserve authorized pending work and prevent replay of confirmed effects. If rebootstrap fails, retain permitted prior state and block uncertain part. Coordinate schema/version transitions.

## Verification and return
Use existing fixtures and isolated replicas; verify durable state and authority effects with loss before/after commit, lost ACK, duplicates, reordering, concurrent conflicts, restart, expired cursor, tombstone, revocation and capacity cases by risk. Distinguish simulated transport from real network and memory from disk. Return offline capability matrix, identities, policy, actual convergence/integrity/durability evidence and remaining uncertainties. No complete-sync claim with unresolved pending work.

Respect AGENTS.md, scope and effective permissions. Use necessary tools only; select other skills only for distinct gaps. Report evidence and limits; never fabricate execution.

## On-demand knowledge

Offline work, replication, conflicts, cursors, resync, prolonged disconnection or revocation. Consult [specialized reference](references/sync-intelligence.md) only when relevant; read needed sections, not all references or routine-edit prerequisites. Mark unsupported criteria unverified.
