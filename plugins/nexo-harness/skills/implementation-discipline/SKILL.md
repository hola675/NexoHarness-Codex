---
name: implementation-discipline
description: "Implement or refactor actual end-to-end behavior; not planning alone."
---

<!-- Version 0.4.0 | 2026-12-09 -->

# End-to-end implementation

Before editing: confirm objective, scope, contracts, consumers, conventions and actual file state. Preserve user/agent changes. No branch switches under active writers. Verify symbols, APIs, versions and commands before relying on them.

Choose smallest increment meeting the complete criterion. Reuse capabilities; add dependencies/abstractions only for a concrete gap and proven compatibility. For defects, reproduce when feasible, fix cause and verify regression; disclose reproduction limits. Avoid unrelated refactors.

Implement real flow from input/validation through effect, result, errors and consumers. Handle permissions, transactions, cancellation, concurrency and UI states per contract. Stub, mock, inert button or fictitious success is not completion. Never disable security, hide exceptions or embed credentials to pass tests. Declare partial scope.

Edit assigned resources only; on collision inspect delta and coordinate. Update consumers/tests for contract changes; check references before removing code, preserve unique regressions. No removal of others' work or current compatibility for aesthetics. Regenerate artifacts via existing mechanism.

Before/during each increment, locate and run focused tests for affected guarantees. Integrate useful regressions in existing suite; consolidate proven equivalents per focused-testing. Review diff, new files and consumers; update existing canonical docs only for material contract/state changes. Return actual evidence, decisions, pending work and unrun tests. Production changes, publication, global installation or permission expansion require applicable authorization. Lead owns integration and acceptance.
