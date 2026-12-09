---
name: git-workflow
description: "Manage branches, commits, worktrees, PRs and integration for material Git operations."
---

<!-- Version 0.3.0 | 2026-12-09 -->

# Git workflow

- Verify root, branch, HEAD, state, diff and relevant remote refs; preserve others' changes and untracked files.
- Lead controls index/refs; specialists retain file ownership.
- Branch/worktree only for needed isolation or integration, with project concurrency bounded.
- Select changes explicitly; inspect staged diff, commit coherent changes with evidence. Git is detailed history; docs keep current decisions/material changes, not duplicate logs or per-commit reports.
- No destructive reset, force-push, indiscriminate cleanup or protection changes.
- Before merge: verify base, conflicts, checks and authorization. Delete branches only after verified integration and authorization.
- Uncertain publication: query ref/PR before retry.

Respect AGENTS.md and effective permissions. Report evidence and limits; no routine loading of other skills.
