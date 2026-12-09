---
name: linux-infrastructure
description: "Design and diagnose Linux services, networking, permissions and storage on authorized hosts."
---

<!-- Version 0.3.0 | 2026-12-09 -->

# Linux operations

- Confirm distribution, version, init, container/host, user and paths.
- Inspect targeted state/logs, CPU/memory/disk, permissions, DNS, routes, sockets and TLS as symptoms warrant.
- No indiscriminate sudo, firewall changes, package changes or restarts.
- Prepare minimal change; validate config before reload; retain backup and reversal path.
- Consider service unit, restart behavior, signals, health, limits and data consistency.
- Verify process, port and end-to-end operation from the correct client; record scope and recovery.

Respect AGENTS.md, scope and effective permissions. Use necessary tools only; select other skills only for distinct gaps. Report evidence and limits; never fabricate execution.

## On-demand knowledge

Linux services, networking, storage, isolation, incidents and operational recovery. Consult [specialized reference](references/linux-operations.md) only when relevant; read needed sections, not all references or routine-edit prerequisites. Mark unsupported criteria unverified.
