#!/usr/bin/env python3
"""Manage only the two first-party Codex MCP tables, preserving other TOML bytes."""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import re
import sqlite3
import stat
import subprocess
import sys
import tomllib
import uuid

VERSION = "0.1.0"
MAX_BYTES = 1024 * 1024
NAMES = ("nexo-context-output", "nexo-learning")
SPEC = importlib.util.spec_from_file_location("nexo_install", Path(__file__).with_name("install-codex-global.py"))
install = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(install)


def read_private(path):
    path = install.checked(path)
    info = path.stat()
    if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1 or info.st_size > MAX_BYTES:
        raise ValueError("unsafe or oversized local configuration")
    raw = path.read_bytes()
    if len(raw) != info.st_size or len(raw) > MAX_BYTES:
        raise ValueError("configuration changed while reading")
    return raw


def parse(raw):
    return tomllib.loads(raw.decode("utf-8"))


def tables(raw):
    result = parse(raw).get("mcp_servers", {})
    if not isinstance(result, dict):
        raise ValueError("MCP configuration is not a table")
    return result


def block_bytes(name, config):
    if name not in NAMES or set(config) != {"command", "args", "enabled"}:
        raise ValueError("invalid own MCP table")
    body = ("[mcp_servers." + name + "]\n"
            + "command = " + json.dumps(config["command"], ensure_ascii=False) + "\n"
            + "args = " + json.dumps(config["args"], ensure_ascii=False) + "\n"
            + "enabled = " + ("true" if config["enabled"] else "false") + "\n").encode("utf-8")
    return (b"\n# >>> NexoHarness MCP " + name.encode("ascii") + b" sha256="
            + install.digest(body).encode("ascii") + b"\n" + body
            + b"# <<< NexoHarness MCP " + name.encode("ascii") + b"\n")


def owned_block(raw, name):
    token = name.encode("ascii")
    pattern = (rb"\n# >>> NexoHarness MCP " + token + rb" sha256=([0-9a-f]{64})\n"
               + rb"(.*?)# <<< NexoHarness MCP " + token + rb"\n")
    matches = list(re.finditer(pattern, raw, flags=re.S))
    starts = raw.count(b"# >>> NexoHarness MCP " + token)
    ends = raw.count(b"# <<< NexoHarness MCP " + token)
    if not starts and not ends:
        return None
    if len(matches) != 1 or starts != 1 or ends != 1:
        raise ValueError("ambiguous or modified managed MCP marker")
    match = matches[0]
    if install.digest(match.group(2)) != match.group(1).decode("ascii"):
        raise ValueError("managed MCP block has drift")
    current = tables(raw).get(name)
    if (not isinstance(current, dict) or set(current) != {"command", "args", "enabled"}
            or type(current["enabled"]) is not bool or not isinstance(current["command"], str)
            or not isinstance(current["args"], list)
            or any(not isinstance(arg, str) for arg in current["args"])
            or block_bytes(name, current) != match.group(0)):
        raise ValueError("managed MCP table differs from its exact block")
    return match, current


def without_target(raw, name):
    obj = parse(raw)
    if isinstance(obj.get("mcp_servers"), dict):
        obj["mcp_servers"].pop(name, None)
        if not obj["mcp_servers"]:
            del obj["mcp_servers"]
    return obj


def table_status(raw, name):
    try:
        block = owned_block(raw, name)
        if block:
            return "MANAGED_ENABLED" if block[1]["enabled"] else "MANAGED_DISABLED"
        return "UNOWNED_CONFLICT" if name in tables(raw) else "ABSENT"
    except (ValueError, TypeError, KeyError):
        return "DRIFT_OR_AMBIGUOUS"


def plan_change(raw, name, action, desired=None):
    if name not in NAMES:
        raise ValueError("unknown MCP")
    old = owned_block(raw, name)
    if not old and name in tables(raw):
        raise ValueError("existing unowned MCP; no adoption")
    if action == "register":
        if old:
            return raw
        if desired is None or desired["enabled"]:
            raise ValueError("registration must be disabled")
        after = raw + block_bytes(name, desired)
    elif action in ("enable", "disable", "remove"):
        if old is None:
            if action == "remove":
                return raw
            raise ValueError("register the disabled MCP first")
        match, previous = old
        if action == "enable":
            if desired is None or not desired["enabled"]:
                raise ValueError("enabled table required")
            replacement = block_bytes(name, desired)
        elif action == "disable":
            # Disable the existing declaration without changing its paths.
            replacement = block_bytes(name, dict(previous, enabled=False))
        else:
            replacement = b""
        after = raw[:match.start()] + replacement + raw[match.end():]
    else:
        raise ValueError("invalid operation")
    if len(after) > MAX_BYTES or without_target(after, name) != without_target(raw, name):
        raise ValueError("unrelated TOML values changed")
    expected = None if action == "remove" else owned_block(after, name)
    if (action == "remove" and name in tables(after)) or (action != "remove" and not expected):
        raise ValueError("resulting table is not the expected managed block")
    return after


