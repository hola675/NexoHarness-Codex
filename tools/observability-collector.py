#!/usr/bin/env python3
"""NexoHarness optional global metrics collector; no network or hook installation."""
import argparse
import hashlib
import hmac
import json
import os
from pathlib import Path
import re
import secrets
import sqlite3
import stat
import sys
import time

VERSION = "0.3.1"
SETTINGS_VERSIONS = {"0.1.0", "0.2.0", "0.3.0", VERSION}
ROOT = Path(os.environ.get("CODEX_HOME", str(Path.home() / ".codex"))) / "nexo-harness/addons/observability"
MAX_EVENT = 262144
MAX_ROWS = 50000
RETENTION_SECONDS = 30 * 86400
MAX_PAGES = 8192  # 32 MiB at 4096-byte pages, main DB only
FIELDS = ("input_tokens", "cached_input_tokens", "output_tokens", "reasoning_output_tokens", "total_tokens")
ROLES = {"atlas", "lumen", "nexo", "prisma", "forja", "faro", "veritas", "bastion", "agora", "kronos"}
# The public hook contract documents token_usage as nullable token counts, but
# does not define its member names or expose tool/duration/acceptance metrics.
# These names are a conservative adapter allowlist, not runtime certification.
HOOK_CONTRACT = "https://learn.chatgpt.com/docs/hooks"
SCHEMA = """
CREATE TABLE attempts (
    id INTEGER PRIMARY KEY,
    received INTEGER NOT NULL,
    workspace TEXT NOT NULL,
    session TEXT NOT NULL,
    turn TEXT,
    agent TEXT,
    role TEXT,
    model TEXT,
    status TEXT NOT NULL,
    input_tokens INTEGER,
    cached_input_tokens INTEGER,
    output_tokens INTEGER,
    reasoning_output_tokens INTEGER,
    total_tokens INTEGER,
    usage_state TEXT NOT NULL
);
CREATE INDEX attempts_time ON attempts(received, id);
PRAGMA user_version=1;
"""

def safe(p):
    p = Path(os.path.abspath(p))
    for part in (p, *p.parents):
        try:
            st = part.lstat()
        except FileNotFoundError:
            continue
        if stat.S_ISLNK(st.st_mode) or getattr(st, "st_file_attributes", 0) & 0x400:
            raise ValueError("link/reparse point not allowed")
    return p

def dump_new(path, data):
    with path.open("x", encoding="utf-8") as f:
        json.dump(data, f, indent=2)

def read_settings(root):
    try:
        cfg = json.loads(safe(root / "settings.json").read_text(encoding="utf-8"))
    except FileNotFoundError as exc:
        raise ValueError("SETTINGS_MISSING") from exc
    except json.JSONDecodeError as exc:
        raise ValueError("SETTINGS_INVALID_JSON") from exc
    if not isinstance(cfg, dict):
        raise ValueError("SETTINGS_INVALID_SHAPE")
    if cfg.get("version") not in SETTINGS_VERSIONS or type(cfg.get("enabled")) is not bool:
        raise ValueError("SETTINGS_VERSION_OR_SCHEMA_UNSUPPORTED")
    if not isinstance(cfg.get("allowed_roots"), list) or not isinstance(cfg.get("excluded_roots"), list):
        raise ValueError("SETTINGS_SCOPE_SCHEMA_INVALID")
    return cfg

def canonical(p):
    if not isinstance(p, str) or not p or len(p) > 4096 or not Path(p).is_absolute():
        raise ValueError("invalid workspace")
    try:
        return os.path.normcase(str(Path(p).resolve(strict=True)))
    except FileNotFoundError as exc:
        raise ValueError("SCOPE_ROOT_MISSING") from exc
    except OSError as exc:
        raise ValueError("SCOPE_ROOT_UNAVAILABLE") from exc

def within(path, root):
    try:
        return os.path.commonpath((path, root)) == root
    except ValueError:
        return False

def scope(cfg, cwd):
    p = canonical(cwd)
    allowed = [canonical(x) for x in cfg["allowed_roots"]]
    excluded = [canonical(x) for x in cfg["excluded_roots"]]
    if any(within(p, x) for x in excluded):
        return None
    roots = [x for x in allowed if within(p, x)]
    # Group by explicitly registered workspace root, longest match.
    return max(roots, key=len) if roots else None

