#!/usr/bin/env python3
"""Install NexoHarness once for the current user, using Codex native discovery."""
import argparse
import base64
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import stat
import sys
import tomllib
import uuid

ROOT = Path(__file__).resolve().parents[1]
SKILL_ROOT = "plugins/nexo-harness/skills/"
NAME = re.compile(r"[a-z0-9][a-z0-9-]*\Z")
FILE = re.compile(r"[A-Za-z0-9._-]+\Z")
# Fixed first-party runtime inventory; no data, settings, credentials or hooks.
RUNTIME_FILES = (
    "tools/context-output.py",
    "tools/learning-ledger.py",
    "tools/observability-collector.py",
    "tools/control-center.py",
    "tools/control-center.html",
    "tools/control-review.py",
    "tools/control-live.py",
    "catalog/components.json",
    "catalog/providers.json",
    "plugins/nexo-harness/plugin.json",
    ".github/workflows/vscode-pilot-checks.yml",
    ".github/workflows/learning-addon-checks.yml",
    ".github/workflows/global-addon-candidates.yml",
    ".github/workflows/playwright-addon-checks.yml",
    "config/optional-context-output.toml",
    "config/optional-learning-mcp.toml",
    "NexoHarness.cmd",
    "tools/nexo-manager.py",
    "tools/install-codex-global.py",
    "tools/manage-own-mcp.py",
    "tools/manage-observability-hook.py",
    "tools/manage-recovery.py",
    "tools/doctor-plus.py",
)
RUNTIME_PREFIX = "codex/nexo-harness/runtime/"

def digest(data):
    return hashlib.sha256(data).hexdigest()

def checked(path):
    # Reject symlinks, junctions and other reparse points, even in ancestors.
    for item in reversed((path, *path.parents)):
        try:
            info = item.lstat()
        except FileNotFoundError:
            continue
        if stat.S_ISLNK(info.st_mode) or (
                getattr(info, "st_file_attributes", 0) &
                getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 1024)):
            raise ValueError(f"linked/reparse path refused: {item}")
        if item != path and not stat.S_ISDIR(info.st_mode):
            raise ValueError(f"non-directory ancestor: {item}")
    return path

def regular(path):
    checked(path)
    if not path.is_file():
        raise ValueError(f"expected regular file: {path}")
    return path.read_bytes()

def source(relative):
    pure = PurePosixPath(relative)
    if pure.is_absolute() or any(not FILE.fullmatch(p) or p in (".", "..") for p in pure.parts):
        raise ValueError(f"unsafe source: {relative}")
    return regular(ROOT.joinpath(*pure.parts))

def roots():
    home = Path.home()
    codex = Path(os.environ.get("CODEX_HOME") or home / ".codex")
    if not home.is_absolute() or not codex.is_absolute():
        raise ValueError("HOME and CODEX_HOME must be absolute")
    for item in (home, codex):
        if item != item.resolve() or item == Path(item.anchor):
            raise ValueError(f"use canonical non-root paths: {item}")
        checked(item)
    if not home.is_dir():
        raise ValueError("user home must exist")
    agents = home / ".agents"
    if (codex == home or codex.is_relative_to(agents) or agents.is_relative_to(codex)
            or (ROOT != codex / "nexo-harness/runtime" and
                (codex.is_relative_to(ROOT) or ROOT.is_relative_to(codex)))
            or ROOT.is_relative_to(agents) or agents.is_relative_to(ROOT)):
        raise ValueError("overlapping or repository-managed global directories")
    return home, codex

