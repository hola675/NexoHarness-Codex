---
name: integration-contracts
description: "Define API, IPC, messaging, file and system boundaries across distinct authorities."
---

<!-- Version 0.3.0 | 2026-12-09 -->

# Integration contracts

- Identify producers, consumers, data/effect owners, channel guarantees and version.
- Define schema, units, identity, authentication/authorization, errors, compatibility, mapping and order.
- Distinguish delivery, acceptance and confirmed effect. Handle duplicates, lost responses, partial failures, reconciliation and deduplication.
- Choose channel by actual constraints; never assume exactly-once delivery or effects.
- Plan coexistence and retirement of old consumers.
- Verify both sides: negative cases, outages and mixed versions. Return limits and examples.

Respect AGENTS.md, scope and effective permissions. Use necessary tools only; select other skills only for distinct gaps. Report evidence and limits; never fabricate execution.

## On-demand knowledge

Cross-authority boundaries, API/IPC/database contracts, repeated delivery, reconciliation and version compatibility. Consult [specialized reference](references/architecture-integration-intelligence.md) only when relevant; read needed sections, not all references or routine-edit prerequisites. Mark unsupported criteria unverified.
