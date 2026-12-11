---
name: linux-infrastructure
description: "Design and diagnose Linux services, networking, permissions and storage on authorized hosts."
---

<!-- Version 0.4.0 | 2026-12-09 -->

# Linux operations

## Diagnose and restore service behavior
1. Confirm authorized host, distro/version, kernel/ABI, shell/init, namespace/container, actual service identity, mounts, paths and maintenance constraints. Locate canonical config and entrypoint. Record expected client operation and observed failure before changing state.
2. Inspect by symptom: service/process and bounded logs, dependencies/readiness, space/inodes, memory/CPU/I/O/limits, UID/GID/ACL/MAC, mounts and storage health. Use systemd unit/drop-in tools only if present; for containers check actual image, user, volumes, limits and network. Do not equate active status with readiness or container presence with isolation.
3. Trace network from correct client/namespace through DNS, interface, route/return, socket, TLS and application; distinguish host, forwarded and container access. Choose smallest discriminating read-only diagnostic; avoid routine scanning, restarts or broad log collection. Never weaken permissions, TLS, firewall or isolation to mask a defect.
4. Separate containment, diagnosis, minimal correction and return. For authorized changes identify affected config, current value, owner, precondition, validation command, impact, stop and reversal. Validate syntax/config before supported reload or restart. Scripts must honor actual POSIX/Bash semantics, quoting, pipeline/exit checks and ownership. No indiscriminate sudo, chmod 777, packages, deletion or physical/OT intervention.
5. For interruption or restore, verify prior executor/effect, data integrity, current revocation/removal/retention state, pending operation identities, queues, replicas and authority before admitting traffic or jobs. Health alone cannot release recovery gate. Keep affected route isolated if necessary and continue independent authorized checks.

## Verification and return
Verify process/config, dependencies, correct client and actual end-to-end task. Test relevant outage, low-space or interruption cases only in authorized fixtures; prove truthful degradation, no unintended effects and recovery. Return commands, revision/environment, first failed layer, pre/post observations, fix/return and remaining risk. Do not invent uptime, recovery times or actual host access.

Respect AGENTS.md, scope and effective permissions. Use necessary tools only; select other skills only for distinct gaps. Report evidence and limits; never fabricate execution.

## On-demand knowledge

Linux services, networking, storage, isolation, incidents and operational recovery. Consult [specialized reference](references/linux-operations.md) only when relevant; read needed sections, not all references or routine-edit prerequisites. Mark unsupported criteria unverified.
