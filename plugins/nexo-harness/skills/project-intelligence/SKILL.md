---
name: project-intelligence
description: "Identify an unfamiliar project's structure, maturity and conventions, or recover a known project's map when material drift or missing state makes it necessary; not routine continuation."
---

<!-- Version 0.4.1 | 2026-12-09 -->

# Project intelligence

- Confirm root, repository, branch, state and applicable AGENTS.md.
- Read existing canonical map/state before manifests, modules and tests; do not rebuild valid inventories. Distinguish documented intent from actual code/runtime.
- Map only stack, entrypoints, data authority, build and risks needed for objective.
- Preserve others' work; do not explore unrelated projects.
- Return small map with verified paths, uncertainties and next intervention.

Use at entry when the project is unfamiliar, its identity/state is unclear, or material change makes the existing map unreliable. For a known continuation with current canonical state and unchanged scope, reuse accepted evidence and inspect only the relevant boundary; do not trigger a full remap. Project discovery is bounded repository work and does not imply access to a connected index, MCP or external source.

Respect AGENTS.md and effective permissions. Report evidence and limits; no routine loading of other skills.

## Recover a usable project map

1. Identify actual root, repository/worktree, branch/revision, local changes and applicable instructions. If no Git, use observed workspace identity without inventing revision. Read canonical map/state/quality only if present; check freshness against actual artifacts. No changes during inventory unless separately assigned.
2. Trace the requested task to relevant stack, manifests/lockfiles, executable entrypoints, module boundaries, data/effect owners, consumers, build/test commands and target environment. Use currently exposed native repository tools if they are scoped to this exact project and sufficiently fresh; otherwise use bounded local directory/search/read tools. Distinguish declared design from actual code, resolved config and observed execution. Exclude generated/vendor trees unless decisive. A code index, profile or integration name alone does not establish that it is exposed or usable.
3. Identify existing conventions, reusable components, known regressions, material risks and missing capability. Do not infer framework or database authority from directory names. Verify actual import/registration/config paths for one relevant flow. Unknown/contradictory business policy goes to business-domain-intelligence; convert confirmed intent/rules into acceptance with requirements-acceptance when needed. Unknown symbol goes to codebase-navigation; environment gap to environment-intelligence. Do not load all routes.
4. Produce small task-specific map: verified paths and roles, current state/revision, relevant dependencies/authority, existing commands and next intervention. Distinguish observed from unrun build/runtime. Reuse this evidence on continuation; do not re-inventory entire project or create persistent maps by default.

Acceptance: implementer can locate the correct boundary, existing conventions, test entrypoint and remaining uncertainty without guessing or touching unrelated files.
