---
name: threat-modeling
description: "Model threats defensively when assets, trust or exposure change."
---

<!-- Version 0.4.0 | 2026-12-09 -->

# Threat modeling

## Derive defensive controls from actual exposure
1. Fix authorized scope, change, sensitive assets, expected operation and consequences. Trace material flows: actor/origin, trust boundary, resource, action, data/destination, effective privileges, authority and control owner. Distinguish declared permission, actual enforcement and technical isolation; internal network, worktree or delegated role is not a security boundary by itself.
2. For each changed flow ask which identity, integrity, confidentiality, availability or traceability guarantee can fail. Consider unauthorized object/tenant access, untrusted inputs, stale permissions, external tool outputs, dependency provenance, excessive capability and recovery from old state. Use STRIDE or other framework when helpful; do not create speculative catalog by quota.
3. Record threat condition, required access, potential consequence, existing control, evidence and residual uncertainty. Prioritize by plausible exposure and impact; distinguish hypothesis, observed control failure and confirmed incident. No invented exploitation probability, incident claim or severity score.
4. Derive a concrete defensive mitigation and negative oracle at actual enforcement point. Examples: synthetic actor cannot read another tenant's object/result; revoked actor remains denied after restore; untrusted document/tool content cannot change destination or permission; rejected command has no side effect. Review effective IPC/API/MCP scope and authorized data destinations; no real accounts, intrusive tests or unauthorized external access.
5. Use existing code/config inspection and authorized isolated fixtures to validate enforcement. Separate proposed, implemented, inspected and verified control. For urgent observed risk report to owner; authorized reversible containment only, preserve evidence and distinguish cause from mitigation. Route assigned implementation to secure-development; review dependencies with dependency-audit when material.

## Acceptance and return
Return affected flow, threat/condition, control location and owner, negative test/results, residual risk, blocked criterion and acceptance authority. No automatic exception, total-security claim or standards certification. If implementing mitigation, declare authorship and require separate verification when independent review is mandated.

Respect AGENTS.md, scope and effective permissions. Use necessary tools only; select other skills only for distinct gaps. Report evidence and limits; never fabricate execution.

## On-demand knowledge

Threats, security architecture, identity, privacy, infrastructure, agents/MCP, incidents and governance. Consult [specialized reference](references/threat-intelligence.md) only when relevant; read needed sections, not all references. Distinguish authorship, review and actual evidence.
