---
name: git-workflow
description: "Manage branches, commits, worktrees, PRs and integration for material Git operations."
---

<!-- Version 0.6.0 | 2026-12-09 -->

# Git workflow

- Verify root, branch, HEAD, state, diff and relevant remote refs; preserve others' changes and untracked files.
- Lead controls index/refs; specialists retain file ownership.
- MAIN is the only permanent branch by default; one temporary branch per increment, maximum two active work branches beyond MAIN. Use one canonical checkout; worktrees only for explicitly authorized isolation outside the project collection.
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

## MAIN-only lifecycle

1. Preflight: verify remote identity/default branch, fetch with prune (tracking refs only), inspect local/remote branches, open PRs, worktrees, dirty/untracked state and active writers. MAIN is the integration source; fast-forward a clean local MAIN from verified origin/main (or authorized primary equivalent). At rest only MAIN should remain; reconcile older branches before a new cycle. Read-only tasks never create branches. Respect explicit project exceptions and existing protected/release refs.
2. Start one owned temporary branch from current remote MAIN for an implementation increment (e.g. work/<objective>). A second is allowed only for independent active work with distinct resources/owners. Count unique active branch identities across local and remote, not each tracking ref; integrated stale branches are cleanup debt, not permission to accumulate. At two, do not start a third; integrate or reconcile first. Specialists use assigned paths on the shared work branch unless lead justifies isolation; no per-agent branches by default.
3. Stage explicit paths, verify diff and focused tests, open/update one PR when remote integration is authorized. Verify candidate SHA, fresh base, required checks, review and conflicts. If MAIN advances, reconcile without force and rerun affected gates. Merge promptly once all applicable gates and authority hold; not on partial, failed or uncertain evidence.
4. Verify remote MAIN and PR merged status; prove exact branch tip is ancestor of MAIN (git merge-base --is-ancestor) or prove complete integration/equivalence for squash/rebase with PR and reviewed diff. A merged PR alone does not prove later branch commits integrated. Recheck remote tip, open PR dependencies, consumers, protection, ownership, active worktrees and uncommitted/untracked work. On uncertainty preserve branch; never delete exclusive work or unrelated/protected refs.
5. After verified integration and authorization, switch only clean inactive worktrees to synchronized MAIN, retire owned clean worktrees via normal git worktree remove, delete the exact integrated remote branch and safe local branch (git branch -d when ancestry permits), then fetch --prune and inspect refs. No force delete/reset/push or broad clean. For squash/rebase where safe deletion refuses, preserve and report for explicit reconciliation; do not force. Re-read MAIN and remaining refs/PRs; completed cycle ends with MAIN only unless another authorized active increment remains or a named blocker/exception is recorded. Never delete branches automatically by age/name.
6. If interrupted or merge/delete response is uncertain, inspect actual refs/PR/worktree before retrying. If permission or tooling is missing, report exact safe pending action; do not claim cleanup. Authorization for implementation plus merge/cleanup covers its ordinary steps only; does not expand scope or waive gates.

Acceptance: MAIN updated and verified; temporary branches retired only after proof of integration and safety; at most two active owned branches; no lost work; report remaining branches and reasons.

## Single Workspace lifecycle

1. Resolve the authorized project root with Git (top-level and common dir), verify normalized remote identity and current branch, and prefer the existing canonical checkout under D:/Proyectos. Do not create another checkout merely to change phase, agent, version, task or session. Do not relocate an existing root or merge unrelated repositories without authority. Read-only inventory is limited to named candidates or the authorized projects parent, not recursive disk scanning.
2. Lead assigns non-overlapping files and resources in the shared checkout; branch/index changes only after writers reconcile. A second active Git branch does not require a second local copy by default. Only if actual concurrent branch isolation is necessary and explicitly authorized, create one scoped temporary worktree outside the canonical project collection, record exact path/owner/branch and retirement criterion. Never clone per agent. Keep global tools, distribution archives and authorized backups separate from project roots.
3. Before retiring any named duplicate, verify path and ownership (no links/junctions, protected or ambiguous locations), remote identity, full refs including local-only branches/tags and stashes, integration of every intended commit, staged/unstaged changes, untracked/ignored files, nested repositories/submodules, local settings, databases, user data and necessary artifacts. Inspect metadata and hashes where sufficient; never expose secret contents. Verify active processes, open sessions, consumers and hooks/dependencies that may still reference the path. Equal HEAD or clean Git status alone does not establish equivalence. Preserve unmerged or unique material; migrate it only with authorization and verification. Unknown ownership, unexplained data or an active writer blocks retirement of that candidate only.
4. After authorized merge, fetch --prune and fast-forward the clean canonical MAIN; verify HEAD equals current remote MAIN, required tests and worktree status. For a reconciled linked worktree use ordinary git worktree remove and prune stale metadata; do not force. For a redundant standalone clone, delete only the exact reviewed directory after proving integration, safe data disposition, no consumers/writers and explicit scope/authority for removal; no wildcard, broad recursive cleanup or link traversal. If deletion is unsafe or unavailable, preserve and report it. Never delete the canonical root, unrelated projects, backups or necessary local runtime data.
5. Recheck remote and local refs, actual remaining worktrees/directories and canonical HEAD. If deletion response is uncertain, inspect the filesystem before retrying. Report retained paths and precise blockers without claiming cleanup. At rest aim for one local checkout per project and synchronized MAIN; exceptions must be explicit and temporary.
