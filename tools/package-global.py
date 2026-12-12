#!/usr/bin/env python3
"""Build a portable global installer from one committed Git revision."""
import argparse
import hashlib
import io
import json
import os
from pathlib import Path, PurePosixPath
import re
import stat
import subprocess
import sys
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parents[1]
# Include only product sources, tools, documentation and synthetic fixtures
# required to install, diagnose and test. No .git, hooks or workspace settings.
FILES = {
    "NexoHarness.cmd", "README.md", "AGENTS.md", "SPEC.md",
    "THIRD-PARTY-NOTICES.md", "CAPABILITY-MAP.md",
    ".codex/config.toml", ".agents/plugins/marketplace.json",
    "tools/install-codex-global.py", "tools/prepare-vscode-pilot.py", "tools/manage-own-mcp.py", "tests/test_own_mcp.py", "tools/manage-observability-hook.py", "tests/test_observability_hook.py", "tools/manage-recovery.py", "tests/test_recovery.py",
    "tools/nexo-manager.py", "tests/test_nexo_manager.py",
    "tools/doctor.mjs", "tools/doctor-plus.py", "tests/test_doctor_plus.py", "tools/validate-catalog.mjs",
    "tools/validate-providers.mjs", "tools/check-candidate.mjs",
    "tools/evaluate-context.mjs", "tools/summarize-codex-events.py",
    "tools/package_plugin.py", "tools/playwright-addon.py", "tests/test_playwright_addon.py",
    "tests/test_package_global.py",
    "tools/observability-collector.py", "tests/test_observability_collector.py", "tools/codebase-memory-addon.py",
    "tools/learning-ledger.py", "tests/test_learning_ledger.py", "config/optional-learning-mcp.toml", "config/optional-docs-mcp.toml", "tests/test_vscode_pilot.py",
    "tests/test_skill_inventory.py",
    "tools/context-output.py", "tests/test_context_output.py", "config/optional-context-output.toml",
    "tools/control-center.py", "tools/control-center.html", "tools/control-review.py", "tools/control-live.py", "tools/check_control_center_js.py", "tests/test_control_center.py",
    ".github/workflows/vscode-pilot-checks.yml",
    ".github/workflows/learning-addon-checks.yml",
    ".github/workflows/global-addon-candidates.yml",
    ".github/workflows/playwright-addon-checks.yml",
}
PREFIXES = (".codex/agents/", "plugins/nexo-harness/", "catalog/", "docs/",
            "templates/vscode/", "evals/vscode-pilot/", "evals/skills/",
            "evals/fixtures/", "tasks/")
SAFE_PART = re.compile(r"[A-Za-z0-9._-]+\Z")

def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT, timeout=60)

def sha(data):
    return hashlib.sha256(data).hexdigest()

def read_worktree_source(name):
    path = ROOT / Path(*PurePosixPath(name).parts)
    current = ROOT
    for part in PurePosixPath(name).parts:
        current = current / part
        try:
            info = current.lstat()
        except FileNotFoundError as exc:
            raise ValueError(f"tracked package source is missing: {name}") from exc
        if (stat.S_ISLNK(info.st_mode)
                or getattr(info, "st_file_attributes", 0) & 0x400):
            raise ValueError(f"linked worktree package source rejected: {name}")
    if not stat.S_ISREG(info.st_mode):
        raise ValueError(f"non-regular worktree package source rejected: {name}")
    return path.read_bytes()

