---
name: codebase-navigation
description: "Locate unknown symbols, consumers and intervention points; not known searches."
---

<!-- Version 0.4.0 | 2026-12-09 -->

# Codebase navigation

- Anchor search in behavior, path, error or contract; use bounded glob/grep or available semantic search.
- Follow definitions, calls, routes, config, generation and dynamic imports. Text match is not executed flow.
- Check relevant consumers/tests; exclude dependencies/builds unless needed.
- Return paths/symbols, confirmed relationships and affected consumers; select focused tests from findings. No persistent index/map per search.
- If relationship remains uncertain, identify confirming test.

Respect AGENTS.md and effective permissions. Report evidence and limits; no routine loading of other skills.

## Trace the requested behavior

1. Anchor search in observable action, error, route, symbol or contract. Begin with scoped filename/text search or available semantic index; use existing project map to narrow. Do not read entire tree or build new index for a known path.
2. Locate definition and registration, then trace caller -> boundary -> implementation -> data/effect authority -> result consumer. Check actual import/export aliases, route/IPC registration, feature flags, generated sources and dynamic dispatch when relevant. Distinguish direct confirmed relation, possible dynamic relation and runtime observation; a text match is not execution.
3. Follow reverse consumers of proposed change and relevant tests/fixtures/config. Separate source-of-truth from generated copies; edit canonical source only when authorized. For ambiguous implementations, compare active target/config and propose smallest confirming check; no broad search when answer established.
4. Return exact verified paths/symbols and locations where available, relationship chain, candidate intervention, affected consumers and test selection. Identify excluded scope and unresolved dynamic edges if material. No invented call graph or claim that static trace proves runtime.

Acceptance: another agent can reproduce the search, locate the correct implementation and its material consumers, and select focused verification without repeating repository discovery.