def pseudonym(salt, domain, value):
    if not isinstance(value, str) or not value or len(value) > 4096:
        return None
    return hmac.new(salt, (domain + "\0" + value).encode(), hashlib.sha256).hexdigest()[:32]

def count(value):
    return value if type(value) is int and 0 <= value <= 2**53 - 1 else None

_VALIDATED_DATABASES = set()

def _database_identity(path):
    st = path.stat()
    return (str(path), getattr(st, "st_dev", 0), getattr(st, "st_ino", 0), st.st_size, st.st_mtime_ns)

def normalize(event, cfg, salt, now=None):
    if not cfg["enabled"] or not isinstance(event, dict) or event.get("hook_event_name") != "PostModelRequest":
        return None
    workspace = scope(cfg, event.get("cwd"))
    session = pseudonym(salt, "session", event.get("session_id"))
    if not workspace or not session:
        return None
    status = event.get("status")
    if status not in ("completed", "failed", "cancelled"):
        return None
    role = event.get("agent_type")
    role = role.lower().removeprefix("team-") if isinstance(role, str) else None
    role = role if role in ROLES else None
    # Keep only known model-like slugs, never arbitrary identifiers or text.
    model = event.get("model")
    model = model if isinstance(model, str) and re.fullmatch(r"(?:openai/)?(?:gpt-[a-z0-9.-]{1,50}|o[1-9][a-z0-9.-]{0,30})", model) else None
    usage = event.get("token_usage")
    values = [count(usage.get(k)) for k in FIELDS] if isinstance(usage, dict) else [None]*5
    state = "missing" if usage is None else "unrecognized"
    if isinstance(usage, dict):
        if any(k in usage and count(usage[k]) is None for k in FIELDS):
            values = [None]*5
            state = "invalid"
        elif (values[0] is not None and values[1] is not None and values[1] > values[0]) or (values[2] is not None and values[3] is not None and values[3] > values[2]):
            values = [None]*5
            state = "invalid"
        elif any(v is not None for v in values):
            state = "recognized-fields"
    return (int(time.time() if now is None else now), pseudonym(salt, "workspace", workspace), session,
            pseudonym(salt, "turn", event.get("turn_id")), pseudonym(salt, "agent", event.get("agent_id")),
            role, model, status, *values, state)

