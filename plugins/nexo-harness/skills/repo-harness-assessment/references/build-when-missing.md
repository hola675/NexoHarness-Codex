# Build When Missing

Use when repository lacks clear Codex harness inventory or usable AGENTS.md entrypoint.

## Equivalent artifacts
Existing entrypoints, architecture/validation docs, trackers, delivery records, reports or dashboards may satisfy roles. Record selected artifacts in Current Mapping before proposing files. Use [harness profiles](harness-profiles.json) for minimum roles by repository shape.

## Minimum files
- AGENTS.md or explicitly mapped Codex entrypoint.
- Validation command in README or focused docs/validation.md.
- Concise assessment return or existing canonical state/quality doc; no default assessment file.
- Architecture doc only if explicit boundaries needed.

## Bootstrap
1. Choose closest archetype from harness-profiles.json.
2. Inventory existing Codex instructions, docs, scripts, CI, artifacts, trackers, reports and ledgers.
3. Choose canonical Codex entrypoint; classify others per [entrypoint policy](entrypoint-policy.md).
4. Classify relevant roles present/partial/absent/intentionally omitted: entrypoint, work state, delivery evidence, contracts, validation, runtime evidence, quality.
5. Missing required role: name smallest artifact making it discoverable.
6. Return mapping, gaps and at most three next slices. Persist only material changes in existing canonical source. New file only for necessary uncovered role within ten-document cap and authorized scope.
7. Update existing README map only if canonical sources change.

## Validation
Run existing docs/structure check if requested or required by workflow; otherwise verify real file references or explicit absent roles. Each next slice names file, command or directory. Verify mirrors/pointers against entrypoint-policy.md.

## Exclude
Private URLs, credentials, account names, machine-specific paths; full platform roadmap before first small slice justified; independent copies of Codex rules; other agent-client configuration.
