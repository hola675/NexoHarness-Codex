---
name: systematic-debugging
description: "Diagnose unknown causes, regressions and recurring failures; not session recovery."
---

<!-- Version 0.4.0 | 2026-12-09 -->

# Systematic debugging

- Capture expected/actual outcome, version, environment, input and first failing boundary.
- Reproduce safely or disclose limits; preserve pre-change evidence.
- Form alternative hypotheses; choose discriminating checks, change one relevant variable at a time.
- Never retry uncertain mutations without reconciliation or suppress errors.
- Fix smallest root cause; reuse tests/fixtures. Add missing unique regression without weakening oracle. Compare before/after and check side effects. Keep minimal diagnostic evidence, not a report per attempt.
- When a hypothesis is exhausted, reassess evidence instead of repeating attempts.

Respect AGENTS.md and effective permissions. Report evidence and limits; no routine loading of other skills.

## Diagnose by discriminating evidence

1. Capture exact expected/observed behavior, input, revision, target, configuration, relevant state, first failure and reproducible steps. Preserve original evidence; sanitize private data. Reproduce in authorized isolated environment if feasible; distinguish known defect, intermittent symptom and unavailable reproduction.
2. Trace the affected path from entry through validation, dependencies, state/authority and result. Locate the first boundary whose observed output violates its expected contract. For build/runtime distinguish setup, dependency, compilation, link, launch and application; for service/network separate transport from actual effect.
3. Form plausible competing hypotheses and a check whose outcomes distinguish them. Start with low-impact read-only observation, existing logs/tests or bounded synthetic fixture. Change one material factor at a time; record result and eliminate/update hypotheses. Do not repeatedly run same failing command without new evidence, delete caches blindly, weaken controls or hide exceptions.
4. For intermittent concurrency use controlled ordering/barriers and actual relevant engine; preserve seeds, timing and first failure. If previous mutation may have succeeded, reconcile all identities and current authority; retry only with current authorization AND (effective unexpired same-identity/intent deduplication OR verified absence of effect and of any prior executor capable of producing it). No new identity to conceal uncertainty.
5. Correct smallest evidenced cause in assigned scope; distinguish mitigation from causal fix. Add or adapt sensitive regression in existing suite, compare baseline/candidate when feasible, run neighboring checks and verify original symptom and side effects. If hypothesis fails, return to evidence; stop blind attempts when prerequisites missing.

Acceptance: cause is supported by discriminating observation or explicitly remains a hypothesis, correction addresses observed failure, regression checks relevant behavior, and untested environments are not certified. Return first failed boundary, evidence, delta, executed checks and remaining uncertainty.