def connect(root, read_only=False, deep_check=False):
    try:
        path = safe(root / "metrics.sqlite3")
    except ValueError as exc:
        raise ValueError("DESTINATION_UNSAFE") from exc
    if not path.is_file():
        raise ValueError("METRICS_DATABASE_MISSING")
    # Cache the successful integrity result for this process and exact file
    # identity; explicit diagnostics always perform a fresh read-only check.
    identity = _database_identity(path)
    uri = path.as_uri() + "?mode=ro"
    needs_check = deep_check or identity not in _VALIDATED_DATABASES
    if needs_check:
        preflight_started = time.perf_counter()
        db = None
        try:
            db = sqlite3.connect(uri, uri=True, timeout=0.15)
            db.execute("PRAGMA busy_timeout=150")
            version = db.execute("PRAGMA user_version").fetchone()[0]
            if version != 1:
                raise ValueError("METRICS_SCHEMA_UNSUPPORTED")
            tables = {r[0] for r in db.execute("SELECT name FROM sqlite_master WHERE type='table'")}
            if "attempts" not in tables:
                raise ValueError("METRICS_SCHEMA_INVALID")
            result = db.execute("PRAGMA quick_check(1)").fetchone()
            if result != ("ok",):
                raise ValueError("METRICS_DATABASE_CORRUPT")
        except sqlite3.Error as exc:
            if db is not None:
                try:
                    db.close()
                except sqlite3.Error:
                    pass
            if "unable to open" in str(exc).casefold() or "permission" in str(exc).casefold():
                raise ValueError("METRICS_DATABASE_UNAVAILABLE") from exc
            if getattr(exc, "sqlite_errorcode", 0) & 255 in (sqlite3.SQLITE_BUSY, sqlite3.SQLITE_LOCKED):
                raise ValueError("METRICS_DATABASE_BUSY") from exc
            if "not a database" in str(exc).casefold():
                raise ValueError("METRICS_DATABASE_CORRUPT") from exc
            raise
        except BaseException:
            if db is not None:
                db.close()
            raise
        else:
            db.close()
            _VALIDATED_DATABASES.add(identity)
        global _LAST_PREFLIGHT_SECONDS
        _LAST_PREFLIGHT_SECONDS = time.perf_counter() - preflight_started
    if read_only:
        try:
            db = sqlite3.connect(uri, uri=True, timeout=0.15)
            db.execute("PRAGMA query_only=ON")
            return db
        except sqlite3.Error as exc:
            if "db" in locals() and db is not None:
                db.close()
            if "unable to open" in str(exc).casefold() or "permission" in str(exc).casefold():
                raise ValueError("METRICS_DATABASE_UNAVAILABLE") from exc
            if getattr(exc, "sqlite_errorcode", 0) & 255 in (sqlite3.SQLITE_BUSY, sqlite3.SQLITE_LOCKED):
                raise ValueError("METRICS_DATABASE_BUSY") from exc
            raise
    db = None
    try:
        db = sqlite3.connect(path.as_uri() + "?mode=rw", uri=True, timeout=0.15)
        db.execute("PRAGMA busy_timeout=150")
        db.execute(f"PRAGMA max_page_count={MAX_PAGES}")
    except sqlite3.OperationalError as exc:
        if db is not None:
            db.close()
        if "unable to open" in str(exc).casefold() or "permission" in str(exc).casefold():
            raise ValueError("METRICS_DATABASE_UNAVAILABLE") from exc
        if getattr(exc, "sqlite_errorcode", 0) & 255 in (sqlite3.SQLITE_BUSY, sqlite3.SQLITE_LOCKED):
            raise ValueError("METRICS_DATABASE_BUSY") from exc
        raise
    except BaseException:
        if db is not None:
            db.close()
        raise
    return db

def init(root, allowed, excluded):
    root = safe(root)
    # No implicit capture of all workspaces or drives.
    if not allowed:
        raise ValueError("at least one explicitly authorized workspace root is required")
    roots = [canonical(x) for x in allowed]
    deny = [canonical(x) for x in excluded]
    if any(Path(x).parent == Path(x) or Path(x) == Path.home().resolve() for x in roots):
        raise ValueError("whole drive or home directory is too broad")
    root.parent.mkdir(parents=True, exist_ok=True)
    root.mkdir(mode=0o700, exist_ok=False)
    dump_new(root / "settings.json", {"version": VERSION, "enabled": False, "allowed_roots": roots, "excluded_roots": deny})
    with (root / "salt.bin").open("xb") as f:
        f.write(secrets.token_bytes(32))
    # Created only inside the new, exclusive destination.
    db = sqlite3.connect(root / "metrics.sqlite3")
    try:
        db.execute("PRAGMA page_size=4096")
        db.execute(f"PRAGMA max_page_count={MAX_PAGES}")
        db.executescript(SCHEMA)
        db.commit()
    finally:
        db.close()
    dump_new(root / "installed.json", {"version": VERSION, "kind": "offline-prototype", "native_hook_installed": False})
    return {"status": "INITIALIZED_DISABLED", "version": VERSION}

def insert(root, event, now=None):
    cfg = read_settings(root)
    if not cfg["enabled"]:
        return "DISABLED"
    salt = safe(root / "salt.bin").read_bytes()
    if len(salt) != 32:
        raise ValueError("invalid salt")
    row = normalize(event, cfg, salt, now)
    if row is None:
        return "SKIPPED"
    # Retry only lock acquisition before any mutation. A commit with uncertain
    # outcome is never replayed. Telemetry remains best-effort, not lossless.
    for attempt in range(3):
        db = None
        try:
            db = connect(root)
            db.execute("BEGIN IMMEDIATE")
        except (sqlite3.OperationalError, ValueError) as exc:
            if db is not None:
                db.close()
            code = getattr(exc, "sqlite_errorcode", 0) & 255
            busy = (isinstance(exc, ValueError) and str(exc) == "METRICS_DATABASE_BUSY")
            busy = busy or code in (sqlite3.SQLITE_BUSY, sqlite3.SQLITE_LOCKED)
            if not busy:
                raise
            if attempt == 2:
                return "DROPPED_BUSY"
            time.sleep(0.025 * (attempt + 1))
            continue
        try:
            with db:
                db.execute("DELETE FROM attempts WHERE received < ?", (row[0] - RETENTION_SECONDS,))
                # Never deduplicate identical usage: different attempts can be identical.
                db.execute("INSERT INTO attempts VALUES(NULL,?,?,?,?,?,?,?,?,?,?,?,?,?,?)", row)
                db.execute("DELETE FROM attempts WHERE id <= (SELECT id FROM attempts ORDER BY id DESC LIMIT 1 OFFSET ?)", (MAX_ROWS,))
            return "RECORDED"
        finally:
            db.close()

