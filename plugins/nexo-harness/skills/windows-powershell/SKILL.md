---
name: windows-powershell
description: "Build or diagnose operational PowerShell, CMD and Windows connectivity."
---

<!-- Version 0.3.0 | 2026-12-09 -->

# Windows engineering

- Confirm Windows, PowerShell 5.1/7, architecture, user and paths. Use -LiteralPath and explicit arguments; respect junctions, symlinks and ACLs.
- Mutating scripts: preview/ShouldProcess where relevant, preflight and idempotent writes. Handle $ErrorActionPreference and native $LASTEXITCODE.
- No privilege escalation or global proxy/firewall/TLS changes without authorization.
- Diagnose DNS, routing, TCP, proxy and TLS by layer. Open port does not prove correct service.
- Test disposable targets, negative cases, encoding and paths with spaces; record relevant commands and outputs.

Respect AGENTS.md, scope and effective permissions. Use necessary tools only; select other skills only for distinct gaps. Report evidence and limits; never fabricate execution.

## On-demand knowledge

Recoverable automation, CMD/PowerShell 5.1/7, permissions, proxy, VPN, TUN and shared connectivity. Consult [specialized reference](references/windows-automation.md) only when relevant; read needed sections, not all references or routine-edit prerequisites. Mark unsupported criteria unverified.
