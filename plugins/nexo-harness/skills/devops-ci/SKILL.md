---
name: devops-ci
description: "Design or repair CI/CD, builds, artifacts and reproducible delivery."
---

<!-- Version 0.3.0 | 2026-12-09 -->

# Build and delivery

- Define host/target matrices, versions, resolved dependencies, commands, outputs and actual gates.
- Install with lockfile and identity-keyed cache; cache is not validation.
- Least privilege; keep secrets out of logs; treat untrusted PRs and external actions cautiously.
- Run builds/tests; verify artifact content, provenance and hash where applicable.
- Plan staged delivery, rollback and compatibility. Deploy only with authorization.
- Green CI proves only executed checks for that revision/environment, not untested runtime.
- Never fabricate status or bypass protections.

Respect AGENTS.md, scope and effective permissions. Use necessary tools only; select other skills only for distinct gaps. Report evidence and limits; never fabricate execution.

## On-demand knowledge

Builds, dependencies, CI/CD, supply chain, distribution and release transitions. Consult [specialized reference](references/delivery-intelligence.md) only when relevant; read needed sections, not all references or routine-edit prerequisites. Mark unsupported criteria unverified.
