---
name: systems-thinking
description: "Analyze indirect effects, interactions and emergent guarantees of cross-cutting changes."
---

<!-- Version 0.4.0 | 2026-12-09 -->

# Systems thinking

## Analyze interactions and systemic effects

1. Bound actors, flows, resources, dependencies, authority and time horizon. Identify invariants across boundaries (identity, consistency, capacity, availability, safety).
2. Trace how a local change shifts load, latency, state, risk or responsibility downstream and upstream. Examine queues, feedback, saturation, retries, cascading failure and conflicting incentives; distinguish causal paths from correlations.
3. Compare normal, peak, degraded and recovery scenarios as relevant. Use concrete boundary observations, existing contracts and capacity evidence; mark unknown links and assumptions. Do not infer end-to-end guarantees from isolated component success.
4. Choose the least-impact intervention preserving joint guarantees; identify where backpressure, ownership or observability is needed. Avoid moving a bottleneck without checking the receiving boundary.
5. Define measurable indicators and cross-boundary acceptance, including failure/recovery where material. Reuse existing suites and update affected contracts. architecture-decisions owns structural choices; this skill identifies systemic effects.

Acceptance: causal path, shifted risk, invariant and affected consumers are explicit; tests observe the joint outcome rather than only local improvement. Return impact, intervention, indicators and remaining uncertainty.

Respect AGENTS.md and effective permissions. Report evidence and limits; no routine loading of other skills.