def destination(key, home, codex):
    # Manifest keys cannot address arbitrary files.
    if key.startswith(RUNTIME_PREFIX) and key[len(RUNTIME_PREFIX):] in RUNTIME_FILES:
        return checked(codex / "nexo-harness/runtime" / key[len(RUNTIME_PREFIX):])
    if key in ("codex/AGENTS.md", "codex/config.toml"):
        return checked(codex / key.split("/", 1)[1])
    if re.fullmatch(r"codex/agents/[a-z0-9][a-z0-9-]*\.toml", key):
        return checked(codex.joinpath(*key.split("/")[1:]))
    if key == "home/.agents/vendor/agent-harness-skills/LICENSE":
        return checked(home / ".agents/vendor/agent-harness-skills/LICENSE")
    parts = key.split("/")
    if (len(parts) >= 5 and parts[:3] == ["home", ".agents", "skills"]
            and NAME.fullmatch(parts[3]) and all(FILE.fullmatch(p) and p not in (".", "..") for p in parts[4:])
            and (parts[4:] == ["SKILL.md"] or
                 len(parts) == 6 and parts[4] == "references" and parts[5].endswith((".md", ".json")))):
        return checked(home.joinpath(*parts[1:]))
    raise ValueError(f"unrecognized managed path: {key}")

def plan(home, codex):
    catalog = json.loads(source("catalog/components.json"))["components"]
    ids = [row["id"] for row in catalog]
    if len(set(ids)) != len(ids):
        raise ValueError("duplicate catalog IDs")
    files = {}
    counts = {"skills": 0, "agents": 0}
    def add(key, data):
        if key in files:
            raise ValueError(f"duplicate target: {key}")
        destination(key, home, codex)
        files[key] = data
    for row in catalog:
        name, kind = row["id"], row["kind"]
        if kind not in ("skill", "agent"):
            continue
        if not NAME.fullmatch(name) or row["status"] not in ("included", "adapted") or row.get("dependencies"):
            raise ValueError(f"unreviewed portable component: {name}")
        if kind == "agent":
            path = f".codex/agents/{name}.toml"
            if row["destination"] != path or row["source"]["type"] != "first-party" or row.get("supportFiles"):
                raise ValueError(f"invalid agent: {name}")
            data = source(path)
            parsed = tomllib.loads(data.decode("utf-8"))
            if parsed.get("name") != name or not parsed.get("description") or not parsed.get("developer_instructions"):
                raise ValueError(f"invalid agent profile: {name}")
            add(f"codex/agents/{name}.toml", data)
            counts["agents"] += 1
        else:
            prefix = SKILL_ROOT + name + "/"
            if row["destination"] != prefix + "SKILL.md":
                raise ValueError(f"invalid skill: {name}")
            data = source(row["destination"])
            header = data.decode("utf-8").split("---", 2)
            if (len(header) != 3 or header[0] or not re.search(rf"^name: {name}\s*$", header[1], re.M)
                    or not re.search(r"^description:\s*\S", header[1], re.M)):
                raise ValueError(f"invalid skill metadata: {name}")
            add(f"home/.agents/skills/{name}/SKILL.md", data)
            for ref in row.get("supportFiles", []):
                if not ref.startswith(prefix):
                    raise ValueError(f"support file outside skill: {ref}")
                add(f"home/.agents/skills/{name}/" + ref[len(prefix):], source(ref))
            if row["source"]["type"] == "third-party":
                if name != "repo-harness-assessment" or row["source"].get("licenseFile") != "plugins/nexo-harness/vendor/agent-harness-skills/LICENSE":
                    raise ValueError("unreviewed third-party license mapping")
                add("home/.agents/vendor/agent-harness-skills/LICENSE", source(row["source"]["licenseFile"]))
            elif row["source"]["type"] != "first-party":
                raise ValueError(f"unreviewed source: {name}")
            counts["skills"] += 1
    if not all(counts.values()):
        raise ValueError("empty skill or agent catalog")
    for relative in RUNTIME_FILES:
        data = source(relative)
        if len(data) > 1024 * 1024:
            raise ValueError(f"runtime source exceeds bound: {relative}")
        add(RUNTIME_PREFIX + relative, data)
    counts["runtimeFiles"] = len(RUNTIME_FILES)
    preserved = []
    for key, data in (
        ("codex/AGENTS.md", source("templates/vscode/AGENTS.md")),
        ("codex/config.toml", source(".codex/config.toml")),
    ):
        target = destination(key, home, codex)
        if target.exists():
            if not target.is_file():
                raise ValueError(f"not a regular configuration file: {target}")
            preserved.append(key)
        else:
            add(key, data)
    return files, counts, preserved

