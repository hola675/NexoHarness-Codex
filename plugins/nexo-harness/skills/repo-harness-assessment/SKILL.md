---
name: repo-harness-assessment
description: "Assess missing or conflicting Codex repo instructions, edit boundaries and validation; not routine onboarding."
---

<!-- Adaptation version 0.2.4 | 2026-12-09 -->

# Repo harness assessment

> Adapted from `yfge/agent-harness-skills` version 0.2.0, `repo-harness-assessment`, commit `cbc6910e76cbc349bda44711f220265b62d60181`, under MIT. See `../../vendor/agent-harness-skills/LICENSE`.

## Scope and inputs

Assess Codex readiness: rule discovery, safe edits, verification and reviewable evidence. Own first assessment and AGENTS.md entrypoint decision; no configuration for other clients.

Use for readiness/gaps, AGENTS.md creation/shortening/reconciliation/diagnosis, comparison of instructions, validation, runtime evidence, state or delivery records, and choosing the smallest useful improvement. Not ordinary project discovery, navigation or implementation. Reuse state/quality/validation sources; follow canonical-project-documentation (at most ten active docs). Return mapping in current response or assigned existing document, no default assessment report.

Inputs: repository root, user scope (repo/module/docs/runtime/CI/delivery), supplied maturity target, existing instruction files and subtree overrides/mirrors/pointers.

## Assessment

1. Read root AGENTS.md, README map and current state. Consult architecture, validation commands, CI and evidence only as relevant.
2. Map existing files to entrypoint, work state, delivery evidence, contracts, validation, runtime evidence and quality before proposing artifacts.
3. Identify canonical Codex entrypoint; classify other instruction files as subtree overrides, generated mirrors, symlinks or short pointers.
4. Check useful failure evidence: logs, reports, traces, screenshots or review records linked to validation.
5. Missing required role: consult [build when missing](references/build-when-missing.md) for minimum artifact. No optional scaffolding by default.
6. Recommend at most three next steps ordered by value and risk.

## Checks

- Entrypoint: first-read docs, edit boundaries and minimal validation command quickly discoverable.
- Consistency: precedence clear; no silent mirror drift.
- Structure: source of truth, directory ownership and drift detection.
- Validation: useful local check and CI gate where appropriate.
- Evidence: failures connect to logs, traces, reports or runtime artifacts.
- Scope: small slice before broad platform/optional infrastructure.

## Concise return

Current mapping: entrypoint; subtree instructions/mirrors; work state; delivery evidence; contracts; validation; runtime evidence; quality.
Entrypoint decision: canonical file, navigation changes, drift prevention.
Gaps: up to three. Smallest useful slice: first/then/finally. Defer. Validation needed.

Do not treat test presence as harness quality proof, read only README while ignoring scripts/CI/artifacts, duplicate independent instruction rules, turn root entrypoint into encyclopedia, copy private URLs/credentials/account names/machine settings, or replace implementable next steps with wish lists.

## On-demand references

- [Entrypoint policy](references/entrypoint-policy.md): canonical instruction file or mirror behavior.
- [Build when missing](references/build-when-missing.md): required role with no existing artifact.
- [Harness profiles](references/harness-profiles.json): lightweight repository archetypes and minimal roles.