def desired_table(home, codex, owned, name, enabled, allow_drafts=False):
    state = codex / "nexo-harness"
    script = "tools/context-output.py" if name == NAMES[0] else "tools/learning-ledger.py"
    key = install.RUNTIME_PREFIX + script
    path = install.destination(key, home, codex)
    if key not in owned or install.digest(read_private(path)) != owned[key]:
        raise ValueError("first-party runtime script absent or has drift")
    executable = install.checked(Path(sys.executable).resolve())
    if not executable.is_file():
        raise ValueError("absolute Python executable required")
    root = install.checked(state / ("artifacts/context-output" if name == NAMES[0] else "addons/learning"))
    if enabled:
        if not root.is_dir():
            raise ValueError("explicitly prepared private data directory required")
        if name == NAMES[1]:
            dbpath = install.checked(root / "learning.sqlite3")
            if not dbpath.is_file() or dbpath.stat().st_nlink != 1:
                raise ValueError("existing learning database required")
            db = sqlite3.connect(dbpath.as_uri() + "?mode=ro", uri=True, timeout=2)
            try:
                if db.execute("PRAGMA user_version").fetchone()[0] != 4:
                    raise ValueError("explicit learning migration required before enable")
            finally:
                db.close()
    args = ["-B", str(path), "--root", str(root), "mcp"]
    if allow_drafts:
        args.append("--allow-drafts")
    return {"command": str(executable), "args": args, "enabled": enabled}


def require_private_acl(path):
    """Verify restricted access before writing sensitive bytes; fail closed."""
    path = install.checked(path)
    if os.name != "nt":
        info = path.stat()
        if info.st_uid != os.getuid() or stat.S_IMODE(info.st_mode) & 0o077:
            raise ValueError("private path has broad permissions")
        return
    # Query the actual Windows security descriptor, without shell or localized output.
    import ctypes
    from ctypes import wintypes as w

    adv = ctypes.WinDLL("advapi32", use_last_error=True)
    kernel = ctypes.WinDLL("kernel32", use_last_error=True)
    ptr = ctypes.c_void_p
    pptr = ctypes.POINTER(ptr)

    def bind(dll, name, restype, args):
        fn = getattr(dll, name)
        fn.restype = restype
        fn.argtypes = args
        return fn

    named = bind(adv, "GetNamedSecurityInfoW", w.DWORD,
                 [w.LPWSTR, w.DWORD, w.DWORD, pptr, pptr, pptr, pptr, pptr])
    get_ace = bind(adv, "GetAce", w.BOOL, [ptr, w.DWORD, pptr])
    valid_sid = bind(adv, "IsValidSid", w.BOOL, [ptr])
    sid_length = bind(adv, "GetLengthSid", w.DWORD, [ptr])
    sid_string = bind(adv, "ConvertSidToStringSidW", w.BOOL, [ptr, pptr])
    free = bind(kernel, "LocalFree", ptr, [ptr])
    current = bind(kernel, "GetCurrentProcess", w.HANDLE, [])
    open_token = bind(adv, "OpenProcessToken", w.BOOL,
                      [w.HANDLE, w.DWORD, ctypes.POINTER(w.HANDLE)])
    token_info = bind(adv, "GetTokenInformation", w.BOOL,
                      [w.HANDLE, w.DWORD, ptr, w.DWORD, ctypes.POINTER(w.DWORD)])
    close = bind(kernel, "CloseHandle", w.BOOL, [w.HANDLE])

    def sid_text(sid):
        result = ptr()
        if not sid or not valid_sid(sid) or not sid_string(sid, ctypes.byref(result)):
            raise ValueError("private path ACL not verified: INVALID_SID")
        try:
            return ctypes.wstring_at(result)
        finally:
            free(result)

    token = w.HANDLE()
    if not open_token(current(), 0x0008, ctypes.byref(token)):  # TOKEN_QUERY
        raise ctypes.WinError(ctypes.get_last_error())
    try:
        size = w.DWORD()
        token_info(token, 1, None, 0, ctypes.byref(size))  # TokenUser
        if not 0 < size.value <= 65536:
            raise ValueError("private path ACL not verified: TOKEN_SIZE")
        data = ctypes.create_string_buffer(size.value)
        if not token_info(token, 1, data, size, ctypes.byref(size)):
            raise ctypes.WinError(ctypes.get_last_error())
        me = sid_text(ctypes.cast(data, pptr)[0])  # TOKEN_USER begins with SID pointer
    finally:
        close(token)

    allowed = {me, "S-1-5-18", "S-1-5-32-544", "S-1-3-4"}
    owner, dacl, descriptor = ptr(), ptr(), ptr()
    result = named(str(path), 1, 0x00000005, ctypes.byref(owner), None,
                   ctypes.byref(dacl), None, ctypes.byref(descriptor))
    if result:
        raise ctypes.WinError(result)
    try:
        if sid_text(owner) not in allowed:
            raise ValueError("private path ACL not verified: OWNER_NOT_ALLOWED")
        if not dacl:
            raise ValueError("private path ACL not verified: NULL_DACL")
        # ACL header: revision, padding, size, ACE count, padding.
        import struct
        _, _, acl_size, count, _ = struct.unpack("<BBHHH", ctypes.string_at(dacl, 8))
        if not count or acl_size < 8:
            raise ValueError("private path ACL not verified: EMPTY_DACL")
        for index in range(count):
            ace = ptr()
            if not get_ace(dacl, index, ctypes.byref(ace)):
                raise ctypes.WinError(ctypes.get_last_error())
            kind, _, length = struct.unpack("<BBH", ctypes.string_at(ace, 4))
            # Only ordinary allow/deny ACEs are understood. Do not silently accept
            # callback, object-specific, conditional or otherwise unknown ACEs.
            if kind not in (0, 1) or length < 16 or length > acl_size:
                raise ValueError("private path ACL not verified: UNSUPPORTED_ACE")
            sid = ace.value + 8
            if not valid_sid(sid) or sid_length(sid) > length - 8:
                raise ValueError("private path ACL not verified: INVALID_ACE_SID")
            if kind == 0 and sid_text(sid) not in allowed:
                raise ValueError("private path ACL not verified: UNEXPECTED_ALLOW")
    finally:
        if descriptor:
            free(descriptor)


