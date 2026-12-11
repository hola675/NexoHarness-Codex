# Crystal UX — interaction contract

Version 0.2.0 | 2026-12-09

Minimum brief: actor, task, context, device, frequency, essential data, risks, success and limits. Map destinations, entry, return, steps, information and action per state. Compare simplify versus preserve; fewer clicks do not prove better UX.

Material transition: prior state, event, precondition, authority, evidence, new state, allowed actions, information and recovery. Separate form, transport and operation. Applicable states: empty (not error), sending (receipt without confirmation), correctable rejection, unauthorized, offline, confirmed, uncertain, conflict, recovery. Show progress only if observable; cancelling observation does not cancel effect.

Example: booking timeout retains identity. Show pending reconciliation, block resending that intent, allow independent authorized actions. Retry only with current authorization AND (verified absence of effect and of any prior executor capable of producing it OR effective deduplication of same identity/intent). Never mint new identity to evade uncertainty. Retain ALL pending operations, not just latest; preserve across reload/profile change and revalidate authority. Never restore revoked access. UI is neither security boundary nor idempotency guarantee.

Task-oriented navigation/hierarchy; persistent labels, units, pre-error guidance, keyboard and recovery. Crystal World: focal priority, rhythm and depth guide tasks; frequent surfaces favor stable reading. Do not hide essential actions behind gestures or fake confirmation.

Evaluate completion, correction, return, interruption recovery and result discrimination. Prototype, heuristic inspection, render and human study are distinct evidence. Never invent participants. Deliver states, actions, criteria, dependencies and limits in existing contract.
