---
name: database-modeling
description: "Design schemas, constraints, queries, indexes and transactions for persistence changes."
---

<!-- Version 0.3.0 | 2026-12-09 -->

# Data modeling

- Identify entities, meaning, cardinality, authority, rules, workload and lifecycle.
- Choose engine by guarantees and confirmed environment; local SQLite when appropriate, not universally.
- Define PK/FK, uniqueness, CHECK, nullability, types, units and transactions. Verify actual enforcement (e.g. SQLite foreign keys per connection when applicable).
- Separate tenant scope, access and retention; no secrets or real data in fixtures.
- Inspect representative queries and plans before indexing.
- Test constraints, concurrency, consistency, rollback and recovery; document schema, limits and needed migrations in existing canonical sources.

Respect AGENTS.md, scope and effective permissions. Use necessary tools only; select other skills only for distinct gaps. Report evidence and limits; never fabricate execution.

## On-demand knowledge

Engine selection, relational models, queries, constraints, multitenancy, security or persistence governance. Consult [specialized reference](references/modeling-intelligence.md) only when relevant; read needed sections, not all references or routine-edit prerequisites. Mark unsupported criteria unverified.
