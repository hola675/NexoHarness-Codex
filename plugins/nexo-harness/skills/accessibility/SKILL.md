---
name: accessibility
description: "Implement or assess accessibility when interaction, semantics, color or layout changes materially."
---

<!-- Version 0.4.0 | 2026-12-09 -->

# Accessible interaction

- Prefer native elements, accessible names, label/control relationships and announced state.
- Verify complete keyboard flow, focus order and visibility; dialogs manage initial focus, close and focus return.
- Measure composited contrast (including transparency), not token values alone. Do not rely on color, hover or motion.
- Check zoom, reflow, long text, touch targets and reduced motion.
- Combine automated checks, manual interaction and assistive technology when available. Distinguish findings from full conformance; report unrun checks.

## Inspect and correct

Identify applicable standard/criteria and affected task, not a universal conformance claim. Inspect DOM semantics and accessibility tree where available; map visible label to accessible name, role, state, value and error association. Walk actual keyboard path from entry through task, including modal focus containment, close and return; preserve logical focus after updates.

Measure foreground against actual composited background at relevant states and gradient extremes. If contrast cannot hold, stabilize/opaque the surface rather than remove content. Check zoom/reflow, long labels, touch targets, reduced motion and forced colors where supported; use criterion-specific exceptions from the reference. Run existing automated checks and manual/assistive technology checks if available; do not install tooling by default.

Fix smallest cause in shared component, then repeat failed path and relevant consumers. Acceptance: task can be completed with applicable input methods, critical state is perceivable, focus and contrast satisfy measured criteria, and unsupported checks stay unverified. Return criterion, steps, observed/expected, evidence and residual barriers.

Respect AGENTS.md, scope and effective permissions. Use necessary tools only; select other skills only for distinct gaps. Report evidence and limits; never fabricate execution.

## On-demand knowledge

Complex interactions, composited contrast, keyboard and accessibility verification. Consult [specialized reference](references/accessible-interaction.md) only when relevant; read needed sections, not all references or routine-edit prerequisites. Mark unsupported criteria unverified.

When browser-level evidence is needed, use the existing Playwright CLI with isolated temporary profiles and synthetic fixtures; verify keyboard/focus and real state changes. Do not add axe-core or another dependency unless a demonstrated coverage gap and compatible existing test surface justify it.
