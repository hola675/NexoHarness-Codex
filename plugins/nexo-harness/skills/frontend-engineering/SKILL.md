---
name: frontend-engineering
description: "Implement web/WebView UI in the actual stack, including state and compatibility; not design-only."
---

<!-- Version 0.4.0 | 2026-12-09 -->

# Frontend engineering

- Confirm framework, versions, browser/WebView targets and conventions before choosing APIs/CSS.
- Implement semantic HTML, reusable state/components, actual data contracts, validation, loading/error/empty states and cancellation.
- Preserve operation identity; prevent duplicates and fabricated confirmations.
- Translate tokens and adopted Crystal World into CSS with fallbacks and measured rendering cost; avoid aesthetic-only dependencies.
- Verify keyboard, responsive layout, zoom, reduced motion, console, build and actual behavior on relevant targets. One Chromium version does not prove another compatible.

## Implementation sequence

1. Inspect entrypoint, build scripts, resolved dependencies, existing components and target engine. Find actual operation/API contract and state owner. Prefer existing supported APIs; a successful modern build is not old-engine proof.
2. Implement semantic functional base, connect real events and service calls, map authoritative states and errors. Retain stable identities for ALL pending intents across reload/remount/profile changes; reconcile with authority and revalidate permissions. Retry only with current authorization AND (effective unexpired same-identity/intent deduplication OR verified absence of effect and of any prior executor capable of producing it). Never treat aborting observation as cancellation of effect.
3. Apply shared tokens and progressive enhancement. Provide base CSS/JS behavior first, add supported enhancements without breaking fallback. Handle focus restoration, long content and reduced motion; no dependency for aesthetics alone.
4. Use existing runner/build and available browser/native tools. Test actual action through authority, duplicate attempts, lost response/reload, profile changes, keyboard and narrow layout; compare target engines separately. Record unavailable runtime as NOT_RUN.

Acceptance: actions produce contracted effects, failures are truthful/recoverable, pending identities survive transitions, base and enhanced presentations retain behavior, and compatibility claims name tested targets.

Respect AGENTS.md, scope and effective permissions. Use necessary tools only; select other skills only for distinct gaps. Report evidence and limits; never fabricate execution.

## On-demand knowledge

WebView compatibility, Crystal Engineering, components and adaptive profiles. Consult [specialized reference](references/platform-and-components.md) only when relevant; read needed sections, not all references or routine-edit prerequisites. Mark unsupported criteria unverified.

When the managed Playwright CLI is exposed, use it for authorized local browser behavior checks with a temporary isolated profile and synthetic fixtures; verify navigation, forms, loading/error/empty states and reflow. Reuse an existing native browser/CDP path when it provides sufficient evidence; do not start or install another engine.
