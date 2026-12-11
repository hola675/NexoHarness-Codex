# Codex Entrypoint Policy

Use for multiple Codex instruction surfaces or first AGENTS.md.

## Canonical surface
- One root AGENTS.md as primary entrypoint: scope, source-of-truth links, hard boundaries, minimum validation and relevant skill routing.
- Nested AGENTS.md only for needed stricter subtree rules; independent policy files count toward canonical document cap. Reuse existing policy where possible.
- Filename casing is contractual; no case-only variants.

## Mirrors and pointers
- Prefer short pointer where Codex-supported surface follows canonical file.
- Avoid symlinks for Windows portability.
- Generated mirrors identify source and generation command.
- Exact-copy mirrors require byte-for-byte drift check.

## Validation
List Codex-facing instruction files; classify canonical, subtree override, symlink, generated mirror or pointer. Verify quick discovery of first-read docs, edit boundaries and minimum validation. Run existing mirror check or compare targets manually.

## Exclude
Independent duplicate rules; product secrets, credentials, private hosts or local machine assumptions; long architecture, release or operations procedures belonging in linked canonical docs.
