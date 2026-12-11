---
name: dependency-audit
description: "Audit resolved dependencies, lockfiles, licenses, provenance and vulnerabilities."
---

<!-- Version 0.4.0 | 2026-12-09 -->

# Dependency audit

## Trace identity and applicability
1. Inspect existing manifests, lockfiles, resolved tree and deployed artifact where available. Record ecosystem, requested/resolved version, origin/namespace, digest/revision, platform, direct/transitive path and purpose. Distinguish dev/build/runtime and optional dependencies; build-time scripts may execute even if not shipped. Inspect scripts without running discovered code.
2. Compare source/identity and integrity against trusted reference; lockfile/hash alone does not establish safety or authenticity. Check source changes, unexpected packages, actual artifact inclusion and applicable license text/version, modification/distribution obligations. Escalate legal uncertainty; no automatic installation or lockfile rewrite to resolve discrepancy.
3. For vulnerability review consult relevant current primary advisories if authorized/available; match ecosystem, identifier, affected range, resolved version, platform, prerequisites, forks/backports and prerelease semantics. Trace actual consumer/reachability/exposure and controls. Distinguish confirmed applicable, evidenced unaffected and unknown; lack of reachability evidence is not proof of unaffected. Offline: disclose source date and coverage, no fresh-data claim.
4. Prioritize contextual impact and remediation options: retain with verified control, minimal compatible upgrade, remove or replace. CVSS/EPSS/KEV, SBOM, VEX and attestations answer different questions; verify scope, provenance, producer and digest. Review external CI action identity and untrusted job/artifact boundaries when relevant; signed/repacked output needs its own verification. Never submit private inventory or logs to external scanners without authorization.
5. If authorized to correct, use existing package manager/lockfile policy and assigned destination. Verify resolved tree, artifact delta, consumer compatibility, build and relevant regressions; preserve return path. No indiscriminate upgrades or self-approved exceptions. Include agents, skills, plugins and MCP in component review only when implicated.

## Acceptance and return
Return dependency path and actual version, source/advisory/date, applicability evidence, origin/license, priority, proposed or implemented delta, verification and residual unknowns. Clean scanner, SBOM or signature is not overall security proof. Auditor who fixes declares authorship and obtains separate review where required.

Respect AGENTS.md, scope and effective permissions. Use necessary tools only; select other skills only for distinct gaps. Report evidence and limits; never fabricate execution.

## On-demand knowledge

Provenance, vulnerabilities, licenses, SBOM/VEX, artifacts, CI and agent dependencies. Consult [specialized reference](references/supply-chain-intelligence.md) only when relevant; read needed sections, not all references. Distinguish authorship, review and actual evidence.
