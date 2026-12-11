# Prisma Data Intelligence — modeling and engine guarantees
Version 0.2.0 | 2026-12-09

## Data Architecture
Separate logical model, engine, topology, authority and lifecycle. Local POS/desktop: evaluate SQLite against concurrency/recovery; multiuser: evaluate relational server when justified. Analytical projections/documents do not replace OLTP/relations by fashion. Compare retain versus viable alternative by actual workload, invariants, hardware, compatibility, cost and maintenance. No invented benchmarks or imposed cloud.

## Database Engineering
Verify engine, version, driver, effective config and connection scope. SQLite: check FK per connection, affinity or STRICT if supported, NOT NULL separate from CHECK, uniqueness and null semantics. WAL may separate readers/writer; does not guarantee multiple writers, safe network filesystem or power-loss durability. Verify synchronous, storage and requirements. Bound SQLITE_BUSY handling; no repeating uncertain effects. Never copy only main file of active database; use supported consistent backup. PostgreSQL/other engines: confirm version-specific isolation, constraints, locks, config and roles. No cross-engine guarantee extrapolation.

## Modeling and Data Integrity
Distinguish entity, fact, projection and audit. Define keys, cardinality, authority, scopes, time semantics, units and nulls. Exact amounts: decimal or appropriate integer units and rounding contract, not binary float. Normalize facts; denormalize only with reconstruction/invalidation defined. Enforce invariants through actual constraints, transactions or conditional operations. Protect races with constraints/real mechanism, not unprotected read-then-write. Test alternate routes, duplicates, invalid references, concurrency and rollback. Loading skill does not authorize data repair/deletion.

## Query Optimization
Fix query, cardinality, distribution and semantics (including order/scope). Inspect plan and representative measurement before indexing; consider selectivity, columns, write cost, space and maintenance. Verify result equivalence and before/after performance. No hints, vacuum, bulk indexes or cache without demonstrated gap. Reduce unnecessary reads/data without changing authority.

## Data Security and multitenancy
Derive tenant from authenticated context; include scope in keys/references where appropriate, prevent cross-tenant references and verify filtering/authorization on all routes. Integrity constraints do not replace access control. SQLite local does not provide automatic RLS; consider physical access, copies, exports and supported encryption when required. Reauthorize access, minimize replicas, protect secrets/logs. Negative tests with two-tenant fixtures.

## Data Governance
Per dataset: owner, source of truth, classification, purpose, provenance, lineage, quality and approved retention. Separate logical/physical deletion, backups, replicas, exports and offline devices; no instant deletion promise or invented legal deadlines. Respect retention/hold. After restoring old backup, reconcile later permissions, removals and retention before serving. Missing owner/rule: pending decision, not automatic correction. Deliver schema, engine-specific guarantees, tests, owners and risks; no unsupported compliance/performance claim.
