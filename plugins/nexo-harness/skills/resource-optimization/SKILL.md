---
name: resource-optimization
description: "Reduce rework and coordination, tool and agent costs; not context volume alone."
---

<!-- Version 0.5.0 | 2026-12-09 -->

# Resource optimization

## Optimize operational cost without losing guarantees

1. Define outcome, required evidence and authorized effort/budget. Observe actual rework, repeated reads/calls, waiting, delegation overhead and available usage/time metrics; distinguish measured values from estimates and unknowns.
2. Remove duplicate tasks and reuse evidence only when revision, inputs, environment and guarantees still apply. Narrow searches and outputs; sequence shared writers, parallelize independent tasks only when benefit exceeds context and integration cost.
3. Choose native/direct execution for small tasks; delegate bounded work when specialization or independent review adds value. Avoid extra tool calls, polling, retries or agents without a material information gain. Preserve authorization and review boundaries.
4. Match effort to risk, uncertainty and acceptance. Stop exhausted approaches, reconcile uncertain effects before retrying and escalate budget constraints. Do not change model or incur extra billed services without authorization; do not infer billed cost from character count.
5. Compare baseline/candidate on equivalent tasks, model, permissions and acceptance: success, rework, elapsed time, calls and available token usage. Reject savings that weaken evidence, correctness or recovery. Report missing metrics, not invented savings.

Acceptance: measured or observable waste is removed while acceptance and evidence remain intact. Return delta, comparable metrics or limits and remaining bottleneck. context-budget owns input/output volume; focused-testing owns test equivalence; performance-profiling owns product performance.

Respect AGENTS.md and effective permissions. Report evidence and limits; no routine loading of other skills.