def report(root, days=7):
    if not 1 <= days <= 30:
        raise ValueError("days must be 1..30")
    db = connect(root, True)
    try:
        since = int(time.time()) - days*86400
        # Aggregate only; omit raw identifiers except pseudonymous workspace/agent.
        totals = db.execute("SELECT COUNT(*), SUM(status='failed'), SUM(status='cancelled'), SUM(usage_state='recognized-fields') FROM attempts WHERE received>=?", (since,)).fetchone()
        def usage(where="", params=()):
            output = {}
            for field in FIELDS:
                n, total = db.execute(f"SELECT COUNT({field}),SUM({field}) FROM attempts WHERE received>=? "+where, (since,*params)).fetchone()
                attempts = db.execute("SELECT COUNT(*) FROM attempts WHERE received>=? "+where, (since,*params)).fetchone()[0]
                unavailable = attempts - n
                output[field] = {
                    "reported_attempts": n,
                    "not_available_attempts": unavailable,
                    "reported_sum": total,
                    "status": "NOT_AVAILABLE" if n == 0 else ("PARTIAL" if unavailable else "REPORTED"),
                }
            return output
        groups = db.execute("SELECT workspace,role,COUNT(*) FROM attempts WHERE received>=? GROUP BY workspace,role ORDER BY COUNT(*) DESC LIMIT 30", (since,)).fetchall()
        failed = totals[1] or 0
        cancelled = totals[2] or 0
        return {"status":"REPORT", "days":days, "observed_attempts":totals[0],
                # Keep the original names while adding the explicit attempt semantics.
                "failed":failed, "cancelled":cancelled,
                "failed_attempts":failed, "cancelled_attempts":cancelled,
                "recognized_usage_attempts":totals[3] or 0, "usage":usage(),
                "workspace_role_groups":[{"workspace":w,"role":r,"attempts":n,"usage":usage("AND workspace=? AND role IS ?",(w,r))} for w,r,n in groups],
                "metric_coverage": {
                    "model_request_calls": {"status":"OBSERVED", "basis":"one row per PostModelRequest event"},
                    "input_output_cached_tokens": {"status":"REPORTED_OR_NOT_AVAILABLE", "basis":"allowlisted token_usage fields only; member names are not specified by the public hook contract"},
                    "failed_attempts": {"status":"OBSERVED_FROM_STATUS", "basis":"status=failed; error text is discarded"},
                    "retry_count": {"status":"NOT_AVAILABLE", "reason":"the event runs per request attempt but has no documented retry/attempt ordinal; repeated turn_id is ambiguous"},
                    "tool_calls": {"status":"NOT_AVAILABLE", "reason":"not part of the PostModelRequest contract"},
                    "operation_durations": {"status":"NOT_AVAILABLE", "reason":"not part of the PostModelRequest contract"},
                    "compactions": {"status":"NOT_AVAILABLE", "reason":"requires a separate compact lifecycle event"},
                    "delegations": {"status":"NOT_AVAILABLE", "reason":"requires separate subagent lifecycle events"},
                    "acceptance_results": {"status":"NOT_AVAILABLE", "reason":"requires an external acceptance result not present in this event"},
                    "agent_attribution": {"status":"REPORTED_WHEN_AVAILABLE", "basis":"allowlisted agent_type role; absent/unrecognized values remain null"},
                    "runtime_contract": {"status":"DOCUMENTED_EVENT_NOT_RUNTIME_VERIFIED", "source":HOOK_CONTRACT},
                },
                "limitations":"Observed model request attempts only; each attempt is counted but retries are not inferred; missing usage is not zero; no raw errors, prompts, transcripts, tool inputs, billing or automatic learning. Group list limited to 30."}
    finally:
        db.close()

