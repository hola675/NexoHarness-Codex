#!/usr/bin/env python3
"""Install NexoHarness once for the current user, using Codex native discovery."""
import argparse
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import stat
import sys
import tomllib

ROOT = Path(__file__).resolve().parents[1]
SKILL_ROOT = "plugins/nexo-harness/skills/"
NAME = re.compile(r"[a-z0-9][a-z0-9-]*\Z")
FILE = re.compile(r"[A-Za-z0-9._-]+\Z")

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
            or codex.is_relative_to(ROOT) or ROOT.is_relative_to(codex)
            or ROOT.is_relative_to(agents) or agents.is_relative_to(ROOT)):
        raise ValueError("overlapping or repository-managed global directories")
    return home, codex

def destination(key, home, codex):
    # Manifest keys cannot address arbitrary files.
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
    preserved = []
    for key, data in (
        ("codex/AGENTS.md", source("templates/vscode/AGENTS.md").replace(
            b"(en el piloto: docs/PROJECT-STATE.md)", b"(el registro canonico de cada proyecto)")),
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

def run(action):
    home, codex = roots()
    state = checked(codex / "nexo-harness")
    manifest = checked(state / "installed.json")
    lock = checked(state / "operation.lock")
    if lock.exists() and action != "status":
        raise ValueError("previous/concurrent operation unresolved; inspect operation.lock and files before retrying")
    if action in ("preview", "install"):
        if manifest.exists():
            raise ValueError("managed installation exists; use status before removal or upgrade")
        files, counts, preserved = plan(home, codex)
        conflicts = [key for key in files if destination(key, home, codex).exists()]
        if conflicts:
            raise ValueError("existing unowned files; no adoption or overwrite: " + ", ".join(conflicts))
        # Empty directories left by a previous removal are harmless. Never mix
        # managed files with preexisting skill content or linked directories.
        for key in files:
            if key.endswith("/SKILL.md"):
                directory = destination(key, home, codex).parent
                if directory.exists():
                    for current, dirs, names in os.walk(directory, followlinks=False):
                        for child in dirs + names:
                            checked(Path(current) / child)
                        if names:
                            raise ValueError(f"existing skill directory requires reconciliation: {key}")
        record = {"schema": 1, "version": json.loads(source("plugins/nexo-harness/plugin.json"))["version"],
                  "files": {key: digest(data) for key, data in sorted(files.items())}}
        result = {"status": "PREVIEW" if action == "preview" else "INSTALLED",
                  **counts, "files": len(files), "preserved": preserved,
                  "paths": sorted(files), "runtime": "NOT_RUN",
                  "warning": "Check other installed plugins and project skills for duplicate names; existing config/AGENTS are not modified."}
        if action == "preview":
            return result
        write_new(lock, b"install in progress; inspect files and installed.json after interruption\n")
        # Fail closed: on interruption retain lock and partial files. No uncertain ownership is assumed.
        for key, data in sorted(files.items()):
            write_new(destination(key, home, codex), data)
        write_new(manifest, (json.dumps(record, indent=2) + "\n").encode())
        lock.unlink()
        return result
    if not manifest.exists():
        if action == "status":
            return {"status": "INTERRUPTED" if lock.exists() else "NOT_MANAGED", "runtime": "NOT_RUN"}
        raise ValueError("no managed manifest; refusing removal")
    record = json.loads(regular(manifest))
    if record.get("schema") != 1 or not isinstance(record.get("files"), dict) or not record["files"]:
        raise ValueError("invalid installation manifest")
    changed, missing, unchanged = [], [], []
    for key, expected in record["files"].items():
        if not isinstance(expected, str) or not re.fullmatch(r"[a-f0-9]{64}", expected):
            raise ValueError("invalid recorded digest")
        path = destination(key, home, codex)
        if not path.exists():
            missing.append(key)
        elif digest(regular(path)) != expected:
            changed.append(key)
        else:
            unchanged.append(key)
    result = {"status": "INTERRUPTED" if lock.exists() else "DRIFT" if changed or missing else "MANAGED",
              "version": record["version"], "unchanged": len(unchanged),
              "modified": changed, "missing": missing, "runtime": "NOT_RUN"}
    if action == "status":
        return result
    if changed:
        raise ValueError("modified managed files preserved; reconcile before removal: " + ", ".join(changed))
    write_new(lock, b"remove in progress; inspect manifest after interruption\n")
    for key in unchanged:
        path = destination(key, home, codex)
        if digest(regular(path)) != record["files"][key]:
            raise ValueError(f"file changed during removal: {key}")
        path.unlink()
    manifest.unlink()
    lock.unlink()
    # Do not recursively delete directories or unrelated files.
    return {**result, "status": "REMOVED", "removed": len(unchanged)}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("preview", "install", "status", "remove"))
    args = parser.parse_args()
    try:
        print(json.dumps(run(args.action), indent=2))
    except (OSError, ValueError, KeyError, TypeError) as error:
        print(f"Global installation: {error}", file=sys.stderr)
        return 1
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
