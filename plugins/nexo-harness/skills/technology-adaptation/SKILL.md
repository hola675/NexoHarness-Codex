---
name: technology-adaptation
description: "Verify version, API and technology compatibility when implementation depends on them."
---

<!-- Version 0.3.0 | 2026-12-09 -->

# Technology adaptation

- Identify resolved version, platform, target and actual capability from manifest/lockfile and environment.
- Check primary documentation for that version, signatures and current examples. Distinguish theoretical availability from effective exposure.
- Run authorized minimal API test or representative build; consider fallback and degradation.
- Adapt to existing stack; no default migration. Propose upgrade only for a concrete gap.
- Record version, evidence and untested compatibility in affected canonical contract/state. Reuse existing PoC/test; integrate only lasting guarantees into suite. No duplicate compatibility report.

Respect AGENTS.md and effective permissions. Report evidence and limits; no routine loading of other skills.
