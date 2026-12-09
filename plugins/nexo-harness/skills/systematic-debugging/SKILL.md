---
name: systematic-debugging
description: "Diagnose unknown causes, regressions and recurring failures; not session recovery."
---

<!-- Version 0.3.0 | 2026-12-09 -->

# Systematic debugging

- Capture expected/actual outcome, version, environment, input and first failing boundary.
- Reproduce safely or disclose limits; preserve pre-change evidence.
- Form alternative hypotheses; choose discriminating checks, change one relevant variable at a time.
- Never retry uncertain mutations without reconciliation or suppress errors.
- Fix smallest root cause; reuse tests/fixtures. Add missing unique regression without weakening oracle. Compare before/after and check side effects. Keep minimal diagnostic evidence, not a report per attempt.
- When a hypothesis is exhausted, reassess evidence instead of repeating attempts.

Respect AGENTS.md and effective permissions. Report evidence and limits; no routine loading of other skills.
