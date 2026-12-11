---
name: ux-product-design
description: "Design task flows, navigation and forms when task completion changes; not isolated styling."
---

<!-- Version 0.4.0 | 2026-12-09 -->

# Product interaction

- Identify user, task, context, device, constraints and acceptance; design the smallest complete flow and information hierarchy.
- Define initial, empty, loading, error, success, permission, offline and uncertain-operation states. Timeout does not imply rejection or success.
- Prevent errors, duplicates and irreversible actions; support recovery, keyboard use and feedback.
- Validate scenarios with a prototype or actual render when available.
- Crystal World: use depth and clarity to guide the task, not decoration that hides hierarchy.
- Hand off flow, states and acceptance to Lumen.

## Flow construction

1. Use existing task, actor, device, permissions and actual service contract. Identify primary action, required data, entry/return path and success evidence. If contract is missing, mark assumption or coordinate owner; do not invent backend outcomes.
2. Map each material state as event, precondition, authority, next state, visible message, allowed action and recovery. Separate form validation, local persistence, transport receipt and authoritative outcome. For uncertainty preserve every operation identity, block only its unsafe repeat and keep independent actions available.
3. Build the smallest task flow with meaningful labels, defaults, correction and confirmation proportionate to consequence. Inspect real implementation/prototype using available tools. Walk through success, invalid input, denied permission, timeout, reload and return; include keyboard and narrow viewport where applicable.

Acceptance: each critical action has a truthful result and recovery path; no fake completion, dead end, unapproved policy or loss of pending intents. Hand off transitions and actual evidence to the implementation owner; unresolved states stay explicit.

Respect AGENTS.md, scope and effective permissions. Use necessary tools only; select other skills only for distinct gaps. Report evidence and limits; never fabricate execution.

## On-demand knowledge

Flows involving persistence, latency, uncertain effects, navigation or recovery. Consult [specialized reference](references/interaction-contract.md) only when relevant; read needed sections, not all references or routine-edit prerequisites. Mark unsupported criteria unverified.

For browser flow validation, use the existing Playwright CLI with isolated temporary profiles and synthetic/local content when available; verify actual navigation, form feedback and state transitions, not screenshots alone.
