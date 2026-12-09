---
name: dependency-audit
description: "Audit resolved dependencies, lockfiles, licenses, provenance and vulnerabilities."
---

<!-- Version 0.3.0 | 2026-12-09 -->

# Dependency audit

- Inventory actual resolved direct/transitive versions, origin, integrity, platform and install scripts.
- Check current official advisories/licenses and applicability to actual usage. Absence of advisory does not prove safety.
- Assess permissions, maintenance and alternatives.
- Propose minimal compatible update, removal or mitigation with tests and rollback. Auditor must not automatically install or edit lockfiles.
- If authorized to fix, verify resolution, build and regressions; request separate review.

Respect AGENTS.md, scope and effective permissions. Use necessary tools only; select other skills only for distinct gaps. Report evidence and limits; never fabricate execution.

## On-demand knowledge

Provenance, vulnerabilities, licenses, SBOM/VEX, artifacts, CI and agent dependencies. Consult [specialized reference](references/supply-chain-intelligence.md) only when relevant; read needed sections, not all references. Distinguish authorship, review and actual evidence.