def write_new(path, data):
    checked(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    checked(path)
    with path.open("xb") as handle:
        handle.write(data)
        handle.flush()
        os.fsync(handle.fileno())
    if regular(path) != data:
        raise ValueError(f"copy verification failed: {path}")

def current(path):
    checked(path)
    return regular(path) if path.exists() else None

def encoded(data):
    return None if data is None else base64.b64encode(data).decode("ascii")

def decoded(value):
    if value is None:
        return None
    if not isinstance(value, str):
        raise ValueError("invalid journal snapshot")
    return base64.b64decode(value, validate=True)

def hash_or_none(data):
    return None if data is None else digest(data)

def record_files(data, home, codex):
    if data is None:
        return {}
    record = json.loads(data)
    if (record.get("schema") != 1 or not isinstance(record.get("version"), str)
            or not isinstance(record.get("files"), dict) or not record["files"]):
        raise ValueError("invalid installation manifest")
    for key, expected in record["files"].items():
        destination(key, home, codex)
        if not isinstance(expected, str) or not re.fullmatch(r"[a-f0-9]{64}", expected):
            raise ValueError("invalid recorded digest")
    return record["files"]

def require_clean_runtime(files, owned, home, codex):
    """No adoption, untracked imports or recursive deletion in executable root."""
    if not any(key.startswith(RUNTIME_PREFIX) for key in files.keys() | owned.keys()):
        return
    root = checked(codex / "nexo-harness/runtime")
    if not root.exists():
        return
    if not root.is_dir():
        raise ValueError("runtime root is not a directory")
    allowed_dirs = {root}
    for relative in RUNTIME_FILES:
        target = root / relative
        allowed_dirs.update(p for p in target.parents if p.is_relative_to(root))
    for parent, dirs, names in os.walk(root, followlinks=False):
        for name in dirs:
            directory = checked(Path(parent) / name)
            if directory not in allowed_dirs:
                raise ValueError("unowned runtime directory requires reconciliation")
        for name in names:
            path = checked(Path(parent) / name)
            key = RUNTIME_PREFIX + path.relative_to(root).as_posix()
            if key not in owned:
                raise ValueError(f"unowned runtime file requires reconciliation: {key}")


def require_clean_skill_dirs(files, owned, home, codex):
    for key in files:
        if not key.endswith("/SKILL.md"):
            continue
        directory = destination(key, home, codex).parent
        if directory.exists():
            for parent, dirs, names in os.walk(directory, followlinks=False):
                for name in dirs + names:
                    checked(Path(parent) / name)
                for name in names:
                    item = Path(parent) / name
                    relative = "home/" + item.relative_to(home).as_posix()
                    if relative not in owned:
                        raise ValueError(f"unowned skill content requires reconciliation: {relative}")

def make_record(files):
    return (json.dumps({
        "schema": 1,
        "version": json.loads(source("plugins/nexo-harness/plugin.json"))["version"],
        "files": {key: digest(data) for key, data in sorted(files.items())},
    }, indent=2) + "\n").encode()

def stage_path(path, operation):
    return checked(path.parent / f".{path.name}.nexo-{operation}.tmp")

def transition_file(path, before, after, operation):
    actual = current(path)
    if actual not in (before, after):
        raise ValueError(f"unexpected file content; preserved: {path}")
    stage = stage_path(path, operation)
    # A complete staged snapshot from this transaction can be reused. A
    # truncated or modified stage is not guessed to be safe.
    staged = current(stage)
    if staged is not None and staged not in (before, after):
        raise ValueError(f"unexpected staging content; preserved: {stage}")
    if actual != after:
        if after is None:
            if current(path) != before:
                raise ValueError(f"file changed during transaction: {path}")
            path.unlink()
        else:
            if staged is not None and staged != after:
                stage.unlink()
                staged = None
            if staged is None:
                write_new(stage, after)
            if current(path) != before:
                raise ValueError(f"file changed during transaction: {path}")
            if before is None:
                # A hard link publishes a fully written file without replacing
                # an unowned destination. Requires a local filesystem with
                # hard-link support (e.g. NTFS); fail closed otherwise.
                os.link(stage, path)
                stage.unlink()
            else:
                os.replace(stage, path)
            if current(path) != after:
                raise ValueError(f"transaction verification failed: {path}")
    if stage.exists():
        if current(stage) not in (before, after):
            raise ValueError(f"unexpected staging content; preserved: {stage}")
        stage.unlink()

def journal_for(action, home, codex, before_manifest, after_manifest, delta):
    return {
        "schema": 1, "id": uuid.uuid4().hex, "action": action,
        "home": str(home), "codex": str(codex),
        "before": encoded(before_manifest), "after": encoded(after_manifest),
        "delta": {key: [encoded(before), encoded(after)]
                  for key, (before, after) in sorted(delta.items())},
    }

def inspect_journal(journal, home, codex):
    if (journal.get("schema") != 1 or journal.get("home") != str(home)
            or journal.get("codex") != str(codex)
            or journal.get("action") not in ("install", "update", "remove")
            or not isinstance(journal.get("id"), str)
            or not re.fullmatch(r"[a-f0-9]{32}", journal["id"])
            or not isinstance(journal.get("delta"), dict)):
        raise ValueError("invalid or foreign operation journal")
    before, after = decoded(journal["before"]), decoded(journal["after"])
    previous, desired = record_files(before, home, codex), record_files(after, home, codex)
    if ((journal["action"] == "install" and (before is not None or after is None))
            or (journal["action"] == "remove" and (before is None or after is not None))
            or (journal["action"] == "update" and (before is None or after is None))):
        raise ValueError("invalid manifest transition")
    expected = {key for key in previous.keys() | desired.keys()
                if previous.get(key) != desired.get(key)}
    if set(journal["delta"]) != expected:
        raise ValueError("journal delta does not match manifest transition")
    delta = {}
    for key, snapshots in journal["delta"].items():
        if not isinstance(snapshots, list) or len(snapshots) != 2:
            raise ValueError("invalid journal delta")
        pair = tuple(decoded(item) for item in snapshots)
        if (hash_or_none(pair[0]), hash_or_none(pair[1])) != (previous.get(key), desired.get(key)):
            raise ValueError(f"journal digest mismatch: {key}")
        delta[key] = pair
    return before, after, delta, previous, desired

def apply_journal(journal, home, codex, manifest, lock, rollback=False):
    before, after, delta, previous, desired = inspect_journal(journal, home, codex)
    operation = journal["id"]
    # Validate all observed states and staging files before any further mutation.
    for key in previous.keys() | desired.keys():
        path = destination(key, home, codex)
        if key in delta:
            pair = delta[key]
            if current(path) not in pair:
                raise ValueError(f"unexpected file content; preserved: {key}")
            staged = current(stage_path(path, operation))
            if staged is not None and staged not in pair:
                raise ValueError(f"unexpected staging content; preserved: {key}")
        elif hash_or_none(current(path)) != previous[key]:
            raise ValueError(f"unchanged managed file has drift: {key}")
    if current(manifest) not in (before, after):
        raise ValueError("installation manifest changed; preserved")
    staged_manifest = current(stage_path(manifest, operation))
    if staged_manifest is not None and staged_manifest not in (before, after):
        raise ValueError("unexpected staged manifest; preserved")
    for key, pair in sorted(delta.items()):
        transition_file(destination(key, home, codex), *(
            (pair[1], pair[0]) if rollback else pair), operation)
    transition_file(manifest, *((after, before) if rollback else (before, after)), operation)
    # Check the final generation before removing the single pending journal.
    final = previous if rollback else desired
    for key in previous.keys() | desired.keys():
        if hash_or_none(current(destination(key, home, codex))) != final.get(key):
            raise ValueError(f"final verification failed: {key}")
    if current(manifest) != (before if rollback else after):
        raise ValueError("final manifest verification failed")
    lock.unlink()

def verify_package_if_present():
    """Check extracted distribution bytes against its manifest; not publisher authentication."""
    path = checked(ROOT / "PACKAGE.json")
    if not path.exists():
        return False  # verified Git checkout remains a supported source
    if not path.is_file() or path.stat().st_size > 1024 * 1024:
        raise ValueError("invalid package manifest")
    record = json.loads(regular(path))
    hashes = record["sha256"]
    if (record["schema"] != 1 or record["runtimeCertified"] is not False
            or record.get("sourceState", "COMMITTED") not in ("COMMITTED", "WORKTREE_DIRTY")
            or not re.fullmatch(r"[0-9a-f]{40}", record["sourceCommit"])
            or not isinstance(hashes, dict) or not 1 <= len(hashes) <= 1000
            or record["counts"] != {"skill": 49, "agent": 13}):
        raise ValueError("unsupported package manifest")
    required = set(RUNTIME_FILES) | {"tools/install-codex-global.py", "templates/vscode/AGENTS.md",
                ".codex/config.toml", "catalog/components.json", "NexoHarness.cmd"}
    if not required <= hashes.keys():
        raise ValueError("incomplete package manifest")
    for relative, expected in hashes.items():
        if not isinstance(expected, str) or not re.fullmatch(r"[0-9a-f]{64}", expected):
            raise ValueError("invalid package digest")
        if digest(source(relative)) != expected:
            raise ValueError("extracted package differs from manifest: " + relative)
    if json.loads(source("plugins/nexo-harness/plugin.json"))["version"] != record["version"]:
        raise ValueError("package version mismatch")
    return True


def run(action, confirm_quiescent=False):
    home, codex = roots()
    if ROOT == codex / "nexo-harness/runtime" and action != "status":
        raise ValueError("use a verified complete source or distribution for CORE changes")
    state = checked(codex / "nexo-harness")
    manifest = checked(state / "installed.json")
    lock = checked(state / "operation.lock")
    mcp_lock = checked(state / "mcp-config.lock")
    if mcp_lock.exists():
        if action == "status":
            return {"status": "INTERRUPTED", "operation": "mcp-config", "recovery": "manual inspection required", "runtime": "NOT_RUN"}
        raise ValueError("pending MCP configuration operation; reconcile before CORE changes")
    if lock.exists():
        if action == "status":
            try:
                journal = json.loads(regular(lock))
                inspect_journal(journal, home, codex)
                return {"status": "INTERRUPTED", "operation": journal["action"],
                        "deltaFiles": len(journal["delta"]), "recovery": "resume or rollback",
                        "runtime": "NOT_RUN"}
            except (ValueError, KeyError, TypeError):
                return {"status": "INTERRUPTED", "recovery": "manual inspection required",
                        "runtime": "NOT_RUN"}
        if action not in ("resume", "rollback") or not confirm_quiescent:
            raise ValueError("pending operation; close all Codex/installer processes, inspect status, then explicitly confirm quiescence for recovery")
        journal = json.loads(regular(lock))
        apply_journal(journal, home, codex, manifest, lock, rollback=action == "rollback")
        return {"status": "ROLLED_BACK" if action == "rollback" else "RESUMED",
                "operation": journal["action"], "runtime": "NOT_RUN"}
    if action in ("resume", "rollback"):
        raise ValueError("no pending operation to recover")

    before_manifest = current(manifest)
    owned = record_files(before_manifest, home, codex)
    actual = {key: current(destination(key, home, codex)) for key in owned}
    changed = [key for key, data in actual.items() if data is not None and digest(data) != owned[key]]
    missing = [key for key, data in actual.items() if data is None]
    if action == "status":
        if before_manifest is None:
            return {"status": "NOT_MANAGED", "runtime": "NOT_RUN"}
        return {"status": "DRIFT" if changed or missing else "MANAGED",
                "runtimeFilesTracked": sum(k.startswith(RUNTIME_PREFIX) for k in owned),
                "version": json.loads(before_manifest)["version"],
                "unchanged": len(owned) - len(changed) - len(missing),
                "modified": changed, "missing": missing, "runtime": "NOT_RUN"}
    if action in ("preview", "install") and before_manifest is not None:
        raise ValueError("managed installation exists; use update-preview or update")
    if action in ("update-preview", "update", "remove") and before_manifest is None:
        raise ValueError("no managed manifest; refusing update/removal")
    if changed or missing:
        raise ValueError("managed file drift preserved; reconcile first: " + ", ".join(changed + missing))

    preserved = []
    counts = {}
    if action == "remove":
        # D1 does not manage MCP/hook registrations. Require explicit reconciliation
        # before retiring code that may still be referenced by registered consumers.
        if any(k.startswith(RUNTIME_PREFIX) for k in owned):
            config = codex / "config.toml"
            hooks = codex / "hooks.json"
            for path in (config, hooks):
                data = current(path)
                if data is not None:
                    if len(data) > 1024 * 1024:
                        raise ValueError("configuration too large; reconcile consumers before removal")
                    normalized = data.decode("utf-8").replace("\\\\", "/").replace("\\", "/").casefold()
                    if ("nexo-harness/runtime" in normalized or "nexo-context-output" in normalized
                            or "nexo-learning" in normalized):
                        raise ValueError("possible registered runtime consumer; reconcile MCP/hooks before removal")
        files = {}
        after_manifest = None
    else:
        package_verified = verify_package_if_present()
        files, counts, preserved = plan(home, codex)
        counts["packageManifestVerified"] = package_verified
        # User-owned instructions and configuration are preserved by plan().
        # Update our own unchanged AGENTS.md so policy improvements reach
        # managed installations. The preflight above rejects all drift.
        # Existing config.toml is preserved even if originally created by us.
        if "codex/config.toml" in owned:
            files["codex/config.toml"] = actual["codex/config.toml"]
        if "codex/AGENTS.md" in owned:
            files["codex/AGENTS.md"] = source("templates/vscode/AGENTS.md")
            preserved.remove("codex/AGENTS.md")
        conflicts = [key for key in files if key not in owned and destination(key, home, codex).exists()]
        if conflicts:
            raise ValueError("existing unowned files; no adoption or overwrite: " + ", ".join(conflicts))
        require_clean_skill_dirs(files, owned, home, codex)
        after_manifest = make_record(files)
    require_clean_runtime(files, owned, home, codex)
    delta = {key: (actual.get(key), files.get(key))
             for key in owned.keys() | files.keys()
             if actual.get(key) != files.get(key)}
    result = {**counts, "files": len(files), "preserved": preserved,
              "paths": sorted(files), "runtime": "NOT_RUN",
              "added": sum(old is None for old, new in delta.values()),
              "replaced": sum(old is not None and new is not None for old, new in delta.values()),
              "removed": sum(new is None for old, new in delta.values()),
              "warning": "Own runtime files use the same manifest; no MCP or hook registration, database migration or data removal. Existing config and unowned AGENTS preserved; managed AGENTS updates only after integrity check."}
    if action in ("preview", "update-preview"):
        return {**result, "status": "PREVIEW" if action == "preview" else "UPDATE_PREVIEW"}
    if before_manifest == after_manifest and not delta:
        return {**result, "status": "UNCHANGED"}
    journal = journal_for(action, home, codex, before_manifest, after_manifest, delta)
    # The lock is also the only pending journal. Written and synced before
    # changes. Recovery requires the operator to confirm no live writer.
    write_new(lock, (json.dumps(journal, indent=2) + "\n").encode())
    if mcp_lock.exists():
        raise ValueError("concurrent MCP operation detected; preserve pending journal and reconcile")
    apply_journal(journal, home, codex, manifest, lock)
    return {**result, "status": {"install": "INSTALLED", "update": "UPDATED", "remove": "REMOVED"}[action]}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("preview", "install", "status", "remove",
                                           "update-preview", "update", "resume", "rollback"))
    parser.add_argument("--confirm-quiescent", action="store_true",
                        help="confirm no Codex or installer process can still write; required for recovery")
    args = parser.parse_args()
    try:
        print(json.dumps(run(args.action, args.confirm_quiescent), indent=2))
    except (OSError, ValueError, KeyError, TypeError) as error:
        print(f"Global installation: {error}", file=sys.stderr)
        return 1
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
