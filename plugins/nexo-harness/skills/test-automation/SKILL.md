---
name: test-automation
description: "Design defect-sensitive automated tests; not routine execution of known tests."
---

<!-- Version 0.4.0 | 2026-12-09 -->

# Test automation

## Design a defect-sensitive test
1. Inspect requirement, actual entrypoint, consumers, existing runner, fixtures and regressions. Name the guarantee, tested boundary, defect hypothesis and observable oracle independent of implementation. Expected values derive from contract, not from calling the same production algorithm twice.
2. Select minimum sufficient evidence: unit for isolated rules, contract for boundary semantics, integration for real authority/persistence, E2E for task through actual effects, compatibility for named targets. Mock only outside boundary; test actual engine/disk where claimed. A screenshot or status code is not proof of persistence or authorization.
3. Build owned synthetic fixtures with explicit initial state, actor/scope, stimulus, expected result and forbidden effects. Use table/property tests where useful, deterministic seeds, bounded waits on observable conditions and controlled race barriers; no arbitrary sleep as concurrency proof. Cover applicable invalid inputs, boundary values, rejection without mutation, concurrent duplicate intent, conflicting identity and loss/recovery.
4. Demonstrate sensitivity when feasible: reproduce known defect on identifiable baseline, or use authorized isolated contrast that violates the intended guarantee. Verify expected failure is caused by the oracle, not setup or syntax; then run corrected case. Do not modify production to manufacture a red result. Preserve unique regression even if another test traverses same line.
5. On failure preserve first evidence; distinguish product, fixture, environment and flaky timing. Diagnose before rerun; never weaken assertion, delete case or update snapshot to hide defect. Keep experiment isolated and integrate useful cases into maintained suite.

## Acceptance and return
Run existing runner, verify discovery, selected/executed/skipped counts and exit status; check the underlying effects and absence of forbidden effects. Return guarantee, revision, commands, observed outcomes, sensitivity evidence and untested boundaries. Zero cases or incomplete output are not PASS. Independent review needs a different actual author; disclose own fixes/tests. No production fault injection or unauthorized effects.

Respect AGENTS.md, scope and effective permissions. Use necessary tools only; select other skills only for distinct gaps. Report evidence and limits; never fabricate execution.

## On-demand knowledge

Independent oracles, integration, E2E, regression and compatibility test design. Consult [specialized reference](references/test-intelligence.md) only when relevant; read needed sections, not all references. Distinguish authorship, review and actual evidence.

For browser automation, reuse the managed Playwright CLI capability when exposed and appropriate; isolate browser state and use synthetic/local fixtures. Do not install a parallel browser tool or rely on personal profiles.
