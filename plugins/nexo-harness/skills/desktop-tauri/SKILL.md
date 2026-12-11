---
name: desktop-tauri
description: "Implement confirmed Tauri native integration, Rust, IPC, WebView and distribution."
---

<!-- Version 0.4.0 | 2026-12-09 -->

# Tauri engineering

## Implement and verify the native boundary
1. Inspect actual manifests, lockfiles, Tauri major/version, CLI, Rust toolchain, frontend, target triple/ABI, linker, SDK and existing build commands. Distinguish Windows/WebView2, Linux/WebKitGTK and Android SDK/NDK/JDK/WebView requirements. Do not select or migrate framework without an authorized decision. No extrapolation from Tauri 1 to 2 or host build to mobile target.
2. Trace the UI action to registered Rust/native command and authority. Define typed serialization, validation, object/tenant authorization, errors and cancellation semantics. Inspect actual window/webview capabilities, plugin scopes, origins and CSP; grant only required access. Never solve a failed IPC call with wildcard permissions, arbitrary shell or broad filesystem access. Preserve uncertain-operation identity and keep expensive work off the UI thread where supported.
3. Choose platform adapters only for actual differences in paths, API, ABI, permissions or devices. Check peripheral protocol/SDK and actual device availability. Preserve data paths, app identity and pending state through suspend, close, restart and update. Missing optional device: explicit fallback, not simulated success.
4. Diagnose first failed build stage: resolution, fetch, scripts, frontend, Rust, linker, native generation, package or install. Inspect relevant sanitized error, tool/version and target. For TLS, verify effective process proxy, endpoint name, clock, CA store and chain; keep verification enabled. Use authorized cached dependencies when complete; do not blindly regenerate lockfiles, clear shared caches or install global tools.
5. Build with existing authorized scripts and target prerequisites. Check artifact format/ABI, version, manifest, dependency content, hash and signature when applicable. Distinguish installer/APK from AAB, and updater from platform signatures. Preserve old user data; coordinate schema compatibility and return. Signing, installation, publication or device changes require applicable authorization.

## Verification and return
Use available build, IPC and device tools; verify allowed/denied commands, target-specific build, install/startup, actual task, lifecycle, compatible update and failure recovery according to scope. Mock peripheral and host build are limited evidence. Return revision, commands, target matrix, artifact/digest and observed results; mark absent device/runtime NOT_RUN. Do not certify distribution from successful compilation alone.

Respect AGENTS.md, scope and effective permissions. Use necessary tools only; select other skills only for distinct gaps. Report evidence and limits; never fabricate execution.

## On-demand knowledge

IPC, Tauri 2 capabilities, native targets, peripherals, builds and distribution. Consult [specialized reference](references/native-platforms.md) only when relevant; read needed sections, not all references or routine-edit prerequisites. Mark unsupported criteria unverified.
