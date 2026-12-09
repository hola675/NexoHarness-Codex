---
name: windows-powershell
description: "Build or diagnose operational PowerShell, CMD and Windows connectivity."
---

<!-- Version 0.4.0 | 2026-12-09 -->

# Windows engineering

## Build recoverable automation
1. Confirm actual Windows/architecture, shell version (Windows PowerShell 5.1 versus pwsh), .NET, user/elevation, modules, executable paths and allowed destination. If compatibility includes 5.1/CMD, avoid exclusive 7 syntax, implicit modules or downloads. Resolve executables and pass explicit arguments; never evaluate user input as code. Handle Unicode, spaces, metacharacters, encodings and native exit codes immediately; stderr alone is not a failure test.
2. Inventory canonical target, owner, prior content/version/hash, ACL, junctions/reparse points, collisions and registry view if relevant. Define precondition, action, postcondition and return for each write. Use literal paths and no writes outside scope. Preview/WhatIf must suppress every mutation, including subprocesses and dependencies. Keep installation/removal idempotent and preserve unrelated files; do not claim atomicity for multi-step changes.
3. Implement bounded operations and explicit error handling. Capture terminating/nonterminating PowerShell failures and native LASTEXITCODE independently. Verify each effect and final state. After partial failure inspect ownership, journal/backup if present, prior executor and actual effect before resume; no blind reinstall or broad cleanup. Restore only owned, verified changes with authorization.
4. For connectivity, identify actual client/process, destination, interface, DNS/resolution, route/return, TCP, proxy and TLS/application layers. Select existing Resolve-DnsName, Test-NetConnection, route/socket or protocol checks according to shell/availability. Distinguish WinHTTP, user/PAC, environment and per-process proxy; listener/open port does not prove egress. For ICS/hotspot check client gateway, DNS, forwarding, NAT, firewall and return; host proxy success is not client success. Preserve trust validation and network policy; no unauthorized elevation, global firewall/proxy/CA or route changes.
5. Apply only the minimal authorized fix with prior state and return path; test the original failed operation from correct process/client, not just a diagnostic layer.

## Verification and return
Use disposable paths/accounts when applicable. Test requested shell versions, Unicode/spaces, collision, nonzero exit, effect-free preview, repeat and partial recovery. For network diagnosis record target/process, layer, sanitized commands, pre/post evidence and functional result. No parser-only or modern-shell proof of 5.1 execution; absent environment NOT_RUN.

Respect AGENTS.md, scope and effective permissions. Use necessary tools only; select other skills only for distinct gaps. Report evidence and limits; never fabricate execution.

## On-demand knowledge

Recoverable automation, CMD/PowerShell 5.1/7, permissions, proxy, VPN, TUN and shared connectivity. Consult [specialized reference](references/windows-automation.md) only when relevant; read needed sections, not all references or routine-edit prerequisites. Mark unsupported criteria unverified.
