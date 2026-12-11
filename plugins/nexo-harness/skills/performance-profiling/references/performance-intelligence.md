# Forja Performance & Observability Intelligence
Version 0.2.0 | 2026-12-09

## Measurement contract
Define operation/work unit, target/device, revision, debug/release, synthetic/authorized dataset, scenario, concurrency, duration, warmup, cold/warm cache, network, power and temperature when material. Approved budget per dimension; no invented SLO. Baseline before change when feasible. Record instrument/version, interval, units, sample size, clock and overhead. Compare same workload and functional outcome; include errors, dropped work, timeouts, offered/completed throughput. Percentiles require adequate sample/method; no averaging group percentiles without distributions. Distinguish noise/thermal throttling; one run does not prove improvement.

## Locate bottleneck
- High CPU: process/thread, utilization vs saturation, active/wait time; distinguish per-core percentage from total capacity.
- Low CPU and slowness: waits, locks, I/O, queue, network, dependencies. Sampling/flame graph shows sample distribution, not automatic cause.
- Memory: resident vs virtual, heap/retention, pressure and repeated-operation growth; useful cache is not leak.
- Disk/DB: latency, queue, locks, query/plan. EXPLAIN ANALYZE may execute operation; authorized environment with Prisma.
- Network: DNS, connection, proxy, TLS, protocol, application; no weaker security.
- UI/startup: frame timing, main thread, layout/paint, IPC, Rust, dependencies, cold/warm. Web profiler does not measure whole Tauri app.
- Constrained hardware: actual target, ABI/WebView, RAM, space, battery/temperature; no extrapolation from powerful machine.

## Instruments and observability
Select existing authorized instrument by hypothesis: timing, process metrics, sampling, traces, query plan, renderer or Android profiler (adb/dumpsys/Perfetto if available and authorized). No routine install, elevation or unrelated-process capture. Measure overhead. Persistent telemetry only for demonstrated gap and authorization: units, nonsensitive IDs, bounded cardinality, interval, sampling, retention and access. No payloads, tokens, personal data or unauthorized profile exports. Correlation is not causality; missing log does not prove no failure.

## Correction and evaluation
Choose discriminating hypothesis/minimal change; assign component owner. No fashionable cache, indexes, queues, threads, GPU or dependencies. Consider invalidation, write cost, memory, energy, accessibility and errors. Preserve authorization, semantics, durability and bounds. Compare before/after under equivalent conditions; verify functional regressions. Gate by budget and observed variability. Report trade-offs across dimensions. No comparable baseline: no gain claim. No actual environment: separate static hypothesis from NOT_VERIFIED. Deliver method, samples, units, revision, sanitized profiles, hypothesis, change, result and limits. No production load/fault testing without specific authorization.
