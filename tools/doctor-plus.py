#!/usr/bin/env python3
"""Explicit bounded read-only diagnostics; never starts a registered consumer."""
import argparse
import importlib.util
import json
import os
from pathlib import Path
import sqlite3
import sys

VERSION = "0.2.3"
HERE = Path(__file__).resolve().parent


def load(name, filename):
    spec = importlib.util.spec_from_file_location(name, HERE / filename)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


recovery = load("nexo_recovery", "manage-recovery.py")
manager = recovery.manager
install = manager.install
hook = load("nexo_hook", "manage-observability-hook.py")
collector = load("nexo_collector", "observability-collector.py")
center = load("nexo_center", "control-center.py")
ERRORS = (ValueError, OSError, TypeError, KeyError, sqlite3.Error, RecursionError)


def diagnose(home, codex, check_databases=False):
    state = install.checked(codex / "nexo-harness")
    rows = []

    def add(component, status, evidence, next_action):
        rows.append({"component": component, "status": status, "evidence": evidence,
                     "next_action": next_action})

    def activity_states(installed):
        """Keep file/config evidence separate from observed native runtime activity."""
        return {"installed": ("PRESENT" if installed is True else
                              "MISSING" if installed is False else "UNKNOWN"),
                "discovered": "UNKNOWN", "enabled": "UNKNOWN",
                "session_available": "UNKNOWN", "invoked": "NOT_OBSERVED",
                "executed": "NOT_OBSERVED", "verified": "NOT_OBSERVED"}

    def guarded(component, operation):
        try:
            operation()
        except ERRORS:
            add(component, "UNKNOWN", "Inspection blocked or unavailable.",
                "Inspect authorized local files; do not repair automatically.")

    def report():
        return {"schema": 1, "version": VERSION, "status": "INCOMPLETE",
                "runtime_certified": False, "scope": "explicit user-global local read-only",
                "checks": rows,
                "limitations": "Physical presence and declarations are inspected locally. Native discovery and enablement are not observable here; invocation/effect need native session evidence. No commands or data contents emitted."}

    pending = False
    for label, relative in (("core", "operation.lock"), ("configuration", "mcp-config.lock"),
                            ("capture", "addons/observability/capture-change.lock")):
        try:
            if install.checked(state / relative).exists():
                pending = True
                add(label + "-journal", "BLOCKED", "Pending operation marker.",
                    "Close writers; inspect the corresponding recovery status before changes.")
        except ERRORS:
            pending = True
            add(label + "-journal", "UNKNOWN", "Unsafe journal path.", "Reconcile path locally.")
    if pending:
        return report()

    owned = {}
    verified_runtime = set()

    def manifest_check():
        nonlocal owned
        path = state / "installed.json"
        if not install.checked(path).exists():
            add("installation", "MISSING", "Managed manifest absent.", "Use installation preview.")
            return
        owned = install.record_files(manager.read_private(path), home, codex)
        for relative in install.RUNTIME_FILES:
            key = install.RUNTIME_PREFIX + relative
            if key not in owned:
                continue
            try:
                if install.digest(manager.read_private(install.destination(key, home, codex))) == owned[key]:
                    verified_runtime.add(relative)
            except ERRORS:
                pass
        expected = set(install.RUNTIME_FILES)
        add("runtime-inventory", "CHECKED" if verified_runtime == expected else "ATTENTION",
            {"verified": len(verified_runtime), "expected": len(expected),
             "unverified": sorted(expected - verified_runtime)},
            "Verify managed source and reconcile drift before updating." if verified_runtime != expected
            else "Proceed to native acceptance; matching hashes are not execution evidence.")

    guarded("installation", manifest_check)

    def inventory_check():
        # Physical files establish presence only; Codex selection is session behavior.
        skills_root = install.checked(home / ".agents" / "skills")
        agents_root = install.checked(codex / "agents")
        skill_files = []
        if skills_root.is_dir():
            for directory in skills_root.iterdir():
                candidate = install.checked(directory / "SKILL.md")
                if candidate.is_file():
                    skill_files.append(candidate)
        agent_files = []
        if agents_root.is_dir():
            for candidate in agents_root.iterdir():
                candidate = install.checked(candidate)
                if candidate.suffix == ".toml" and candidate.is_file():
                    agent_files.append(candidate)
        add("skill-presence", "CHECKED" if skill_files else "MISSING",
            {"physical_files": len(skill_files), "activity": activity_states(bool(skill_files)),
             "discovery": "UNKNOWN",
             "enablement": "NATIVE_SELECTION_NOT_OBSERVED", "execution": "NOT_OBSERVED"},
            "Check skill selection and use in a native Codex session; file presence alone is not activation.")
        add("agent-profile-presence", "CHECKED" if agent_files else "MISSING",
            {"physical_files": len(agent_files), "activity": activity_states(bool(agent_files)),
             "discovery": "UNKNOWN",
             "availability": "NATIVE_CAPACITY_NOT_OBSERVED", "delegation": "NOT_OBSERVED"},
            "Check native agent availability and actual delegation in a task that warrants it.")
        expected_policy = owned.get("codex/AGENTS.md")
        root_instruction = install.checked(codex / "AGENTS.md")
        global_override = install.checked(codex / "AGENTS.override.md")
        present = root_instruction.is_file()
        shadowed = global_override.is_file() and global_override.stat().st_size > 0
        identity = "NOT_MANAGED"
        integrity = "NOT_MANAGED"
        if expected_policy:
            if not present:
                identity, integrity = "UNKNOWN", "MISSING"
            else:
                raw_policy = manager.read_private(root_instruction)
                if install.digest(raw_policy) != expected_policy:
                    identity, integrity = "UNKNOWN", "DRIFT"
                else:
                    integrity = "MATCH"
                    declaration = (b"## Code Coordinator \xe2\x80\x94 root execution contract" in raw_policy
                                   and b"sole engineering lead in native Default mode" in raw_policy)
                    identity = "ROOT_CODE_COORDINATOR_DECLARED" if declaration else "NOT_DECLARED"
        declared = identity == "ROOT_CODE_COORDINATOR_DECLARED"
        add("code-coordinator", "CHECKED" if declared and not shadowed else "ATTENTION",
            {"identity": identity, "policy_integrity": integrity,
             "global_instructions": "SHADOWED" if shadowed else "PRESENT" if present else "MISSING",
             "delegation_configuration": "PROMPT_POLICY_ONLY" if declared else "UNKNOWN",
             "native_profiles_installed": len(agent_files),
             "native_availability": "UNKNOWN", "delegation": "NOT_OBSERVED",
             "invocation": "NOT_OBSERVED", "verified_results": "NOT_OBSERVED"},
            "Confirm Default-mode coordination, native availability, actual delegation and verified returns in a VS Code session; static files do not prove runtime activity.")

    guarded("capability-presence", inventory_check)

    def instruction_precedence_check():
        # Codex reads a non-empty global AGENTS.override.md instead of AGENTS.md.
        override = install.checked(codex / "AGENTS.override.md")
        present = override.is_file()
        nonempty = present and override.stat().st_size > 0
        add("global-instruction-precedence", "ATTENTION" if nonempty else "CHECKED",
            {"agents_md_managed": "codex/AGENTS.md" in owned,
             "global_override_present": present,
             "global_override_nonempty": nonempty,
             "global_agents_md_effective": "SHADOWED" if nonempty else "CANDIDATE",
             "project_instructions": "NATIVE_LAYERED_DISCOVERY"},
            "Review and explicitly reconcile the global override without discarding its instructions."
            if nonempty else "Verify the global instructions in a new Codex session; file ownership alone is not session evidence.")

    guarded("global-instruction-precedence", instruction_precedence_check)
    config = None

    def config_check():
        nonlocal config
        raw = manager.read_private(codex / "config.toml")
        config = manager.parse(raw)
        add("configuration", "CHECKED", "Complete TOML syntax parsed; no values emitted.",
            "Review effective settings in Codex; do not change unrelated values.")
        for name in manager.NAMES:
            def inspect_one():
                status = manager.table_status(raw, name)
                if status in ("MANAGED_ENABLED", "MANAGED_DISABLED"):
                    table = manager.owned_block(raw, name)[1]
                    drafts = "--allow-drafts" in table["args"]
                    expected = manager.desired_table(home, codex, owned, name, table["enabled"], drafts)
                    # A different interpreter is not necessarily invalid; compare exact declaration.
                    exact = table == expected and not (name != manager.NAMES[1] and drafts)
                    add(name, "CHECKED" if exact else "ATTENTION",
                        {"declaration": status, "matches_current_interpreter_and_runtime": exact,
                         "drafts_declared": drafts,
                         "activity": activity_states(True if exact else None),
                         "native_discovery": "UNKNOWN", "enablement_declaration": status,
                         "effective_enablement": "NOT_OBSERVED",
                         "invocation": "NOT_OBSERVED", "effect": "NOT_OBSERVED"},
                        "Verify native discovery, effective enablement, invocation and result in a session." if exact else "Inspect declaration, interpreter and runtime; preview reconciliation.")
                else:
                    add(name, "MISSING" if status == "ABSENT" else "ATTENTION",
                        {"declaration": status,
                         "activity": activity_states(None)},
                        "Preview registration." if status == "ABSENT" else "Reconcile existing table; never adopt automatically.")
            guarded(name, inspect_one)

    guarded("configuration", config_check)

    def hook_check():
        path = install.checked(codex / "hooks.json")
        raw = manager.read_private(path) if path.exists() else None
        desired = hook.make_group(Path(sys.executable).resolve(),
            state / "runtime/tools/observability-collector.py", state / "addons/observability")
        _, groups = hook.plan(raw, "status", desired)
        kinds = [g["kind"] for g in groups]
        exact = kinds == ["CURRENT_DECLARATION"] and "tools/observability-collector.py" in verified_runtime
        inline = hook.inline_hooks_present(config) if isinstance(config, dict) else None
        add("observability-hook", "CHECKED" if exact and inline is False else "ATTENTION",
            {"groups": kinds, "inline_hooks_present": inline,
             "native_hook_state_present": (isinstance(config.get("hooks"), dict) and "state" in config["hooks"]) if isinstance(config, dict) else None,
             "native_trust": "NOT_CHECKED"},
            "Review native scope, trust and synthetic event receipt before capture.")

    guarded("observability-hook", hook_check)

    for component, (filename, _) in recovery.COMPONENTS.items():
        def inspect_one():
            root = state / "addons" / component
            path = install.checked(root / filename)
            if not path.exists():
                add(component + "-database", "MISSING", "Database absent.", "Review explicit initialization; do not create implicitly.")
                return
            info = recovery.inspect_db(path, component, full=check_databases)
            expected = 4 if component == "learning" else 1
            current = info["schema"] == expected
            add(component + "-database", "CHECKED" if current else "ATTENTION", info,
                "Rehearse migration on a verified copy." if not current else
                "Verify functional behavior in V1-E; integrity is not runtime acceptance.")
        guarded(component + "-database", inspect_one)

    def capture_check():
        try:
            info = collector.capture_status(state / "addons/observability")
        except ERRORS as exc:
            code = str(exc).split(":", 1)[0]
            allowed = {"SETTINGS_MISSING", "SETTINGS_INVALID_JSON", "SETTINGS_INVALID_SHAPE",
                       "SETTINGS_VERSION_OR_SCHEMA_UNSUPPORTED", "SETTINGS_SCOPE_SCHEMA_INVALID",
                       "SCOPE_ROOT_MISSING", "SCOPE_ROOT_UNAVAILABLE", "DESTINATION_UNSAFE",
                       "DESTINATION_MISSING", "DESTINATION_INVALID",
                       "METRICS_DATABASE_MISSING", "METRICS_DATABASE_UNAVAILABLE", "METRICS_SCHEMA_UNSUPPORTED",
                       "METRICS_SCHEMA_INVALID", "METRICS_DATABASE_CORRUPT"}
            if code not in allowed:
                code = "OBSERVABILITY_CHECK_FAILED"
            add("capture-settings", "ATTENTION", {"diagnostic": code, "runtime": "NOT_VERIFIED"},
                "Review the reported local declaration manually; no settings or hooks were changed.")
            return
        add("capture-settings", "CHECKED", {"declaration": info["status"],
            "allowed_root_count": info["allowed_root_count"],
            "excluded_root_count": info["excluded_root_count"], "runtime": "NOT_VERIFIED"},
            "Review private scope and native hook receipt before enabling; preserve existing settings.")

    guarded("capture-settings", capture_check)

    def graph_check():
        # Build only from the complete verified installed inventory. Never import installed code.
        if set(install.RUNTIME_FILES) != verified_runtime:
            add("control-center", "BLOCKED", "Installed runtime inventory incomplete or drifted.",
                "Reconcile installed files before launching.")
            return
        graph = center.build_graph(state / "runtime")
        add("control-center", "CHECKED", {"nodes": len(graph["nodes"]), "edges": len(graph["edges"]),
            "source_fingerprint": graph["source_fingerprint"], "runtime": "NOT_VERIFIED"},
            "Open local panel explicitly and verify navigation and closing.")

    guarded("control-center", graph_check)
    return report()


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--check-databases", action="store_true", help="explicit bounded integrity checks")
    args = ap.parse_args()
    try:
        print(json.dumps(diagnose(*install.roots(), args.check_databases), ensure_ascii=True, indent=2))
    except ERRORS:
        print(json.dumps({"status":"BLOCKED","runtime_certified":False,"checks":[]}))
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
