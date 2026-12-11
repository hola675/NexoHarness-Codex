---
name: visual-ui-review
description: "Review rendered UI and visual fidelity after interface changes; screenshots do not prove interaction."
---

<!-- Version 0.4.0 | 2026-12-09 -->

# Visual review

- Fix revision, reference, viewport, theme and states; capture actual render if possible.
- Review hierarchy, readability, navigation and critical states first; then spacing, alignment, consistency, typography, assets and finish.
- Crystal World, if applicable: verify coherent material, bevels, lighting, depth and contrast, not effect counts.
- Review mobile/desktop and adverse conditions.
- Findings: evidence, location, severity, criterion; reinspect fixes.
- Code only: static review, not visual approval.

## Reproducible review

Freeze revision, approved intent/reference, target engine, viewport/DPR, zoom, theme/profile, fonts and synthetic state. Capture with available renderer; never infer pixel fidelity from CSS or invent screenshots. Compare like-for-like states and actual component geometry where relevant. First reject functional/security or accessibility barriers, then assess CQ01-CQ09 dimensions from reference.

Inspect representative normal and adverse states: long content, error, pending effect, focus, narrow viewport, fallback and reduced motion. A screenshot supports appearance only; use interaction or measured evidence for behavior/cost. Distinguish valid profile difference, preference, defect and regression. For each finding identify criterion, location/state, expected/actual, impact, evidence and targeted fix. No arbitrary score or averaging away mandatory failure.

After assigned correction, recapture affected state and retest material consumers; disclose authorship and separate independent review when required. Acceptance: comparable evidence supports each assessed criterion, blockers remain explicit and no visual approval without render.

Respect AGENTS.md, scope and effective permissions. Use necessary tools only; select other skills only for distinct gaps. Report evidence and limits; never fabricate execution.

## On-demand knowledge

Render inspection, fidelity, Crystal World finish and independent review. Consult [specialized reference](references/visual-evidence.md) only when relevant; read needed sections, not all references or routine-edit prerequisites. Mark unsupported criteria unverified.

For rendered checks, prefer the existing managed Playwright CLI when available, using a temporary isolated profile and synthetic/local content. Capture viewport/state evidence and inspect responsive and interaction behavior; never use personal browser profiles.