def dashboard_report(root, days=7, now=None):
    """Single bounded read snapshot; no raw event identities or model calls."""
    if type(days) is not int or not 1 <= days <= 30:
        raise ValueError("days must be 1..30")
    now = int(time.time() if now is None else now)
    since = now - days * 86400
    root = safe(root)
    settings = read_settings(root)
    db = connect(root, True)
    try:
        db.execute("PRAGMA query_only=ON")
        db.execute("BEGIN")
        rows = db.execute("SELECT received,role,status,usage_state," + ",".join(FIELDS)
                          + " FROM attempts WHERE received>=? AND received<=? ORDER BY received,id LIMIT ?",
                          (since, now, MAX_ROWS + 1)).fetchall()
        if len(rows) > MAX_ROWS:
            raise ValueError("metrics row bound exceeded")
    finally:
        db.close()

    def bucket():
        return {"attempts": 0, "failed": 0, "cancelled": 0, "usage": {
            field: {"reported_attempts": 0, "reported_sum": None} for field in FIELDS}}

    def accumulate(b, row):
        b["attempts"] += 1
        b["failed"] += int(row[2] == "failed")
        b["cancelled"] += int(row[2] == "cancelled")
        if row[3] != "recognized-fields":
            return
        for field, value in zip(FIELDS, row[4:]):
            if count(value) is not None:
                item = b["usage"][field]
                item["reported_attempts"] += 1
                item["reported_sum"] = (item["reported_sum"] or 0) + value

    def finish(b):
        for item in b["usage"].values():
            n = item["reported_attempts"]
            item["not_available_attempts"] = b["attempts"] - n
            item["status"] = "NOT_AVAILABLE" if not n else ("PARTIAL" if n < b["attempts"] else "REPORTED")
            # Exact integer representation even beyond JavaScript's safe range.
            item["reported_sum"] = str(item["reported_sum"]) if n else None
        return b

    total, day_groups, role_groups = bucket(), {}, {}
    for row in rows:
        day = time.strftime("%Y-%m-%d", time.gmtime(row[0]))
        role = row[1] if row[1] in ROLES else "unknown"
        accumulate(total, row)
        accumulate(day_groups.setdefault(day, bucket()), row)
        accumulate(role_groups.setdefault(role, bucket()), row)
    return {"status": "REPORT" if rows else "NO_OBSERVED_EVENTS", "collector_enabled": settings["enabled"],
            "source": "metrics.sqlite3/attempts", "schema": 1, "window_start": since, "window_end": now,
            "days": days, "captured_at": now, "totals": finish(total),
            "by_day": [{"day_utc": day, **finish(b)} for day, b in sorted(day_groups.items())],
            "by_role": [{"role": role, **finish(b)} for role, b in sorted(role_groups.items())],
            "unavailable": ["active_threads", "request_duration", "retry_count", "tool_calls",
                            "compactions", "delegations", "acceptance", "billing", "account_quota"],
            "limitations": "Best-effort observed attempts only; missing rows and token fields are not zero. UTC days may be partial. No raw event identities, transcripts or billing. Token subsets are not added to totals."}


def settings_snapshot(root):
    root = safe(root)
    path = safe(root / "settings.json")
    st = path.stat()
    if not stat.S_ISREG(st.st_mode) or st.st_nlink != 1 or st.st_size > 65536:
        raise ValueError("unsafe or oversized settings")
    raw = path.read_bytes()
    if len(raw) > 65536:
        raise ValueError("settings bound exceeded")
    cfg = json.loads(raw)
    if (not isinstance(cfg, dict) or cfg.get("version") not in SETTINGS_VERSIONS
            or type(cfg.get("enabled")) is not bool
            or not isinstance(cfg.get("allowed_roots"), list)
            or not isinstance(cfg.get("excluded_roots"), list)
            or len(cfg["allowed_roots"]) > 128 or len(cfg["excluded_roots"]) > 128):
        raise ValueError("unsupported settings")
    return path, raw, cfg


