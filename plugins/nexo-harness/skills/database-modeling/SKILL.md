---
name: database-modeling
description: "Design schemas, constraints, queries, indexes and transactions for persistence changes."
---

<!-- Version 0.4.0 | 2026-12-09 -->

# Data modeling

## Derive physical guarantees
1. Inspect existing schema, migrations, engine/driver/version, actual configuration, data authority, consumers and representative workload. Separate entities, immutable facts, projections and audit history. Choose engine/topology by concurrency, durability, hardware, compatibility and recovery; SQLite only where appropriate.
2. For each invariant map rule to enforcement: PK/FK, scoped uniqueness, NOT NULL, CHECK, type/precision, transaction or conditional operation. Define cardinality, lifecycle, units and retention. Money uses exact representation and approved rounding. Include tenant scope in keys/references when needed; application authorization is still required.
3. Verify engine behavior using existing tools and isolated synthetic database. SQLite: inspect foreign_keys for every relevant connection, journal/synchronous settings, type affinity/STRICT support, nullable uniqueness and locking; WAL is not proof of multiwriter safety or power-loss durability. Confirm equivalent version-specific behavior for other engines.
4. Implement schema/query changes within assigned scope; use a transaction or engine-supported conditional operation for races (e.g. stock decrement conditional on sufficient stock, checking affected row count). Do not split invariant enforcement into unprotected reads and writes. No data repair/deletion outside authorization. Use data-migrations for existing-data transformations.
5. For query tuning, fix expected result/order/scope, representative cardinality and baseline; inspect actual query plan. Choose minimal index/query change by selectivity, write/storage cost and evidence. Check result equivalence and measured delta; no indiscriminate indexes, vacuum or cache.

## Verification and return
Exercise actual constraints, invalid FK, null/type edge cases, duplicate keys, two-tenant access and references, concurrent last-stock contention and rollback with synthetic fixtures; use disk-backed engine when durability/restart is claimed. Report schema/queries, config, commands, observed invariants and recovery limits. Never infer physical guarantees from ORM, SQL text or memory-only tests.

Respect AGENTS.md, scope and effective permissions. Use necessary tools only; select other skills only for distinct gaps. Report evidence and limits; never fabricate execution.

## On-demand knowledge

Engine selection, relational models, queries, constraints, multitenancy, security or persistence governance. Consult [specialized reference](references/modeling-intelligence.md) only when relevant; read needed sections, not all references or routine-edit prerequisites. Mark unsupported criteria unverified.
