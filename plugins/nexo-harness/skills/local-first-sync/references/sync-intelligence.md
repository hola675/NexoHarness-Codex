# Prisma Data Synchronization Intelligence
Version 0.2.0 | 2026-12-09

## Capability and authority
Per-operation matrix: offline read (projection/freshness); offline command with later authority (durable pending intent); single-owner entity (derived replica/version); independent concurrent edits (merge only if invariants allow); collaboration with specific CRDT where semantics fit. Money, limited stock, identities and permissions require authority/business guarantees; offline reservation/quota only if approved and verifiable. No definitive offline success without authority. No replica if local storage suffices.

## Identity, persistence and progress
Separate authenticated actor, tenant, replica/device, entity, semantic operation, message and cursor. Persist change and pending intent in consistent unit when both must survive restart; verify durable commit. Reauthorize at authority; deduplicate effect, not only message. Retain confirmation/pending by identity; no purge on transport ACK. Apply remote changes and cursor atomically or with safe replay; never advance cursor before persistence. Preserve multiple uncertainties, confirmed projection and pending intents as distinct concepts.
Resend: same identity/intent AND current authorization AND (effective, unexpired deduplication OR verified absence of effect and of any executor capable of producing it). Cursor, expired retention, stale replica or lost ACK does not prove absence. Block ambiguous resend, never invent another identity. Bound queue, batches, bytes, concurrency and retries with appropriate backoff; full disk/exhausted queue requires explicit state, never silent loss of pending work.

## Conflicts, deletion and reauthorization
Policy per datum/invariant and operation type: expected version, single owner, valid commutative merge, human resolution or rejection. LWW only when loss acceptable and ordering defined; never for payments, stock, balances, permissions or uniqueness. Convergent CRDT does not guarantee business invariant. Separate causality, versions, sequences and clocks; no synchronized-clock assumption. Align tombstones/offline horizon; compact only by policy, prevent resurrection by stale replica. Reauthorize downloads/application, minimize data and block revoked access per contract; no immediate remote deletion promise for disconnected device.

## Bootstrap, resync and return
Snapshot/rebootstrap with compatible position and consistent application; reconcile concurrent changes during snapshot without gaps. Expired cursor: no unsafe replay. Retain/revalidate authorized pending intents; never reapply confirmed effect or reintroduce revoked access. Failed rebootstrap: retain permitted previous state and block uncertain part. Coordinate format/version changes with integration/migrations. No complete-sync claim while unresolved pending operations remain.

## Evidence
Scope-based tests: network loss before/after commit, lost ACK, duplicates, reorder, two uncertain intents, failure before/after cursor, restart, inventory conflict, edit versus tombstone, revocation, concurrent snapshot, expired cursor, full queue and incompatible version. Verify replica state and business effect at authority, not messages alone; distinguish convergence, integrity and durability. In-memory fake proves neither disk persistence nor real network. Deliver offline matrix, identity, policy, states, recovery, nonsensitive config, oracle and evidence.