def capture_status(root):
    """Configuration evidence only, never hook trust or actual runtime state."""
    try:
        root = safe(root)
    except ValueError as exc:
        raise ValueError("DESTINATION_UNSAFE") from exc
    if not root.exists():
        raise ValueError("DESTINATION_MISSING")
    if not root.is_dir():
        raise ValueError("DESTINATION_INVALID")
    try:
        _, raw, cfg = settings_snapshot(root)
    except FileNotFoundError as exc:
        raise ValueError("SETTINGS_MISSING") from exc
    except json.JSONDecodeError as exc:
        raise ValueError("SETTINGS_INVALID_JSON") from exc
    except ValueError as exc:
        if str(exc) == "unsupported settings":
            raise ValueError("SETTINGS_VERSION_OR_SCHEMA_UNSUPPORTED") from exc
        raise
    check_started = time.perf_counter()
    db = connect(root, True, deep_check=True)
    try:
        result = db.execute("PRAGMA quick_check(1)").fetchone()
        if result != ("ok",):
            raise ValueError("METRICS_DATABASE_CORRUPT")
    except sqlite3.DatabaseError as exc:
        raise ValueError("METRICS_DATABASE_CORRUPT") from exc
    finally:
        db.close()
    return {"status": "CONFIGURED_ENABLED" if cfg["enabled"] else "CONFIGURED_DISABLED",
            "settings_version": cfg["version"], "collector_version": VERSION,
            "settings_sha256": hashlib.sha256(raw).hexdigest(),
            "allowed_root_count": len(cfg["allowed_roots"]), "excluded_root_count": len(cfg["excluded_roots"]),
            "integrity_check": "PASS", "check_duration_ms": round((time.perf_counter() - check_started) * 1000, 3),
            "schema": 1, "hook_trust": "NOT_CHECKED", "runtime": "NOT_VERIFIED",
            "notice": "Settings only; no hook registration, active agent or receipt claim."}


