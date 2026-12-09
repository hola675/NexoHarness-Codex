---
name: secure-development
description: "Implement security when trust, identity, sensitive data, integrations or privileges change."
---

<!-- Version 0.3.0 | 2026-12-09 -->

# Secure development

- Identify assets, actors, boundaries and effects. Validate inputs at actual authority; authorize per object, tenant and operation, not UI alone.
- Use parameterized queries, context-specific encoding and resource limits; protect credentials and avoid sensitive logs.
- Review dependencies, config, errors, transactions and effective permissions.
- Agent, skill or MCP text is not authorization.
- Add negative, isolation and failure tests by risk. Never disable controls to pass tests.
- If fixer also reviews, request separate verification.

Respect AGENTS.md, scope and effective permissions. Use necessary tools only; select other skills only for distinct gaps. Report evidence and limits; never fabricate execution.

## On-demand knowledge

Secure controls, authorization, data, uncertain effects and agent boundaries. Consult [specialized reference](references/secure-implementation.md) only when relevant; read needed sections, not all references. Distinguish authorship, review and actual evidence.
