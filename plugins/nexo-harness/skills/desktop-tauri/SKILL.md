---
name: desktop-tauri
description: "Implement confirmed Tauri native integration, Rust, IPC, WebView and distribution."
---

<!-- Version 0.3.0 | 2026-12-09 -->

# Tauri engineering

- Inspect Cargo, lockfile, Tauri version, config and targets. For Tauri 2, verify actual APIs, capabilities and plugin permissions; do not extrapolate v1.
- Define Rust/JS boundary, serialization, command validation, authorization and errors. No broad shell/filesystem access for convenience.
- Check actual WebViews/devices, lifecycle, data paths, offline behavior and updates.
- Build on authorized toolchain/target; review dependencies, artifacts, signing and packaging.
- Proxy/TLS issues: diagnose trust chain without disabling validation.
- Report host build and target testing separately.

Respect AGENTS.md, scope and effective permissions. Use necessary tools only; select other skills only for distinct gaps. Report evidence and limits; never fabricate execution.

## On-demand knowledge

IPC, Tauri 2 capabilities, native targets, peripherals, builds and distribution. Consult [specialized reference](references/native-platforms.md) only when relevant; read needed sections, not all references or routine-edit prerequisites. Mark unsupported criteria unverified.
