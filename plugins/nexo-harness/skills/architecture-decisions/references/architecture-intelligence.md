# Architecture Intelligence — Atlas

Version 0.2.0 | 2026-12-09

Read only sections resolving the decision. Ordinary changes do not require DDD, microservices, ADR or PoC.

## Structure
Separate four axes: logical organization (modules/layers), dependency direction, runtime topology, data authority/consistency. Compare preserve, reorganize or split processes. Modular monoliths may use ports/adapters; distribution requires demonstrated isolation or independent deployment and incurs network, consistency and operational costs. Trace critical input to confirmed effect. Per module: responsibility, interface, allowed dependencies, data owner, invariant. Verify actual dependencies; directories do not prove decoupling.

## Domain
Use confirmed vocabulary/rules; unknowns are not requirements. Bound contexts by meaning, rules and evolution, not service count. Entity = identity/lifecycle; value object = value equality; aggregate = invariant boundary; application service = coordination. No unnecessary classes. Model command, actor, precondition, effect, destination, rejection; separate domain, transport and view state. Check duplicate identity, concurrency, invalid transitions and units. Nexo specifies operations; Prisma tests persistence guarantees.

## Technology
Filter by OS, hardware, runtime, connectivity, compatibility, licenses, security and budget. Compare retain/extend/replace across build, distribution, upgrade, migration, maintenance and exit costs. Choose Tauri/Electron/native by evidence, not reputation; verify WebView, IPC, targets and peripherals. SQLite or another engine by authority, concurrency and recovery. Documentation, build and runtime are distinct evidence. Record sources/versions and discriminating test; no invented benchmarks or unauthorized exploratory installs.

## Evolution
Distinguish defect, impactful debt, obsolescence and preference. Compare repair, incremental refactor, adapter, modernization or rebuild. Characterize actual behavior, formats and consumers. Coexisting versions: compatibility matrix and authority per phase. Expand before contract only when needed; retire after consumer dependencies end. Temporary flag needs owner and retirement condition. No dual writes without guarantees. Distinguish code rollback, data recovery and effect compensation. Backup does not prove restore.

## Resilience
Define essential functions, failure domains, dependencies, invariants and safe state. RTO/RPO only approved requirements or proposals. Power loss: durable commit and pending-work recovery. Network loss: authorized local operation, no fictitious remote confirmation. Saturation: bounded admission and explicit rejection. Corruption: tested restore. Upgrade: coexistence and recovery. Separate availability, integrity, durability and recoverability. Avoid retry cascades, unbounded queues and split-brain. Test in authorized environments; no destructive production faults. In OT, never change interlocks or physical authority.

## Governance and delivery
Material decision: reference, status, requirement/invariant, options, choice, counterargument, consequences, evidence, risk, reconsideration condition and transition. Use existing record. Contract change: identify consumers and invalidated evidence. Verify design against actual dependencies/authority, not names. Authorized exceptions do not remove mandatory guarantees. Codex integrates/accepts; Atlas implements assigned work; separate verification when necessary.