def select(commit):
    entries = {}
    seen = set()
    for entry in git("ls-tree", "-r", "-z", commit).split(b"\0"):
        if not entry:
            continue
        meta, name = entry.split(b"\t", 1)
        mode, kind, oid = meta.decode("ascii").split()
        path = name.decode("utf-8")
        if path not in FILES and not path.startswith(PREFIXES):
            continue
        pure = PurePosixPath(path)
        if (mode not in ("100644", "100755") or kind != "blob"
                or any(not SAFE_PART.fullmatch(x) or x in (".", "..") for x in pure.parts)
                or pure.is_absolute() or path.casefold() in seen):
            raise ValueError(f"unsafe package member: {path}")
        if (pure.name.lower() in {"auth.json", "hooks.json", ".env", "mcp.json"}
                or pure.suffix.lower() in {".pem", ".key", ".sqlite", ".db", ".exe", ".dll"}
                or pure.suffix.lower() in {".pyc", ".pyo"}
                or "node_modules" in pure.parts or "__pycache__" in pure.parts):
            raise ValueError(f"unexpected sensitive or executable package member: {path}")
        seen.add(path.casefold())
        entries[path] = oid
    if not FILES <= entries.keys():
        raise ValueError(f"required sources missing: {sorted(FILES - entries.keys())}")
    return entries