def private_config_dir(state):
    root = install.checked(state / "recovery")
    root.mkdir(mode=0o700, exist_ok=True)
    require_private_acl(root)
    directory = install.checked(root / "configuration")
    directory.mkdir(mode=0o700, exist_ok=True)
    require_private_acl(directory)
    return directory


def write_private_config(path, raw):
    path = install.checked(path)
    require_private_acl(path.parent)
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_BINARY", 0), 0o600)
    with os.fdopen(fd, "wb") as stream:
        require_private_acl(path)
        stream.write(raw)
        stream.flush()
        os.fsync(stream.fileno())
    if read_private(path) != raw:
        raise ValueError("private configuration verification failed")


def replace_existing(path, stage):
    if os.name == "nt":
        # ReplaceFileW preserves the replaced file's DACL; do not ignore merge errors.
        import ctypes
        from ctypes import wintypes
        replace = ctypes.WinDLL("kernel32", use_last_error=True).ReplaceFileW
        replace.argtypes = [wintypes.LPCWSTR, wintypes.LPCWSTR, wintypes.LPCWSTR,
                            wintypes.DWORD, wintypes.LPVOID, wintypes.LPVOID]
        replace.restype = wintypes.BOOL
        if not replace(str(path), str(stage), None, 0, None, None):
            raise ctypes.WinError(ctypes.get_last_error())
    else:
        os.chmod(stage, stat.S_IMODE(path.stat().st_mode))
        os.replace(stage, path)


def publish(path, before, after, operation, private_dir):
    """Atomic replacement of one file. Pending lock is retained on uncertainty."""
    stage = install.checked(private_dir / ("." + path.name + ".nexo-mcp-" + operation + ".tmp"))
    write_private_config(stage, after)
    if read_private(path) != before:
        raise ValueError("file changed during operation; reconcile pending lock")
    replace_existing(path, stage)
    if read_private(path) != after:
        raise ValueError("replacement uncertain; reconcile pending lock")