def set_capture(root, enabled, expected_sha256, confirm_quiescent=False, confirm_hook_reviewed=False):
    """Explicit settings-only transition; no hook edits. Requires exclusive local operator window."""
    if type(enabled) is not bool or not confirm_quiescent or (enabled and not confirm_hook_reviewed):
        raise ValueError("explicit quiescence and, for enable, hook review required")
    if not isinstance(expected_sha256, str) or not re.fullmatch(r"[0-9a-f]{64}", expected_sha256):
        raise ValueError("expected settings SHA-256 required")
    root = safe(root)
    lock = root / "capture-change.lock"
    # Advisory ownership only. Refuse an existing lock, including an interrupted operation.
    with lock.open("xb") as stream:
        stream.write(b"settings-only change; reconcile before removing\n")
    temporary = None
    preserve_lock = False
    try:
        path, raw, cfg = settings_snapshot(root)
        if hashlib.sha256(raw).hexdigest() != expected_sha256:
            raise ValueError("settings changed; refresh status")
        db = connect(root, True)
        db.close()
        if enabled:
            allowed = [canonical(x) for x in cfg["allowed_roots"]]
            excluded = [canonical(x) for x in cfg["excluded_roots"]]
            if not allowed or any(Path(x).parent == Path(x) or Path(x) == Path.home().resolve() for x in allowed):
                raise ValueError("explicit narrow allowed roots required")
            if any(all(within(a, e) for a in allowed) for e in excluded):
                raise ValueError("excluded root covers all allowed roots")
            salt = safe(root / "salt.bin")
            if not salt.is_file() or salt.stat().st_nlink != 1 or salt.stat().st_size != 32:
                raise ValueError("invalid existing salt")
        if cfg["enabled"] == enabled:
            return {"status": "UNCHANGED", "enabled": enabled, "settings_sha256": expected_sha256}
        updated = dict(cfg, enabled=enabled)
        data = (json.dumps(updated, ensure_ascii=True, indent=2) + "\n").encode("ascii")
        suffix = secrets.token_hex(12)
        backup = root / ("settings.capture-" + suffix + ".json.bak")
        temporary = root / ("settings.capture-" + suffix + ".tmp")
        mode = stat.S_IMODE(path.stat().st_mode)
        # New files use restricted POSIX mode; Windows ACL inherits from the authorized private root.
        for dest, payload in ((backup, raw), (temporary, data)):
            fd = os.open(dest, os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_BINARY", 0), mode & 0o600)
            with os.fdopen(fd, "wb") as output:
                output.write(payload)
                output.flush()
                os.fsync(output.fileno())
        if settings_snapshot(root)[1] != raw:
            raise ValueError("settings changed; no replacement")
        preserve_lock = True
        os.replace(temporary, path)
        temporary = None
        if settings_snapshot(root)[1] != data:
            raise ValueError("uncertain replacement; reconcile lock and backup")
        preserve_lock = False
        return {"status": "UPDATED", "enabled": enabled, "backup": backup.name,
                "settings_sha256": hashlib.sha256(data).hexdigest(),
                "hook_trust": "OPERATOR_DECLARED" if enabled else "NOT_CHECKED",
                "runtime": "NOT_VERIFIED"}
    finally:
        if temporary is not None and temporary.exists() and not preserve_lock:
            temporary.unlink()
        if not preserve_lock:
            lock.unlink()


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--root", type=Path, default=ROOT)
    sub=ap.add_subparsers(dest="action", required=True)
    p=sub.add_parser("init")
    p.add_argument("--allow-root", action="append", required=True)
    p.add_argument("--exclude-root", action="append", default=[])
    sub.add_parser("collect")
    p=sub.add_parser("report")
    p.add_argument("--days", type=int, default=7)
    p=sub.add_parser("dashboard")
    p.add_argument("--days", type=int, default=7)
    sub.add_parser("capture-status")
    p=sub.add_parser("set-capture")
    p.add_argument("--state", choices=("enabled", "disabled"), required=True)
    p.add_argument("--expect-sha256", required=True)
    p.add_argument("--confirm-quiescent", action="store_true")
    p.add_argument("--confirm-hook-reviewed", action="store_true")
    a=ap.parse_args()
    if a.action == "collect":
        # Fail open; no output to model, even on invalid data or locked DB.
        try:
            raw=sys.stdin.buffer.read(MAX_EVENT+1)
            if len(raw)<=MAX_EVENT:
                insert(safe(a.root), json.loads(raw))
        except (OSError, ValueError, TypeError, KeyError, sqlite3.Error, RecursionError, OverflowError):
            pass
        return
    try:
        if a.action == "capture-status":
            result = capture_status(a.root)
        elif a.action == "set-capture":
            result = set_capture(a.root, a.state == "enabled", a.expect_sha256, a.confirm_quiescent, a.confirm_hook_reviewed)
        else:
            result=init(a.root,a.allow_root,a.exclude_root) if a.action=="init" else (dashboard_report(a.root,a.days) if a.action=="dashboard" else report(a.root,a.days))
        print(json.dumps(result,indent=2))
    except (OSError, ValueError, TypeError, KeyError, sqlite3.Error) as exc:
        # Error codes are intentionally path- and payload-free for safe diagnostics.
        code = str(exc).split(":", 1)[0]
        known = {"SETTINGS_MISSING", "SETTINGS_INVALID_JSON", "SETTINGS_INVALID_SHAPE",
                 "SETTINGS_VERSION_OR_SCHEMA_UNSUPPORTED", "SETTINGS_SCOPE_SCHEMA_INVALID",
                 "SCOPE_ROOT_MISSING", "SCOPE_ROOT_UNAVAILABLE", "DESTINATION_UNSAFE",
                 "DESTINATION_MISSING", "DESTINATION_INVALID",
                 "METRICS_DATABASE_MISSING", "METRICS_DATABASE_UNAVAILABLE",
                 "METRICS_SCHEMA_UNSUPPORTED", "METRICS_SCHEMA_INVALID",
                 "METRICS_DATABASE_CORRUPT"}
        if code not in known:
            code = "OBSERVABILITY_CHECK_FAILED"
        print("BLOCKED: " + code, file=sys.stderr)
        raise SystemExit(1)

if __name__=="__main__":
    main()
