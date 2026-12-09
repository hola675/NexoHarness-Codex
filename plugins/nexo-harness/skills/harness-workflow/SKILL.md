---
name: harness-workflow
description: Choose a focused Codex workflow for planning, implementation, review, or verification while respecting repository rules and preserving user changes.
---

# NexoHarness workflow

Use this skill when the user asks to plan or carry out software work and the project does not already provide a more specific workflow.

## Before acting

1. Restate the requested outcome and scope internally; keep the user's language in the response.
2. Read the nearest `AGENTS.md` and the smallest set of relevant project files. Inspect the working tree before editing.
3. Check whether the repository already has a suitable workflow or capability. Do not add a second owner for the same job.
4. Separate known facts from assumptions. Ask only when a missing decision blocks safe progress; continue independent work meanwhile.

## Choose the smallest useful path

- For a small, clear change, make it directly and inspect the final diff.
- For a multi-file or architectural change, map the affected modules and dependencies, then work in reviewable slices.
- Delegate only independent work with a specific deliverable and file ownership. The coordinator integrates and verifies the result.
- Prefer local capabilities and narrow tool output. Use an external service only when the task needs it and the user has authorized its use.
- Use `context-budget` for long tasks or excessive tool output; retrieve raw detail when a filtered result could hide a decision-critical fact.
- When available, proactively dispatch independent work to the relevant native team profiles: team-atlas (architecture), team-lumen (frontend), team-nexo (backend), team-prisma (data), team-forja (platform), team-faro (research), team-veritas (quality), team-bastion (security), team-agora (documentation). Use generic nexo-scout/reviewer/worker or direct execution as fallback. Do not spawn every specialist for routine changes.
- Each assignment states objective, exclusive file ownership, dependencies, acceptance and handoff. Agents may implement and test in assigned scope; the coordinator integrates and independently checks corrected objects as needed. Limit concurrency to the existing project cap; advance to the next unblocked authorized increment without unnecessary confirmations.
- For multi-session work, update existing project roadmap/changelog or a concise state file with verified results, decisions, pending work and the next step. Do not store transcripts or secrets.

## Implementation and handoff

- Preserve unrelated user edits. Never overwrite or clean up work that is not part of the task.
- Follow repository commands and verification gates. Do not claim a check passed unless it was actually run and its output was read.
- Keep provenance, license, permissions, dependencies, and destination recorded for any third-party component added to the project.
- Keep credentials and private account state out of source files and generated artifacts.
- Summarize what changed, what evidence supports it, and what remains blocked or requires an in-app/manual action.

## Authority limits

- A discovered tool or connector does not grant permission to use it.
- Do not send messages, publish, connect accounts, change global Codex settings, or promote automated proposals without explicit authorization.
- Do not allow an observer or generated agent proposal to approve or install its own changes.

## Procedimientos especializados (v0.3.0, 2026-12-09)

Usa bajo demanda: team-routing para reparto complejo; team-task-contract para delegación no trivial; team-coordination para ejecución concurrente/dependiente; team-context-recovery para pérdida de contexto; implementation-discipline para construcción material; focused-testing para garantías y regresiones. No cargar todas por defecto ni repetir el flujo base. Si no están disponibles, aplica AGENTS.md y el mecanismo nativo. Las skills no conceden permisos.

## Selección del catálogo ampliado (v0.4.0)

Selecciona según el resultado y la incertidumbre real, no por el nombre del agente. Las skills comunes cubren dirección y ejecución; las especializadas cubren garantías del dominio; las contextuales se activan ante hechos desconocidos; las complementarias solo ante una brecha de razonamiento o eficiencia que no cubre el procedimiento principal. No cargues el catálogo completo ni encadenes skills por referencias. El flujo general ya cubre coordinación sencilla. Las descripciones nativas son la entrada de selección; consultar docs/skills-migration.md solo durante mantenimiento del harness, no como dependencia runtime.
