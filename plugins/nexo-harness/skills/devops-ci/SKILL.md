---
name: devops-ci
description: "Design or repair CI/CD, builds, artifacts and reproducible delivery."
---

<!-- Version 0.4.0 | 2026-12-09 -->

# Build and delivery

## Construct a trustworthy pipeline
1. Inspect actual revision/tree, canonical build/test commands, target matrix, dependency manager/version, manifests, owning lockfile, toolchain, features, outputs and existing CI gates. Separate dependency resolution, download, scripts, compilation, linking, package and runtime. Reuse existing runner; no second pipeline by default.
2. Verify dependency origin, lock integrity and compatible install mode (npm ci/frozen/locked as appropriate to manager and version). Check authorized destination before install replaces files. Cache by inputs and target; cache hit does not prove correctness. No implicit download, blind lockfile rewrite, weakened TLS or shared-cache deletion.
3. Define job dependencies and revision/target-specific required gates. Parallelize independent jobs only. Apply least privilege, verified immutable action references where appropriate, and isolate untrusted PR code/artifacts/cache from secret/write jobs. Treat branch names and inputs as data, not shell code. Inspect trigger/runner trust before privileged operations.
4. Build and verify exact outputs: revision, target, version, contents, manifest, provenance and digest. Distinguish build, package, sign, clean install, upgrade and runtime. Signing/repacking changes bytes: verify final artifact and do not transfer earlier digest or test status. Promote only authorized, eligible artifact with required gates satisfied; failed/skipped/cancelled is not passed.
5. Plan transition/return with compatibility, preconditions, stop signals and prior data state; no destructive migration rollback or deleting user state to pass update. For interrupted publication/deploy, reconcile destination, identity and actual effect before safe retry. Preserve old distribution; no new identity to evade uncertain effects. Deployment/signing/publication require applicable authorization.

## Verification and return
Use existing CI/runner tools to check syntax, job conditions, permissions, actual commands, test outcomes and artifact identity. Include wrong/missing artifact, failed gate, untrusted PR, partial update and incompatible return as relevant. Report per-target observed checks and explicit NOT_RUN/BLOCKED. A green build does not prove untested installation, runtime, security or reproducibility.

Respect AGENTS.md, scope and effective permissions. Use necessary tools only; select other skills only for distinct gaps. Report evidence and limits; never fabricate execution.

## On-demand knowledge

Builds, dependencies, CI/CD, supply chain, distribution and release transitions. Consult [specialized reference](references/delivery-intelligence.md) only when relevant; read needed sections, not all references or routine-edit prerequisites. Mark unsupported criteria unverified.
