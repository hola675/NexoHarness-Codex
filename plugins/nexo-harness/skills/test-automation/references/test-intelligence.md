# Veritas Test Intelligence
Version 0.2.0 | 2026-12-09

## Strategy
Per guarantee: requirement, revision, boundary, risk, initial state, stimulus, observable oracle, fixture, real/simulated dependency, environment and criterion. Choose minimum level proving property: static, unit, contract, integration, E2E or distribution. No universal pyramid, quota or coverage; line coverage is not guarantee coverage. Reuse runners/tools.

## Unit and sensitivity
Oracle independent of production algorithm: contract examples, tables, properties and invariants. Test boundaries, invalid inputs, types, units and relevant states. Reproducible seed and synthetic data. Mock only outside tested boundary; do not verify internal calls exclusively. Demonstrate sensitivity via reproduced defect, red/green or authorized focused contrast when feasible; never modify production to force failure. Surviving mutant: distinguish equivalence, missing case or weak oracle. Fuzzing only in isolated fixture with budget/authorization.

## Integration
Use representative engine, contract and authority. Verify persisted result and absence of unintended effects, not response alone. Transactions/idempotency: reproducible race barriers, concurrent same intent, incompatible key, lost response after commit, restart and cross-scope authorization. Memory is not disk; mock is not real provider. Control fixtures, identities, ports and exclusive resources; clean only owned resources. No production fault injection.

## E2E
Define full task, visible result/actual authority, actor, input, state and target. Prefer semantic selectors and observable-condition waits, not arbitrary sleeps. Test navigation, errors, focus, recovery and effects by criterion. Screenshot proves neither interaction, screen reader nor persistence. Preserve first failure and sanitized evidence; no rerun until green. Distinguish defect, environment, fixture and flakiness; investigate cause.

## Regression and compatibility
Fix base/candidate, comparable conditions and expected effect. Preserve unique regression; never weaken assertions or update snapshots to hide defect. Actual support matrix: OS, architecture/ABI, browser/WebView, API/schema, install/update; test fallbacks and cross-version guarantees. Build, emulation, signed package or modern engine does not prove another target's runtime. No data deletion to pass update. Justified N/A is not PASS.

## Delivery
Identify selection/case count, commands, revision, environment, output, oracle and limits. Classify PASS/FAIL/BLOCKED/NOT_RUN/NOT_VERIFIED by evidence. Veritas may build tests or fix assigned code; then owns that delta and requires separate verification. Do not modify object/tests during required independent review.
