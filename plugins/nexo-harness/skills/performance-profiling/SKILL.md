---
name: performance-profiling
description: "Optimize product performance only against a measurable symptom or budget."
---

<!-- Version 0.4.0 | 2026-12-09 -->

# Performance profiling

## Diagnose before optimizing
1. Define measurable symptom or approved budget, operation/work unit, target/device, revision, build mode, workload/data, concurrency, duration and cold/warm conditions. Select metrics tied to task: latency distribution, throughput/errors, memory, CPU, I/O, startup or frame time. No invented budget or SLO.
2. Establish baseline using existing authorized timing/profiling tools. Record instrument/version, units, sample count, warmup, conditions, measurement overhead and observed variability. Compare equivalent functional outputs; account for errors, dropped work and timeouts. No one-sample conclusion or extrapolation from powerful host to constrained device.
3. Choose discriminating measurement by symptom: high CPU -> process/thread sampling and saturation; low CPU with latency -> waits, locks, I/O, network/dependencies; growing memory -> resident/heap/retention across repeated operations, distinguish useful cache; DB -> actual query plan/locks with safe execution; UI -> main thread, layout/paint, IPC, Rust and startup stages. Select only relevant instrumentation; no default telemetry/install, private payload capture or production load test.
4. State causal hypothesis and minimal intervention (query, allocation, batching, cache policy, scheduling or rendering). Check authority, invariants, resource bounds, accessibility, invalidation and write cost; avoid extra dependencies or concurrency without evidence. Implement assigned change and isolate effects from unrelated edits.
5. Repeat equivalent workload under comparable conditions; report distribution, sample count, functional equivalence and trade-offs, including memory/CPU/energy where material. If improvement is within noise or incomparable, keep claim unverified and identify next discriminating test.

## Verification and return
Run focused behavior regressions and applicable performance checks using actual target when available. Return baseline/candidate revisions, workload, method, observed metrics, dominant bottleneck evidence, delta, residual costs and limits. Without actual measurement report hypothesis only; no fabricated FPS, throughput, speedup or leak diagnosis.

Respect AGENTS.md, scope and effective permissions. Use necessary tools only; select other skills only for distinct gaps. Report evidence and limits; never fabricate execution.

## On-demand knowledge

CPU, memory, I/O, network, rendering, startup, constrained hardware and targeted observability. Consult [specialized reference](references/performance-intelligence.md) only when relevant; read needed sections, not all references or routine-edit prerequisites. Mark unsupported criteria unverified.
