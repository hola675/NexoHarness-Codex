---
name: decision-intelligence
description: "Resolve material choices among viable alternatives under uncertainty and reversibility."
---

<!-- Version 0.4.0 | 2026-12-09 -->

# Decision intelligence

## Make a bounded decision

1. State the decision, decision owner, deadline if relevant and non-negotiable constraints. Exclude infeasible or unauthorized options before comparison; preserve user-reserved choices.
2. Compare viable alternatives including retaining the current approach when relevant. Use observable criteria: outcome, cost, risk, time, compatibility and reversibility. Use sourced ranges or qualitative evidence; no arbitrary scores or false precision.
3. Identify assumptions and thresholds that would reverse the preference. Compare value of additional evidence with cost of delay; run a bounded authorized check only when it can materially change the choice.
4. Prefer a reversible step when evidence is insufficient and delay is costly, with rollback conditions. Escalate unresolved irreversible/high-impact or reserved decisions rather than silently committing them.
5. Return recommendation, rationale, viable alternative, risks, review trigger and required authority. Once accepted, update the current canonical decision and review condition; no ADR for routine choices.

Acceptance: constraints and authority are honored, preference is traceable, sensitivity and review/rollback are explicit when material. Distinguish recommendation, approved decision and executed effect.

Respect AGENTS.md and effective permissions. Report evidence and limits; no routine loading of other skills.
