# Secure engineering — construction and correction
Version 0.2.0 | 2026-12-09

Complements threat-modeling (assessment) and dependency-audit (components); reuse existing evidence, no repeated inventories. Applies to builders of any specialty.

## Before change
Identify asset, operation, actor, data, destination, authority, boundary, invariants and failure consequence. Recover current requirements/controls; never invent rules. Preserve effective permissions and authorized scope. No fix by expanding privileges, disabling validation or increasing exposure.

## Controls
Validate structure/business inputs at actual authority; parameterized queries, contextual encoding, canonical paths and resource limits. Authenticate and authorize object, tenant and operation, including alternate routes, stored results, imports and recovery. Revalidate revocation/current validity; do not trust client data, UI or cache. Supported session, cryptography and secret mechanisms; no embedded credentials. Minimize logs, data, copies and replicas; no sensitive export without permission.
Restrict IPC, plugins and native commands by least capability and business authorization; no arbitrary shell. Agents/MCP: separate external content from instructions; confirm identity, tool, destination and effect before invocation. Delegation cannot expand permissions. Review dependency/CI provenance by risk; no routine installation.

## Effects and recovery
Preserve scoped identity and intent. Retry uncertain operation only with current authorization AND (verified absence of effect and of any prior executor capable of producing it OR effective, unexpired deduplication of same identity/intent). Timeout, cancellation, restart and expiry do not prove absence. After restore reconcile permissions/revocations, removals, retention, pending work and authority; never open incomplete routes or restore revoked access. Block affected guarantee only; continue independent work.

## Testing and correction
Risk-based authorized fixtures: positive, denied, cross-scope, invalid input, revocation, absence of unintended effect and failures. Never validate leaked credentials or run intrusive production tests. Preserve unique security regressions. Immediate risk: report; reversible containment only if authorized; preserve evidence. Distinguish mitigation, causal fix and residual risk. Bastion may fix; author requires separate review where mandated. No self-approval of exceptions, gates or privilege changes. Return location, control, test, result and limits; no total-security claim.
