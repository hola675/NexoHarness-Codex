---
name: technology-adaptation
description: "Verify version, API and technology compatibility when implementation depends on them."
---

<!-- Version 0.4.0 | 2026-12-09 -->

# Technology adaptation

## Establish effective compatibility

1. Identify requested capability, resolved dependency/runtime versions, host and target, build flags and effective API exposure. Read manifests/lockfiles and authorized runtime evidence; declared ranges and installed versions are not equivalent.
2. Check applicable primary documentation or source for the resolved version, signature, semantics, platform restrictions and deprecation. If only newer docs or offline cache are available, disclose mismatch; do not guess API availability.
3. Verify with smallest authorized representative compile, invocation or integration test using the actual target when possible. Distinguish compile/link success from runtime behavior; capture version, conditions and observable result. No installation or upgrade merely to inspect a candidate.
4. Prefer existing compatible mechanisms; define feature detection or fallback and degraded acceptance where needed. Propose migration only for a demonstrated gap, with consumer impact, rollback and authorization. Never silently weaken guarantees for older targets.
5. Update existing contracts and lasting tests with applicable version/target, evidence, fallback and untested combinations. Reuse PoCs; no separate compatibility report.

Acceptance: capability is supported by version-applicable evidence and an observed representative test or explicit limit; fallback preserves required behavior or blocks safely. Return compatibility, evidence, adaptation and unknown targets.

For library or service API questions, prefer the connected official documentation source when exposed and suitable. Capture the target library/version in the lookup, then compare it with the repository's resolved dependency and actual runtime. Documentation access does not establish service permission, local/remote execution, authentication, cost or compatibility; verify those independently and leave them unknown when evidence is absent.

Respect AGENTS.md and effective permissions. Report evidence and limits; no routine loading of other skills.
