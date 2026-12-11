---
name: focused-testing
description: "Select tests by delta, integrate regressions, consolidate equivalents and validate delivery; not new-suite design."
---

<!-- Version 0.6.0 | 2026-12-09 -->

# Continuous quality

On first material work, identify project tests, scripts, CI and mandatory guarantees. Reuse recent valid evidence; no routine new marker, runner or global audit. If no tests exist, establish minimal checks and declare coverage gaps. Distinguish pre-existing defects from new regressions.

Select cheapest reliable check per criterion/delta: static, types, unit, contract, integration, UI/E2E or distribution. Broaden for shared changes, data, security, dependencies or uncertainty. Run mandatory gates; mocks cannot replace real integration. Verify selection, cases, outcome and environment; zero cases, skips, timeouts or partial output do not prove a guarantee. Isolate fixtures/resources for concurrency; no production or external effects without authorization.

Merge redundant tests only if guarantees, negatives, boundaries, observables and regression sensitivity survive. Unit/E2E may complement each other. Retain unique regressions, platform and recovery coverage. Never delete tests, weaken assertions or rerun until green to conceal failures. Uncertain equivalence: retain. Material reductions require separate verification.

Record PASS, FAIL, BLOCKED or NOT_RUN per criterion, command, result, revision and material environment. Reuse evidence only while applicable to object and dependencies; no per-agent repetition. Veritas may write tests and fix assigned defects; if modifying reviewed object, lead or another reviewer checks afterward. Close on verifiable results or explicit limitation, not agent return alone.

## Operational selection and consolidation

Start with actual diff/base, affected requirement and consumer graph. Map each material guarantee to existing oracle, relevant state, environment and evidence freshness. Choose direct selection for local change; include contract/consumer tests for interface changes, actual engine/restart for persistence, negative cases for authorization, target gates for distribution. Uncertain affected scope: broaden relevant selection, not every suite by habit.

When executing, inspect runner discovery, counts, exit, skips and result; separate setup failure from defect. Preserve first failing evidence and compare known baseline only under equivalent inputs. If runner/target unavailable, record BLOCKED or NOT_RUN; a cheaper unrelated check cannot replace mandatory evidence.

Consolidation decision: compare two candidate tests by guarantee, failure condition, initial state, boundary, oracle, target and defect sensitivity. If all relevant guarantees demonstrably equivalent, retain stronger/maintainable case and verify integrated selection; material deletion requires authorization and separate verification. If one covers different concurrency, recovery, negative, platform or integration behavior, keep both. No quota-driven deletion. Verify consumers and retention before retiring owned temporary tests.

Acceptance: affected guarantees have valid evidence or explicit pending gate; unique regressions remain discoverable; existing canonical quality record names candidate revision, commands, selection, observed results and unresolved criteria. Do not transfer a prior certificate to changed inputs.

## Focused cycle and canonical consolidation

Before implementation: locate existing suite/regressions, delimit affected guarantees, select cases. During: add/adapt cases in existing files where natural, run focused tests per increment, fix defects. Exploratory tests use disposable isolated space, not permanent per-phase suites. Integration: merge unique regressions into maintained suite, consolidate proven equivalents, update fixtures; run neighboring tests, contracts and mandatory gates by impact. Compare before/after when relevant. Retain distinct boundaries; never weaken oracles.

Maintain stable test families by guarantee; aim for up to ten logical groups where viable, not a cap on cases/physical files or a monolith. One canonical runner/command per purpose; reuse fixtures/config. No per-session folders, certification reports or duplicate results. Keep one current quality record in QUALITY.md or equivalent within ten canonical docs; link CI and required artifacts rather than copy. Minimal history; retain required legal/release/audit evidence. Never delete/overwrite valid evidence without authorization.

## On-demand knowledge

Quality adoption, evidence freshness, redundancy reduction and impact-based selection. Consult [specialized reference](references/quality-baseline.md) only when relevant; read needed sections, not all references. Distinguish authorship, review and actual evidence.

For existing browser flows, select the managed Playwright CLI only when the changed behavior requires browser-level evidence; use local fixtures and an isolated temporary profile, and reuse existing native browser/CDP coverage when equivalent.
