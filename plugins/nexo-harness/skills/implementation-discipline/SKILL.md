---
name: implementation-discipline
description: "Implement or refactor actual end-to-end behavior; not planning alone."
---

<!-- Version 0.5.0 | 2026-12-09 -->

# End-to-end implementation

Before editing: confirm objective, scope, contracts, consumers, conventions and actual file state. Preserve user/agent changes. No branch switches under active writers. Verify symbols, APIs, versions and commands before relying on them.

Choose smallest increment meeting the complete criterion. Reuse capabilities; add dependencies/abstractions only for a concrete gap and proven compatibility. For defects, reproduce when feasible, fix cause and verify regression; disclose reproduction limits. Avoid unrelated refactors.

Implement real flow from input/validation through effect, result, errors and consumers. Handle permissions, transactions, cancellation, concurrency and UI states per contract. Stub, mock, inert button or fictitious success is not completion. Never disable security, hide exceptions or embed credentials to pass tests. Declare partial scope.

Edit assigned resources only; on collision inspect delta and coordinate. Update consumers/tests for contract changes; check references before removing code, preserve unique regressions. No removal of others' work or current compatibility for aesthetics. Regenerate artifacts via existing mechanism.

Before/during each increment, locate and run focused tests for affected guarantees. Integrate useful regressions in existing suite; consolidate proven equivalents per focused-testing. Review diff, new files and consumers; update existing canonical docs only for material contract/state changes. Return actual evidence, decisions, pending work and unrun tests. Production changes, publication, global installation or permission expansion require applicable authorization. Lead owns integration and acceptance.

## Implementation procedure

1. Anchor the change in an observable task outcome and current contract. Locate the real entrypoint, authority, consumers, existing implementation and tests. Verify assigned resources and local changes; identify smallest complete increment, not smallest diff if it leaves a broken flow.
2. Select implementation path: reuse existing behavior first; extend a component if its contract fits; introduce new abstraction/dependency only for demonstrated gap and compatible target. For a defect, reproduce safely when feasible and distinguish causal correction from workaround. Preserve supported consumers and unrelated work.
3. Build vertical slice from actual input through validation, authorization, domain transition, persistence/external effect and returned state. For export, for example, connect the actual action to authorized data selection, correct serialization, destination and observable file/result; handle failure without success message. No inert actions, mock-only effects or hardcoded acceptance. Preserve operation identity and apply current authority/reconciliation rules before any uncertain retry.
4. Verify increment using existing runner and appropriate actual boundary. Include allowed/denied, invalid input, failure and relevant consumer cases by risk. Check observable effect and absence of forbidden effects; UI or HTTP status alone does not establish completion. If target unavailable, complete independent authorized parts and mark dependent guarantee pending.
5. Inspect exact diff, unintended files, removed behavior, dependency changes and generated artifacts. Integrate unique regressions in maintained suite, run required gates and coordinate shared contract changes. Update existing canonical state only for material decisions/results. Do not equate activity or agent return with acceptance.

Acceptance: requested behavior is implemented in the actual flow, supported consumers remain compatible, error/recovery states are truthful, verification corresponds to candidate revision, and remaining gaps are explicit. Return actual changed paths, commands/results and next safe action.
