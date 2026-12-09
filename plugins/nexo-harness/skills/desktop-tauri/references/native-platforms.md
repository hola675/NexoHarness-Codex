# Forja Native Desktop & Mobile Engineering
Version 0.2.0 | 2026-12-09

## Platform identity
Confirm actual Tauri/CLI/Rust/Cargo, manifests, lockfiles, plugins, frontend, target triple/ABI, linker, toolchain and SDK. Separate Windows (architecture, WebView2, MSVC where applicable), Linux (distribution, libc, WebKitGTK, dependencies), Android (minSdk, targetSdk, compileSdk, ABI, SDK/NDK/JDK, WebView, lifecycle). Check version-specific primary docs. Windows build proves neither Android nor old WebView compatibility. Constrained POS: identify actual RAM, storage, input and peripherals. No Tauri selection or framework migration without authorized decision.

## IPC and capabilities
Separate UI/native access through registered commands and typed contracts. Native side validates inputs, canonical paths, sizes, actor/scope authorization and serializable errors. Review effective custom command exposure, plugin permissions, scopes, combined window/webview capabilities, local/remote origins and CSP. Plugin permission/CSP does not replace business authorization. No arbitrary shell, broad filesystem or wildcards to fix errors. Keep expensive work off UI thread per runtime; handle cancellation/uncertain results per domain. Plugins require concrete gap, target support, license and maintenance.

## Devices and lifecycle
Platform adapters only for actual ABI, path, permission, hardware or API differences. Printers/scanners/peripherals: verify manufacturer, SDK/protocol, version and authorized access. Mock does not prove physical printing. Explicit fallback for absent optional capability; no simulated production success. Test suspend/resume, close, restart and pending-operation persistence when guarantees affected. No device configuration, permission or physical-control changes without authorization.

## Build and diagnosis
Distinguish resolution, download, scripts, frontend, Cargo, compilation, linker, native generation, packaging and installation. Identify endpoint and sanitized error; check DNS, per-process proxy, CA, clock and TLS without disabling validation or exposing credentials. Pinned lockfile does not imply available cache; offline mode requires all needed dependencies. No routine lockfile regeneration, cache deletion or toolchain reinstall. Separate local diagnosis from authorized global change.

## Native release
Identify supported format by version/target: Windows installer, Linux package, Android APK/AAB by channel (AAB not directly installable as APK). Preserve app ID, version, data paths, signing and channel. Distinguish platform/updater signatures; verify final package, provenance and digest. No key generation, signing, installation or publication without applicable authorization. Update tests: supported version, active process, lock, low storage and interruption when material. Coordinate schema/return with Prisma; no uninstall or data deletion to hide failure. Portable does not mean zero writes. Offline distribution requires prerequisites and offline test.

## Evidence
Matrix per target/version: config, frontend/Rust build, allowed/denied IPC, artifact, clean install, update, startup and functional objective. Test incompatible ABI/signature, missing dependency and recovery where relevant. Record commands, revision, artifact/hash, environment and result. Distinguish built, installed and tested; NOT_RUN/BLOCKED when device/capability absent. Builder who reviews requires separate delta verification.
