---
name: business-domain-intelligence
description: "Clarify unknown or contradictory business rules, actors, processes and invariants."
---

<!-- Version 0.4.0 | 2026-12-09 -->

# Business domain intelligence

## Reconcile business rules into observable contracts

1. Bound business activity, actors, authority, terminology, operation identity and lifecycle. Identify which source/owner decides each rule; distinguish documented policy, observed practice, example and assumption.
2. Compare applicable documents and actual behavior by scope, date and exception. Surface contradictions that affect outcomes; do not infer policy from one transaction or silently select a conflicting rule.
3. Model states/transitions, eligibility, permissions, invariants, units, currency, rounding, temporal boundaries and economic effects when relevant. Include cancellation, reversal, partial and duplicate operations as applicable. Preserve audit/authority requirements; do not invent prices, taxes or commercial terms.
4. Convert confirmed rules into valid/invalid/boundary examples and observable acceptance. Identify unresolved decisions and accountable owner; block only dependent behavior or use explicitly authorized safe fallback.
5. Update existing canonical requirements/contract and glossary with decision, scope, examples and pending questions. Provide backend, data and tests only the relevant delta; no separate business manual.

Acceptance: each material rule traces to authority or remains explicitly unresolved, examples expose prohibited and valid transitions, and implementation cannot silently change financial or policy outcomes.

Respect AGENTS.md and effective permissions. Report evidence and limits; no routine loading of other skills.
