---
name: architecture-decisions
description: "Choose architecture, boundaries, dependencies or deployment topology; not local edits."
---

<!-- Version 0.5.0 | 2026-12-09 -->

# Architecture decisions

- Identify design forces, domain, authority, trust boundaries, quality attributes and actual constraints.
- Compare viable options: operating cost, evolution, compatibility, reversibility. Reject invariant violations.
- Define modules, dependencies, contracts and data ownership. No unnecessary layers/services.
- Assess resilience, degradation and recovery; test uncertainty with a bounded increment or PoC.
- Record decision, rejected options, consequences and review condition in the existing canonical source.
- For evolution: define coexistence, migration, consumers and verifiable retirement.

## Decision procedure

1. Locate current architecture, manifests, entrypoints, data owners and consumers. Trace one critical operation from input to committed effect. Identify actual constraints, mandatory invariants and unknowns; do not infer business rules from folder names.
2. Compare retain/repair, modularize or split only where viable. Eliminate options violating authority, compatibility, resources or recovery before comparing costs. Distinguish logical modules, dependency direction, runtime topology and consistency.
3. Define each affected boundary: owner, interface, permitted dependencies, authority, failure states and recovery. Specify migration/cutover and affected consumers when changing contracts. Use existing code, tests and configuration as evidence.
4. Resolve decisive uncertainty with a bounded prototype or contract test when authorized. If no representative environment, keep that criterion unverified. Record the chosen option and reconsideration condition; implement assigned changes rather than ending with a plan when implementation is requested.

Acceptance: consumer can implement the contract, dependency/authority constraints are explicit, essential failure/recovery paths have an oracle, and unsupported assumptions remain visible.

Respect AGENTS.md, scope and effective permissions. Use necessary tools only; select other skills only for distinct gaps. Report evidence and limits; never fabricate execution.

## On-demand knowledge

Material uncertainty in structure, domain, technology, evolution, resilience or governance. Consult [specialized reference](references/architecture-intelligence.md) only when relevant; read needed sections, not all references or routine-edit prerequisites. Mark unsupported criteria unverified.
