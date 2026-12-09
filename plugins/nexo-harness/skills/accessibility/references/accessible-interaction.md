# Accessibility — interaction and evidence

Version 0.2.0 | 2026-12-09

Web: WCAG 2.2 AA reference where applicable; check scope/exceptions. APG is pattern guidance, not certification. Source: https://www.w3.org/TR/2024/REC-WCAG22-20241212/

| Guarantee | Focused check |
|---|---|
| Name and semantics | Persistent label, name/role/value, headings, language, alternatives and state announcements. |
| Contrast | Normal text 4.5:1, large 3:1; required control/graphic information 3:1 per criterion/exceptions. Measure composited background and gradient/image extremes. |
| Keyboard and focus | Actual traversal, visible focus not entirely obscured; dialog initial focus, exit and logical return. ARIA does not implement keyboard behavior. |
| Adaptation | Text at 200%, reflow at 320 CSS px width for vertical scrolling where applicable, spacing and 24×24 CSS px target per 2.5.8 exceptions; larger when touch context needs it. |
| Input and motion | Drag alternative when required, no dangerous flashes, pause per criterion; reduced motion and forced colors where supported. |

Crystal World: stabilize surface if transparency prevents contrast; retain focus, reading and states without effects. No sole reliance on shine, color or position. Profile changes preserve order, semantics and action. Uncertain operation: announce faithful state and safe action; no retry without contract. Disabled control is not actual authorization.

Separate code analysis, accessibility tree, automation, manual/keyboard, actual screen reader and user evidence. Record criterion, environment, steps, actual/expected and impact. Zero alerts do not prove conformance; screenshot does not prove focus. No access: affected criterion NOT_RUN or NOT_VERIFIED. Reviewer edits require separate delta verification.
