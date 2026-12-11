---
name: git-workflow
description: "Manage branches, commits, worktrees, PRs and integration for material Git operations."
---

<!-- Version 0.4.0 | 2026-12-09 -->

# Git workflow

- Verify root, branch, HEAD, state, diff and relevant remote refs; preserve others' changes and untracked files.
- Lead controls index/refs; specialists retain file ownership.
- Branch/worktree only for needed isolation or integration, with project concurrency bounded.
- Select changes explicitly; inspect staged diff, commit coherent changes with evidence. Git is detailed history; docs keep current decisions/material changes, not duplicate logs or per-commit reports.
- No destructive reset, force-push, indiscriminate cleanup or protection changes.
- Before merge: verify base, conflicts, checks and authorization. Delete branches only after verified integration and authorization.
- Uncertain publication: query ref/PR before retry.

Respect AGENTS.md and effective permissions. Report evidence and limits; no routine loading of other skills.

## Integrate changes without losing work

1. Inspect actual repository root, worktree, branch, HEAD, status, relevant staged/unstaged/untracked changes and remote ref identity. Identify ownership and active writers before changing index or refs. Do not assume a clean branch or overwrite others' files. For read-only requests do not create branches or mutate state.
2. Choose direct change on authorized branch or isolated branch/worktree when needed by independent resources or integration. Respect configured concurrency; do not switch a shared working tree under active writers. Preserve local changes without unsolicited stash/reset/cleanup. Lead coordinates index and ref writes; file ownership is not a technical lock.
3. Stage explicit owned paths, inspect staged diff and compare intended scope, including new/deleted files. Check secrets, accidental build outputs, lockfile changes and required tests. Commit coherent verified delta with accurate message; no invented author/test claim. Use Git history for details; canonical docs keep material current decisions only.
4. Before merge/push, verify target/base, candidate commit, actual diff, required checks and current authorization. If remote advanced, inspect divergence and reconcile authorized changes; never force-push or bypass branch protection. Prefer conditional ref update/fast-forward where supported; no destructive history changes. Resolve conflicts preserving each intended change and revalidate affected checks.
5. Lost response/publication uncertainty: query actual ref/PR and compare commit identity and state before any retry. Do not create duplicate PR/commit to conceal uncertainty. Delete branch/worktree only after verifying integration, uncommitted changes/consumers, ownership and authorization. Keep unrelated branches intact.

Acceptance: intended commit/diff and target ref are verified, unrelated work preserved, required gates tied to candidate, and publication/merge status reflects observed remote state. Return commit, branch, changed scope, checks and pending/conflicting items; do not claim merge or deletion from a request alone.
