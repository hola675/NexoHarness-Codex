#!/usr/bin/env python3
"""Explicit user-scope PostModelRequest registration; never trust or enable capture."""
import argparse
import copy
import importlib.util
import json
import os
from pathlib import Path
import re
import shlex
import sqlite3
import sys
import uuid

SPEC = importlib.util.spec_from_file_location("own_mcp", Path(__file__).with_name("manage-own-mcp.py"))
manager = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(manager)
install = manager.install
VERSION = "0.1.1"
EVENT = "PostModelRequest"
MARKER = "NexoHarness Observability"


def unique_pairs(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate JSON key")
        result[key] = value
    return result


def parse_hooks(raw):
    obj = {"hooks": {}} if raw is None else json.loads(raw, object_pairs_hook=unique_pairs,
        parse_constant=lambda _: (_ for _ in ()).throw(ValueError("nonfinite JSON")))
    if not isinstance(obj, dict) or not isinstance(obj.get("hooks"), dict):
        raise ValueError("unsupported hooks file")
    groups = obj["hooks"].get(EVENT, [])
    if not isinstance(groups, list) or len(groups) > 64 or any(not isinstance(g, dict) for g in groups):
        raise ValueError("unsupported hook groups")
    return obj, groups


def fingerprint(group):
    return install.digest(json.dumps(group, sort_keys=True, ensure_ascii=True, separators=(",", ":")).encode("ascii"))


def classify(group, desired):
    if group == desired:
        return "CURRENT_DECLARATION"
    handlers = group.get("hooks")
    if not isinstance(handlers, list) or len(handlers) != 1 or not isinstance(handlers[0], dict):
        return "OTHER_OR_MIXED"
    h = handlers[0]
    if h.get("statusMessage") == MARKER:
        return "MANAGED_MARKER_DRIFT"
    if h.get("type") != "command":
        return "OTHER_OR_MIXED"
    # Merely a candidate; never adopt a historical command by name alone.
    commands = [h.get(k) for k in ("command", "commandWindows", "command_windows") if k in h]
    if commands and all(isinstance(c, str) and
        re.search(r"(?:observability-collector|collector)\.py", c, re.I) and
        "observability" in c.casefold() for c in commands):
        return "LEGACY_CANDIDATE"
    return "OTHER_OR_MIXED"


def make_group(executable, script, root):
    args = [str(executable), "-I", "-B", str(script), "--root", str(root), "collect"]
    if any(not value or any(ord(c) < 32 for c in value) for value in args):
        raise ValueError("invalid command argument")
    # Explicit absolute paths; PowerShell call operator for Windows.
    # Actual shell compatibility is an acceptance gate, not inferred here.
    ps = "& " + " ".join("'" + x.replace("'", "''") + "'" for x in args)
    return {"hooks": [{"type": "command", "command": shlex.join(args),
                       "commandWindows": ps, "timeout": 5, "statusMessage": MARKER}]}


def plan(raw, action, desired, expected_group=None):
    obj, groups = parse_hooks(raw)
    rows = [{"index": i, "kind": classify(g, desired), "sha256": fingerprint(g)} for i, g in enumerate(groups)]
    if action == "status":
        return raw, rows
    result = copy.deepcopy(obj)
    target = result["hooks"].setdefault(EVENT, [])
    if action == "register":
        if len(rows) == 1 and rows[0]["kind"] == "CURRENT_DECLARATION":
            return raw, rows
        if groups:
            raise ValueError("existing PostModelRequest groups require reconciliation; no duplicate registration")
        target.append(desired)
    elif action in ("replace-legacy", "remove"):
        # No mixed groups, unknown handlers or automatic adoption. Operator inspects
        # the exact single group locally before selecting its digest.
        allowed = ("LEGACY_CANDIDATE",) if action == "replace-legacy" else ("CURRENT_DECLARATION",)
        if len(rows) != 1 or rows[0]["kind"] not in allowed or rows[0]["sha256"] != expected_group:
            raise ValueError("exact eligible group fingerprint required")
        if action == "replace-legacy":
            target[0] = desired
        else:
            del result["hooks"][EVENT]
    else:
        raise ValueError("unknown action")
    after = (json.dumps(result, ensure_ascii=True, indent=2, allow_nan=False) + "\n").encode("ascii")
    if len(after) > manager.MAX_BYTES:
        raise ValueError("hook configuration bound exceeded")
    # Other events and top-level metadata remain semantically identical.
    for x in (obj, result):
        x["hooks"].pop(EVENT, None)
    if obj != result:
        raise ValueError("foreign hooks changed")
    return after, rows


def inline_hooks_present(cfg):
    """Native hooks.state is trust/enable metadata, not an executable hook source.
    Unknown keys or malformed containers remain fail-closed.
    Never edit trust state or infer trust from its presence.
    """
    if "hooks" not in cfg:
        return False
    table = cfg["hooks"]
    if not isinstance(table, dict):
        return True
    if set(table) - {"state"}:
        return True
    return "state" in table and not isinstance(table["state"], dict)


def run(action, apply=False, expect_hooks=None, expect_manifest=None, expect_config=None,
        expect_group=None, confirm_quiescent=False, confirm_private_acl=False, confirm_scope_review=False):
    home, codex = install.roots()
    state = install.checked(codex / "nexo-harness")
    lock = install.checked(state / "mcp-config.lock")
    core_lock = install.checked(state / "operation.lock")
    if lock.exists() or core_lock.exists():
        if action == "status":
            return {"status": "INTERRUPTED_OR_BUSY", "runtime": "NOT_VERIFIED"}
        raise ValueError("pending global operation")
    hooks = install.checked(codex / "hooks.json")
    config = install.checked(codex / "config.toml")
    manifest = install.checked(state / "installed.json")
    raw = manager.read_private(hooks) if hooks.exists() else None
    cfg_raw, manifest_raw = manager.read_private(config), manager.read_private(manifest)
    cfg = manager.parse(cfg_raw)
    owned = install.record_files(manifest_raw, home, codex)
    script = install.destination(install.RUNTIME_PREFIX+"tools/observability-collector.py", home, codex)
    if owned.get(install.RUNTIME_PREFIX+"tools/observability-collector.py") != install.digest(manager.read_private(script)):
        raise ValueError("collector runtime not managed or drifted")
    data = install.checked(state / "addons/observability")
    desired = make_group(Path(sys.executable).resolve(), script, data)
    after, rows = plan(raw, action, desired, expect_group)
    inline = inline_hooks_present(cfg)
    info = {"hooks_sha256": install.hash_or_none(raw), "manifest_sha256": install.digest(manifest_raw),
            "config_sha256": install.digest(cfg_raw), "groups": rows, "runtime": "NOT_VERIFIED",
            "trust": "NATIVE_REVIEW_REQUIRED", "capture_activation": False,
            "inline_hooks_present": inline,
            "native_hook_state_present": isinstance(cfg.get("hooks"), dict) and "state" in cfg["hooks"]}
    if action == "status":
        return {"status": "STATIC", **info}
    if action != "remove" and (inline or cfg.get("features", {}).get("hooks") is False
                                or cfg.get("features", {}).get("codex_hooks") is False):
        raise ValueError("inline hooks or disabled feature require native reconciliation")
    settings = manager.read_private(data / "settings.json")
    settings_obj = json.loads(settings, object_pairs_hook=unique_pairs)
    if settings_obj.get("enabled") is not False:
        raise ValueError("disable capture before changing hook")
    dbpath = install.checked(data / "metrics.sqlite3")
    if not dbpath.is_file() or dbpath.stat().st_nlink != 1:
        raise ValueError("existing metrics database required")
    db = sqlite3.connect(dbpath.as_uri()+"?mode=ro", uri=True, timeout=0.2)
    try:
        if db.execute("PRAGMA user_version").fetchone()[0] != 1:
            raise ValueError("metrics schema mismatch")
    finally:
        db.close()
    info["planned_group_sha256"] = None if action == "remove" else fingerprint(desired)
    if raw == after:
        return {"status": "UNCHANGED", **info}
    if not apply:
        return {"status": "PREVIEW", **info}
    if not (confirm_quiescent and confirm_private_acl and confirm_scope_review):
        raise ValueError("exclusive local window, private ACL and other hook sources review required")
    if (expect_hooks != (info["hooks_sha256"] or "absent") or expect_manifest != info["manifest_sha256"]
            or expect_config != info["config_sha256"]):
        raise ValueError("preview hashes changed")
    operation = uuid.uuid4().hex
    private_dir = manager.private_config_dir(state)
    backup = install.checked(private_dir / ("hooks-" + operation + ".json.bak"))
    install.write_new(lock, (json.dumps({"schema":1,"action":"observability-hook","operation":operation,
        "before_sha256":info["hooks_sha256"],"after_sha256":install.digest(after),
        "backup":backup.name if raw is not None else None,"backup_scope":"private-configuration"})+"\n").encode("ascii"))
    started = False
    try:
        if (core_lock.exists() or install.current(hooks) != raw or manager.read_private(config) != cfg_raw
                or manager.read_private(manifest) != manifest_raw or manager.read_private(data/"settings.json") != settings):
            raise ValueError("state changed")
        if raw is not None:
            manager.write_private_config(backup, raw)
        started = True
        if raw is None:
            install.transition_file(hooks, None, after, operation)
        else:
            manager.publish(hooks, raw, after, operation, private_dir)
        started = False
    finally:
        if not started:
            lock.unlink()
    return {"status":"UPDATED","hooks_sha256":install.digest(after),"backup":backup.name if raw is not None else None,
            "backup_scope":"private-configuration","trust":"NATIVE_REVIEW_REQUIRED","capture_activation":False,"runtime":"NOT_VERIFIED"}


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("action",choices=("status","register","replace-legacy","remove"))
    ap.add_argument("--apply",action="store_true")
    for flag in ("hooks","manifest","config","group"):
        ap.add_argument("--expect-"+flag+"-sha256")
    for flag in ("quiescent","private-acl","scope-review"):
        ap.add_argument("--confirm-"+flag,action="store_true")
    a=ap.parse_args()
    try:
        print(json.dumps(run(a.action,a.apply,a.expect_hooks_sha256,a.expect_manifest_sha256,a.expect_config_sha256,
            a.expect_group_sha256,a.confirm_quiescent,a.confirm_private_acl,a.confirm_scope_review),indent=2))
    except (ValueError,OSError,TypeError,KeyError,sqlite3.Error,RecursionError,manager.subprocess.SubprocessError):
        print("BLOCKED: review exact hook group, scope, capture disabled, hashes and private ACL.",file=sys.stderr)
        return 1
    return 0


if __name__=="__main__":
    raise SystemExit(main())
