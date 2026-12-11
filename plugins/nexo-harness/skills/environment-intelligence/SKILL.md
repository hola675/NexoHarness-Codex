---
name: environment-intelligence
description: "Determine effective host, permissions, resources and connectivity when uncertain."
---

<!-- Version 0.4.0 | 2026-12-09 -->

# Environment intelligence

## Discover the effective execution environment

1. Identify where execution actually occurs: host, target, shell, workspace, user scope, sandbox, available tools and relevant resources. Distinguish user's machine, remote runner, container and WSL; never infer one from another.
2. Use minimal authorized read-only diagnostics for facts that affect the task: executable resolution/version, writable scope, architecture, filesystem semantics, connectivity and capacity. Avoid broad environment dumps, credentials, private paths and unrelated settings.
3. For connectivity distinguish name resolution, proxy routing, TCP transport, TLS trust, authentication and service response. For access distinguish OS permissions, sandbox and application authorization. Choose discriminating checks; never disable controls or modify proxy/trust settings to bypass failures.
4. Adapt commands, quoting, paths, encoding and strategy to observed shell/platform and resource constraints. Use offline/local alternatives when suitable; report missing capabilities and unsupported targets rather than simulating access.
5. Reuse still-applicable observations; refresh after material change. Return current scoped facts, evidence source, blockers and next safe action. Keep sensitive operational details out of repository and avoid host inventory per turn.

Acceptance: strategy follows observed environment, unknowns are explicit, diagnostics preserve security and privacy. CI/container evidence never certifies the user's local host.

Respect AGENTS.md and effective permissions. Report evidence and limits; no routine loading of other skills.
