---
name: environment-intelligence
description: "Determine effective host, permissions, resources and connectivity when uncertain."
---

<!-- Version 0.3.0 | 2026-12-09 -->

# Environment intelligence

- Identify host/target, shell, workspace, user, tools, resources and constraints relevant to task.
- Inspect exposed capabilities and minimal diagnostics; no secrets or unrelated configuration.
- Distinguish DNS, proxy, network, TLS, permissions and sandbox limits without changing controls.
- Adapt paths, commands and strategy to evidence; report unobservable facts if actual access is absent.
- Return scoped, current facts; CI environment does not prove user's environment. Reuse valid diagnostics unless material change; keep private operational data outside repository. No host inventory per turn.

Respect AGENTS.md and effective permissions. Report evidence and limits; no routine loading of other skills.
