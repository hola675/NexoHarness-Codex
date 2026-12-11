---
name: code-review
description: "Review stable changes, contracts, consumers and evidence; not a substitute for diagnosis or visual audit."
---

<!-- Version 0.4.0 | 2026-12-09 -->

# Code review

## Review an identifiable change
1. Establish base/candidate revision, diff including relevant local changes, requirements, dependencies, environment and actual authorship. Read applicable project instructions. If object changes during review, invalidate affected conclusions; prior PASS is reusable only for unchanged relevant inputs. Separate self-inspection from required independent review.
2. Trace changed entrypoints through contracts, actual state/effect authority, callers and storage. Check affected guarantees: correctness, error paths, boundary inputs, authorization, concurrency, integrity, compatibility and recovery. Inspect tests against requirements, not only line coverage. Follow actual dependencies and relevant consumers without turning bounded review into global audit.
3. Prioritize demonstrable defects: condition, expected guarantee, actual behavior, impact and evidence. Distinguish introduced regression, preexisting defect, hypothesis, missing evidence and preference. A concrete static contradiction may suffice; do not claim reproduction without execution. For material uncertainty use available authorized nonmutating checks or request focused test.
4. Finding: revision, file/symbol/line, triggering condition, affected consumer, expected/observed, contextual severity, minimal correction and verification oracle. No arbitrary finding quota or style-only blocker. Do not average mandatory failures against other strengths.
5. If assigned correction, announce builder role and exact delta, preserve unrelated work and unique tests. Required independent review cannot be self-certified by a different session/name/model. Route the stable corrected object to genuinely independent reviewer/lead as applicable; revalidate affected consumers and criteria. If independence unavailable, keep gate pending.

## Acceptance and return
Report concrete findings and reviewed scope, actual checks, missing evidence, residual risk and gate status. No findings means no actionable finding in assessed scope, not full product certification. Preserve separate inventory/change/release acceptance; do not block unrelated authorized work. No edit/stage during required read-only independent review.

Respect AGENTS.md, scope and effective permissions. Use necessary tools only; select other skills only for distinct gaps. Report evidence and limits; never fabricate execution.

## On-demand knowledge

Guarantee review, reliability, technical acceptance and quality governance. Consult [specialized reference](references/review-intelligence.md) only when relevant; read needed sections, not all references. Distinguish authorship, review and actual evidence.