def build(output, smoke):
    commit = git("rev-parse", "HEAD").decode("ascii").strip()
    entries = select(commit)
    worktree_sources = bool(git("status", "--porcelain").strip())
    if worktree_sources:
        # Smoke local edits in a disposable source snapshot; publication candidates
        # remain tied to a committed revision.
        files = {name: read_worktree_source(name) for name in entries}
        commit_label = "WORKTREE " + commit
    else:
        files = {name: git("show", f"{commit}:{name}") for name in entries}
        commit_label = commit
    version = json.loads(files["plugins/nexo-harness/plugin.json"])["version"]
    if not re.fullmatch(r"\d+\.\d+\.\d+(?:-[0-9A-Za-z.-]+)?(?:\+[0-9A-Za-z.-]+)?", version):
        raise ValueError("unexpected version")
    catalog = json.loads(files["catalog/components.json"])["components"]
    for row in catalog:
        internal_tools = {"context-evaluator": "tools/evaluate-context.mjs",
                          "candidate-intake-checker": "tools/check-candidate.mjs",
                          "plugin-packager": "tools/package_plugin.py",
                          "provider-registry-validator": "tools/validate-providers.mjs"}
        if row["kind"] == "tool":
            if (internal_tools.get(row["id"]) != row["destination"]
                    or row["source"]["type"] != "first-party"
                    or row["networkAccess"] is not False):
                raise ValueError("unreviewed internal tool")
        elif row["kind"] not in ("skill", "agent"):
            raise ValueError("base package rejects external component kinds")
        for path in [row["destination"], *row.get("supportFiles", [])]:
            if path not in files:
                raise ValueError(f"missing catalog source: {path}")
        if row["source"].get("licenseFile") and row["source"]["licenseFile"] not in files:
            raise ValueError("missing component license")
    counts = {kind: sum(row["kind"] == kind for row in catalog) for kind in ("skill", "agent")}
    if counts != {"skill": 49, "agent": 13}:
        raise ValueError("base candidate inventory changed; reconcile before packaging")
    manifest = {"schema": 1, "version": version, "channel": "installation-candidate",
                "sourceCommit": commit, "sourceState": "WORKTREE_DIRTY" if worktree_sources else "COMMITTED",
                "counts": counts, "runtimeCertified": False,
                "sha256": {name: sha(data) for name, data in sorted(files.items())}}
    files["PACKAGE.json"] = (json.dumps(manifest, indent=2) + "\n").encode()
    output.mkdir(parents=True, exist_ok=True)
    name = f"NexoHarness-Global-{version}-Windows.zip"
    final = output / name
    checksum = output / (name + ".sha256")
    if final.exists() or checksum.exists():
        raise ValueError("output exists; use a new directory")
    with tempfile.TemporaryDirectory(dir=output) as temp:
        temp = Path(temp)
        candidate = temp / name
        with zipfile.ZipFile(candidate, "w", compression=zipfile.ZIP_DEFLATED) as archive:
            for path, data in sorted(files.items()):
                info = zipfile.ZipInfo(path, date_time=(1980, 1, 1, 0, 0, 0))
                info.compress_type = zipfile.ZIP_DEFLATED
                info.create_system = 3
                info.external_attr = (stat.S_IFREG | 0o644) << 16
                archive.writestr(info, data, compresslevel=9)
        unpacked = temp / "extracted"
        unpacked.mkdir()
        with zipfile.ZipFile(candidate) as archive:
            if len(archive.namelist()) != len(files) or set(archive.namelist()) != set(files):
                raise ValueError("final archive inventory mismatch")
            for path, data in files.items():
                if archive.read(path) != data:
                    raise ValueError(f"final archive byte mismatch: {path}")
            archive.extractall(unpacked)
        if smoke:
            # Exercise the actual extracted package, including manifest rejection.
            env = dict(os.environ, HOME=str(temp / "package-verification-home"),
                       USERPROFILE=str(temp / "package-verification-home"),
                       CODEX_HOME=str(temp / "package-verification-home" / ".codex"))
            (temp / "package-verification-home").mkdir()
            command = [sys.executable, "-B", "tools/install-codex-global.py", "preview"]
            preview = subprocess.run(command, cwd=unpacked, env=env, capture_output=True, timeout=60, check=True)
            if json.loads(preview.stdout)["packageManifestVerified"] is not True:
                raise ValueError("extracted manifest was not verified")
            probe = unpacked / "tools/control-center.html"
            original = probe.read_bytes()
            try:
                probe.write_bytes(original + b"\n<!-- synthetic tamper -->\n")
                rejected = subprocess.run(command, cwd=unpacked, env=env, capture_output=True, timeout=60)
                if rejected.returncode == 0 or b"extracted package differs from manifest" not in rejected.stderr:
                    raise ValueError("tampered package was not rejected for digest mismatch")
            finally:
                probe.write_bytes(original)
            subprocess.run([sys.executable, "-B", "tests/test_control_center.py", "-v"],
                           cwd=unpacked, check=True, timeout=60)
            # Exercise the actual extracted package, using the existing suite.
            subprocess.run([sys.executable, "-B", "tests/test_vscode_pilot.py",
                            "GlobalInstallTests.test_global_preview_install_status_remove",
                            "PortablePilotTests.test_global_fixture_does_not_duplicate_capabilities", "-v"],
                           cwd=unpacked, check=True, timeout=180)
            subprocess.run(["node", "tools/doctor.mjs", "--static", "--json"],
                           cwd=unpacked, check=True, timeout=60, stdout=subprocess.DEVNULL)
            if os.name == "nt":
                home = temp / "launcher-home"
                home.mkdir()
                env = dict(os.environ, HOME=str(home), USERPROFILE=str(home),
                           CODEX_HOME=str(home / ".codex"))
                # Select explicit action so the launcher never prompts in CI.
                result = subprocess.run(["cmd.exe", "/d", "/c", "NexoHarness.cmd", "preview"],
                                        cwd=unpacked, env=env, capture_output=True,
                                        encoding="utf-8", timeout=60, check=True)
                preview = json.loads(result.stdout)
                if (preview["status"] != "PREVIEW" or preview["skills"] != 49
                        or preview["agents"] != 13 or (home / ".codex").exists()
                        or (home / ".agents").exists()):
                    raise ValueError("launcher preview failed")
        digest = sha(candidate.read_bytes())
        # Exclusive publication, never overwrite a previous artifact.
        with final.open("xb") as target:
            target.write(candidate.read_bytes())
        with checksum.open("x", encoding="ascii", newline="\n") as target:
            target.write(f"{digest}  {name}\n")
    print(json.dumps({"status": "PACKAGED", "sourceCommit": commit, "sourceState": manifest["sourceState"], "version": version,
                      "archive": name, "sha256": digest, "files": len(files),
                      "bytes": final.stat().st_size, "smoke": smoke,
                      "runtimeCertified": False}, indent=2))

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    build(args.output.resolve(), args.smoke)
