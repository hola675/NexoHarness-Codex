---
name: requirements-acceptance
description: "Define testable requirements, rules and acceptance for functional changes; not architecture."
---

<!-- Version 0.5.1 | 2026-12-09 -->

# Requirements and acceptance

- Separate objective, actors, constraints, facts, assumptions and pending decisions.
- Inspect current behavior and user evidence; do not turn hypotheses into rules.
- Resolve reversible details with explicit assumptions; ask only when material decisions cannot be inferred.
- Define scope/exclusions, positive/negative criteria and observable failure states.
- Link criteria to existing canonical requirement/contract; no per-task requirements document. Give builders/tests only the delta; accept actual effects, not activity.

Respect AGENTS.md and effective permissions. Report evidence and limits; no routine loading of other skills.

## Convert intent into an executable contract

1. Extract requested outcome, affected actor, object, context, constraints and explicit exclusions. Inspect existing rules, examples, current implementation and authoritative project sources. Separate confirmed policy from observed behavior, proposal and unresolved decision; current bug is not a requirement. For unresolved or contradictory business policy, use business-domain-intelligence when needed; this skill converts intent and rules into observable acceptance, not new commercial policy.
2. Resolve terminology, quantities, units, timing, ownership, permissions and exceptions where they affect the outcome. State reversible assumptions explicitly; ask only for a material non-inferable decision. Do not invent prices, taxes, refund rights, roles or regulatory obligations. Continue unaffected work when an assumption blocks one branch.
3. For each material criterion define initial state, actor/scope, input/event, precondition, allowed transition, expected output/effect at authority, forbidden effect and recovery. Use examples/decision tables for interacting rules; include boundaries and negative cases, not a prescribed architecture. Distinguish user-facing confirmation from technical receipt.
4. Compare proposed scope to actual consumers and existing commitments. Preserve unchanged rules; label new decisions, contradictions and exclusions. If requirement changes, identify invalidated criteria and coordinate owner/builders/tests before dependent implementation.
5. Reuse existing canonical contract or task context; hand off concise requirement delta with observable oracles, pending questions and acceptance owner. Inspect candidate against each criterion using appropriate evidence; neither design agreement nor code existence proves behavior.

Acceptance: implementer and verifier can distinguish valid, denied, failed and uncertain outcomes without inventing policy; every material requirement has an observable oracle or explicitly pending decision.
