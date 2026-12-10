---
name: canonical-project-documentation
description: "Consolidate up to ten current canonical docs without per-phase reports; not external deliverables."
---

<!-- Version 0.5.0 | 2026-12-09 -->

# Living canonical documentation

## Rules
- At most 10 active canonical docs/project, including root README and AGENTS.md if present; fewer preferred. No ten-file template. Group related topics without monoliths. No cap evasion via appendices, subfolders, indexes, phase docs, copies or continuity files.
- One source of truth and owner/topic. Reuse existing names, paths and mechanisms; link instead of duplicate. README may be compact map, no separate index.
- Keep current state, applicable requirements/decisions, contracts, evidence and actual pending work. Replace obsolete text in place. No session diaries, completed plans, transcripts, duplicate versions or per-task reports.
- Minimal history: date/revision, change, reason if needed, impact, commit/PR/evidence link. Aim for up to five recent entries per doc or short shared log; preserve older binding decisions, audit and traceability requirements. Git holds detailed history where available. Never invent history or delete required evidence.
- Purposeful brevity: summary first, focused sections, compact tables, links to actual code/contract/test. Guideline, not hard limit: 50–150 lines; review above 200. No necessary information removed for quota. If ten-doc cap conflicts with indispensable content, consolidate without loss, report blocker and escalate exception; no unilateral eleventh active doc.
- Exclude code/config, schemas and generated artifacts with own authority, legal licenses/notices, required test evidence, third-party docs and external deliverables. No exclusion loopholes for internal duplicates. Subtree AGENTS.md with independent canonical policy counts; short pointers without duplicated content do not. Internal certification docs count; use QUALITY.md or equivalent.

## Candidate roles, not mandatory template
1. AGENTS.md — engineering/coordination rules.
2. README.md — purpose, startup, canonical map.
3. PROJECT.md — scope, requirements, business rules, acceptance.
4. ARCHITECTURE.md — structure, decisions, boundaries.
5. DATA.md — model, authority, invariants, evolution.
6. INTEGRATIONS.md — API/IPC contracts, consumers, compatibility.
7. DESIGN.md — UX, identity, tokens, accessibility.
8. QUALITY.md — strategy, guarantees, tests, internal certification, current evidence.
9. OPERATIONS.md — build, installation, config, security, recovery.
10. PROJECT-STATE.md — progress, live roadmap, blockers, next action, minimal changes.

Adapt names and combine compatible roles in small projects. No duplicate roadmap and PROJECT-STATE; if CHANGELOG is needed, integrate into short log or count among ten. Preserve legal/audit obligations.

## Procedure
1. Identify root, scope and existing internal docs; record roles, paths, owners, currency and overlaps in existing map. Not every Markdown file is canonical; newest is not necessarily true.
2. Choose sources by authority/evidence. Classify keep/update/consolidate/retirement candidate. Check links, consumers, contracts and obligations before retirement. If safe deletion unproven, use short pointer to current source and Git history, no duplicated content. Remove pointer only after confirming no consumers. No deletion, move or overwrite of others' files outside authorization. If already over ten, add none; reduce safely in increments. While blocked, report count and pending plan, not compliance.
3. Before consolidation, map each material rule, decision, contract, pending item and required evidence to a surviving source or recoverable historical revision; a live binding rule must remain discoverable without reconstructing Git history. Check known links, scripts, CI, packaging and external consumers within observable scope. Unknown consumers block destructive retirement, not safe in-place updates. Count active canonical sources by role and content, not filename; report unresolved over-budget state honestly.
4. At material increment close, update only affected sources: observed state, revision, verified guarantees, pending work, next action. Preserve identity/state of uncertain outcomes. One writer/doc; specialists supply evidence, Agora consolidates if assigned.
5. Verify count <=10, unique roles, valid links, consistency with code/contracts/CI, no stale information or secrets, minimal log and resumability. Preserve guarantees/evidence. Static review is not execution.
6. Return count, affected paths, consolidated material, evidence, blockers and next action. No separate maintenance report.

Acceptance: each material obligation has a discoverable surviving authority; required evidence and known consumers remain intact, current state agrees with observed code/CI, and count is within policy or an explicit blocker. Verify links/count using existing checks where available; do not certify unobserved runtime.

On start/resume, read instructions, map and current state; other docs only as needed. Check repository reality. Git/PR and test references are recoverable history, not bulk context. focused-testing governs test selection, consolidation and evidence; this skill governs doc location, brevity and currency.