def run(action, name=None, apply=False, expect_config=None, expect_manifest=None,
        confirm_quiescent=False, confirm_private_acl=False, allow_drafts=False):
    if allow_drafts and not (action == "enable" and name == NAMES[1]):
        raise ValueError("draft opt-in only applies to Learning enable")
    if action in ("register", "enable", "disable", "remove") and name not in NAMES:
        raise ValueError("select one of the two own MCPs")
    if action in ("status", "release-config") and name is not None:
        raise ValueError("server does not apply to this operation")
    home, codex = install.roots()
    state = install.checked(codex / "nexo-harness")
    lock = install.checked(state / "mcp-config.lock")
    core_lock = install.checked(state / "operation.lock")
    if lock.exists() or core_lock.exists():
        if action == "status":
            return {"status": "INTERRUPTED_OR_BUSY", "runtime": "NOT_VERIFIED"}
        raise ValueError("pending global operation; reconcile first")
    config_path = install.checked(codex / "config.toml")
    manifest_path = install.checked(state / "installed.json")
    raw, manifest = read_private(config_path), read_private(manifest_path)
    owned = install.record_files(manifest, home, codex)
    parse(raw)
    config_sha, manifest_sha = install.digest(raw), install.digest(manifest)
    info = {"config_sha256": config_sha, "manifest_sha256": manifest_sha,
            "config_ownership": "CORE_MANAGED" if "codex/config.toml" in owned else "USER_MANAGED",
            "servers": {n: table_status(raw, n) for n in NAMES},
            "runtime": "NOT_VERIFIED"}
    if action == "status":
        return {"status": "STATIC", **info}
    if action == "release-config":
        if "codex/config.toml" not in owned:
            return {"status": "UNCHANGED", **info}
        # Explicitly release ownership, never adopt edited settings or overwrite config.
        record = json.loads(manifest)
        del record["files"]["codex/config.toml"]
        if not record["files"]:
            raise ValueError("cannot release the last managed file")
        after = (json.dumps(record, indent=2) + "\n").encode("utf-8")
        target, before = manifest_path, manifest
        info["prior_config_drift"] = config_sha != owned["codex/config.toml"]
        info["notice"] = "Configuration bytes preserved. CORE will no longer own or remove config.toml."
    else:
        if "codex/config.toml" in owned:
            raise ValueError("release CORE ownership of config explicitly first; no config bytes will change")
        desired = (desired_table(home, codex, owned, name, action == "enable", allow_drafts)
                   if action in ("register", "enable") else None)
        after = plan_change(raw, name, action, desired)
        target, before = config_path, raw
        info["server"] = name
        info["planned_state"] = table_status(after, name)
    info["action"] = action
    if before == after:
        return {"status": "UNCHANGED", **info}
    if not apply:
        return {"status": "PREVIEW", **info}
    if not confirm_quiescent or not confirm_private_acl:
        raise ValueError("confirm exclusive local window and private ACL before applying")
    if expect_config != config_sha or expect_manifest != manifest_sha:
        raise ValueError("expected configuration or manifest changed; preview again")
    operation = uuid.uuid4().hex
    private_dir = private_config_dir(state)
    backup = install.checked(private_dir / ("mcp-" + operation + ".bak"))
    install.write_new(lock, (json.dumps({"schema":1,"operation":operation,"action":action,
                                       "server":name,"backup":backup.name,"backup_scope":"private-configuration","before_sha256":install.digest(before),
                                       "after_sha256":install.digest(after)})+"\n").encode("ascii"))
    started = False
    try:
        if core_lock.exists() or read_private(config_path) != raw or read_private(manifest_path) != manifest:
            raise ValueError("global state changed before publication")
        write_private_config(backup, before)
        started = True
        publish(target, before, after, operation, private_dir)
        if action == "release-config" and read_private(config_path) != raw:
            raise ValueError("configuration changed during ownership release")
        started = False
    finally:
        if not started:
            lock.unlink()
    return {"status": "UPDATED", "action": action, "server": name, "backup": backup.name, "backup_scope": "private-configuration",
            "config_sha256": install.digest(read_private(config_path)),
            "manifest_sha256": install.digest(read_private(manifest_path)),
            "runtime": "NOT_VERIFIED"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("status","release-config","register","enable","disable","remove"))
    parser.add_argument("--server", choices=NAMES)
    parser.add_argument("--apply", action="store_true")
    parser.add_argument("--expect-config-sha256")
    parser.add_argument("--expect-manifest-sha256")
    parser.add_argument("--confirm-quiescent", action="store_true")
    parser.add_argument("--confirm-private-acl", action="store_true")
    parser.add_argument("--allow-drafts", action="store_true")
    args = parser.parse_args()
    try:
        print(json.dumps(run(args.action,args.server,args.apply,args.expect_config_sha256,
                             args.expect_manifest_sha256,args.confirm_quiescent,args.confirm_private_acl,
                             args.allow_drafts),ensure_ascii=True,indent=2))
    except (ValueError,OSError,TypeError,KeyError,sqlite3.Error,RecursionError,subprocess.SubprocessError):
        print("BLOCKED: review ownership, exact hashes, private ACL, pending operation, data schema and MCP conflicts.",file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
