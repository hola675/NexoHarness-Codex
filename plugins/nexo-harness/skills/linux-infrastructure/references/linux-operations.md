# Forja Linux Platform & Operational Resilience
Version 0.2.0 | 2026-12-09

## Platform and constraints
Identify host, distro/version, CPU/ABI, kernel/libc, shell/init, runtime, user, namespace, container/VM, mounts, resources, power, connectivity and maintenance windows. Separate declared from observed. Compare retain/adapt/replace by compatibility, isolation, resources, maintenance and recovery. Container does not automatically resolve kernel/ABI incompatibility or prove security. No imposed cloud, systemd or Docker.

## Systems and automation
Diagnose actual service state, binary, dependencies, identity and config; systemd if present: unit, drop-ins and bounded logs. Startup order does not prove readiness; active is not functional. Inspect space/inodes, I/O, memory, CPU, cgroup limits, mounts, UID/GID, ACL, MAC/sandbox controls as symptoms warrant. No chmod 777, root, disabling SELinux/AppArmor or blind log/data deletion. Existing container: verify digest, user, volume, resources, network and health; no privileged mode to hide issue.
Scripts: POSIX sh/Bash contract, quoting, exit/pipeline status; set -e does not catch all failures. Validate inputs, destination, ownership and links. No hidden effects; minimal change, backup/return, config validation and canonical source. Reload/restart per support and authorization. No generated-output edits or experimental package, mount, privilege or service changes.

## Network Intelligence
Separate process/namespace, interface, route/return, DNS, transport, proxy, TLS and application protocol; distinguish local access, transit, NAT and actual client. Ping/socket does not prove availability. Least-impact inspection; preserve security policy. Before network mutation record config, impact, owner, authorization and return. OT: authorized channels only; no out-of-scope intervention in actuators, watchdogs, interlocks or control logic.

## Resilience and incidents
Define essential functions, critical dependencies, persisted state, normal/degraded/unavailable/recovery states and return condition. Separate containment, diagnosis, mitigation, recovery and root cause. Prefer reversible action, preserve evidence, avoid unbounded retries. Minimal runbook: destination, owner, authorization, precondition, steps, postcondition, stop, return and escalation. After interruption reconcile identities/effects with Nexo/Prisma; no relaunch while prior executor can produce effect without effective protection.
After restore, verify integrity, current permissions/revocations, removals, retention, queues, uncertain operations and authority before reopening traffic/tasks. Health/readiness does not release that gate. Missing guarantee: keep affected function isolated. No physical fault induction or routine production experiments.

## Evidence
Compare pre/post, config, process, logs, dependency and functional objective. Authorized fixtures: service/network/dependency outage, insufficient disk, invalid backup, interruption and failed return by impact. Verify faithful degradation, data, absence of duplicates and recovery. Record commands/environment, observations and measured times only; NOT_RUN/BLOCKED if capability absent. Return scope, risks and recovery to Codex.
