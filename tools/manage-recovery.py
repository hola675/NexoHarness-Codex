#!/usr/bin/env python3
"""Private SQLite recovery copies and exact-hash reconciliation of global operations."""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import re
import sqlite3
import stat
import sys
import time
import uuid

VERSION = "0.1.1"
MAX_DB = 64 * 1024 * 1024
MAX_SECONDS = 20
COMPONENTS = {"learning": ("learning.sqlite3", (1, 2, 3, 4)),
              "observability": ("metrics.sqlite3", (1,))}
SPEC = importlib.util.spec_from_file_location("own_mcp", Path(__file__).with_name("manage-own-mcp.py"))
manager = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(manager)
install = manager.install


def private_file(path, limit=MAX_DB):
    path = install.checked(path)
    s = path.stat()
    if not stat.S_ISREG(s.st_mode) or s.st_nlink != 1 or s.st_size > limit:
        raise ValueError("unsafe or oversized private file")
    return path


def sha_file(path):
    path = private_file(path)
    digest = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(65536), b""):
            digest.update(block)
    return digest.hexdigest()


def write_private(path, data, verify_acl=False):
    path = install.checked(path)
    if verify_acl:
        manager.require_private_acl(path.parent)
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_BINARY", 0), 0o600)
    with os.fdopen(fd, "wb") as stream:
        if verify_acl:
            manager.require_private_acl(path)
        stream.write(data)
        stream.flush()
        os.fsync(stream.fileno())
    if private_file(path).read_bytes() != data:
        raise ValueError("private file verification failed")


def open_db(path):
    path = private_file(path)
    for suffix in ("-wal", "-shm", "-journal"):
        sidecar = install.checked(Path(str(path) + suffix))
        if sidecar.exists():
            private_file(sidecar)
    db = sqlite3.connect(path.as_uri()+"?mode=ro", uri=True, timeout=0.25)
    try:
        db.execute("PRAGMA query_only=ON")
        db.execute("PRAGMA trusted_schema=OFF")
    except BaseException:
        db.close()
        raise
    return db


def inspect_db(path, component, full=False):
    db = open_db(path)
    try:
        deadline = time.monotonic() + MAX_SECONDS
        db.set_progress_handler(lambda: int(time.monotonic() >= deadline), 1000)
        db.execute("BEGIN")
        schema = db.execute("PRAGMA user_version").fetchone()[0]
        if schema not in COMPONENTS[component][1]:
            raise ValueError("unsupported database schema")
        pages = db.execute("PRAGMA page_count").fetchone()[0]
        page_size = db.execute("PRAGMA page_size").fetchone()[0]
        if pages * page_size > MAX_DB:
            raise ValueError("database exceeds recovery bound")
        if full and (db.execute("PRAGMA integrity_check").fetchall() != [("ok",)]
                     or db.execute("PRAGMA foreign_key_check").fetchone() is not None):
            raise ValueError("database integrity check failed")
        required = {"observations", "reviews"} if component == "learning" else {"attempts"}
        if component == "learning" and schema >= 2:
            required |= {"evidence_items", "observation_evidence"}
        if component == "learning" and schema >= 3:
            required |= {"proposals", "proposal_observations", "proposal_events"}
        if component == "learning" and schema >= 4:
            required |= {"human_decisions"}
        names = {r[0] for r in db.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        if not required <= names:
            raise ValueError("required tables missing")
        return {"schema": schema, "integrity": "PASS" if full else "NOT_CHECKED",
                "bytes_logical": pages * page_size}
    finally:
        db.close()


def sqlite_copy(source, destination, component):
    """SQLite backup API includes committed WAL data, not a raw file copy."""
    info = inspect_db(source, component)
    destination = install.checked(destination)
    write_private(destination, b"", verify_acl=True)
    src = open_db(source)
    try:
        dst = sqlite3.connect(destination, timeout=0.25)
        try:
            deadline = time.monotonic() + MAX_SECONDS
            def progress(status, remaining, total):
                if time.monotonic() >= deadline or total * src.execute("PRAGMA page_size").fetchone()[0] > MAX_DB:
                    raise ValueError("SQLite backup exceeded bound")
            src.backup(dst, pages=128, progress=progress, sleep=0.025)
            dst.commit()
        finally:
            dst.close()
    finally:
        src.close()
    check = inspect_db(destination, component, full=True)
    if check["schema"] != info["schema"]:
        raise ValueError("schema changed during backup")
    return {**check, "sha256": sha_file(destination)}


def backup_dir(state, backup_id):
    if not isinstance(backup_id, str) or not re.fullmatch(r"[0-9a-f]{32}", backup_id):
        raise ValueError("invalid backup identifier")
    return install.checked(state / "recovery" / backup_id)


def create_backup(state, component, rehearse=False):
    filename = COMPONENTS[component][0]
    source = install.checked(state / "addons" / component / filename)
    root = backup_dir(state, uuid.uuid4().hex)
    root.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    manager.require_private_acl(root.parent)
    root.mkdir(mode=0o700, exist_ok=False)
    manager.require_private_acl(root)
    result = sqlite_copy(source, root / filename, component)
    record = {"schema": 1, "component": component, "backup_id": root.name,
              "database": filename, "backup": result, "created": int(time.time())}
    if rehearse:
        if component != "learning":
            raise ValueError("only Learning needs migration")
        trial = install.checked(root / "rehearsal")
        trial.mkdir(mode=0o700)
        manager.require_private_acl(trial)
        sqlite_copy(root / filename, trial / filename, component)
        spec = importlib.util.spec_from_file_location("nexo_learning", Path(__file__).with_name("learning-ledger.py"))
        ledger = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(ledger)
        migration = ledger.migrate(trial)
        verified = inspect_db(trial / filename, component, full=True)
        if verified["schema"] != ledger.DB_VERSION or sha_file(root / filename) != result["sha256"]:
            raise ValueError("rehearsal verification failed")
        record["rehearsal"] = {"status": migration["status"], "from_schema": result["schema"],
                               "to_schema": verified["schema"], "integrity": verified["integrity"]}
    write_private(root / "snapshot.json", (json.dumps(record, indent=2)+"\n").encode("ascii"), verify_acl=True)
    return {"status": "BACKUP_VERIFIED", **record, "live_database_replaced": False}


def load_backup(state, backup_id):
    root = backup_dir(state, backup_id)
    record = json.loads(private_file(root / "snapshot.json", 16384).read_bytes())
    component = record["component"]
    filename = COMPONENTS[component][0]
    if record["schema"] != 1 or record["backup_id"] != backup_id or record["database"] != filename:
        raise ValueError("backup manifest mismatch")
    source = root / filename
    if sha_file(source) != record["backup"]["sha256"]:
        raise ValueError("backup fingerprint mismatch")
    check = inspect_db(source, component, full=True)
    if check["schema"] != record["backup"]["schema"]:
        raise ValueError("backup schema mismatch")
    return root, record


def recover_copy(state, backup_id):
    root, record = load_backup(state, backup_id)
    component, filename = record["component"], record["database"]
    destination = backup_dir(state, uuid.uuid4().hex)
    manager.require_private_acl(destination.parent)
    destination.mkdir(mode=0o700, exist_ok=False)
    manager.require_private_acl(destination)
    result = sqlite_copy(root / filename, destination / filename, component)
    manifest = {"schema":1, "backup_id":destination.name, "component":component, "database":filename,
                "backup":result, "recovered_from":backup_id, "created":int(time.time())}
    write_private(destination / "snapshot.json", (json.dumps(manifest, indent=2)+"\n").encode("ascii"), verify_acl=True)
    return {"status":"RECOVERY_COPY_VERIFIED", **manifest, "live_database_replaced":False}


def optional_hash(path):
    path = install.checked(path)
    return sha_file(path) if path.exists() else None


def config_reconciliation(codex, state, apply=False, expect_lock=None, confirm=False):
    lock = install.checked(state / "mcp-config.lock")
    if not lock.exists():
        return {"status":"NO_PENDING_CONFIG"}
    if (state / "operation.lock").exists():
        raise ValueError("CORE journal also present; manual reconciliation required")
    raw = private_file(lock, 16384).read_bytes()
    record = json.loads(raw)
    op, action = record.get("operation"), record.get("action")
    if record.get("schema") != 1 or not isinstance(op,str) or not re.fullmatch(r"[0-9a-f]{32}",op):
        raise ValueError("unknown lock format")
    before, after = record.get("before_sha256"), record.get("after_sha256")
    if before is not None and not re.fullmatch(r"[0-9a-f]{64}",before):
        raise ValueError("invalid before digest")
    if not isinstance(after,str) or not re.fullmatch(r"[0-9a-f]{64}",after) or before == after:
        raise ValueError("invalid after digest")
    if action == "release-config":
        target = state / "installed.json"
    elif action in ("register","enable","disable","remove") and record.get("server") in manager.NAMES:
        target = codex / "config.toml"
    elif action == "observability-hook":
        target = codex / "hooks.json"
    else:
        raise ValueError("unknown or data maintenance operation; manual reconciliation required")
    target = install.checked(target)
    actual = optional_hash(target)
    stage_paths = [install.checked(target.parent / ("."+target.name+".nexo-mcp-"+op+".tmp")),
                   install.stage_path(target,op)]
    scope = record.get("backup_scope")
    if scope not in (None, "private-configuration"):
        raise ValueError("unknown configuration backup scope")
    backup_root = state if scope is None else install.checked(state / "recovery/configuration")
    if scope is not None:
        manager.require_private_acl(backup_root)
        stage_paths.append(install.checked(backup_root / ("."+target.name+".nexo-mcp-"+op+".tmp")))
    stages = [p for p in stage_paths if p.exists()]
    if scope is not None:
        for stage in stages:
            if stage.parent == backup_root:
                manager.require_private_acl(stage)
    # A hard-link publication interrupted before stage cleanup needs explicit manual review.
    stage_hashes = [optional_hash(p) for p in stages]
    valid = actual in (before,after) and all(x == after for x in stage_hashes) and len(stages)<=1
    backup_name = record.get("backup")
    if backup_name is not None:
        expected = ("hooks-"+op+".json.bak") if action=="observability-hook" else ("mcp-"+op+".bak")
        if backup_name != expected:
            raise ValueError("unexpected backup identity")
        backup_path = install.checked(backup_root / expected)
        if scope is not None and backup_path.exists():
            manager.require_private_acl(backup_path)
        backup_hash = optional_hash(backup_path)
        # Before publication may have been interrupted before backup creation.
        valid = valid and (backup_hash == before or (backup_hash is None and actual == before and not stages))
    if actual == after and action == "release-config":
        manifest = json.loads(private_file(target,manager.MAX_BYTES).read_bytes())
        valid = valid and "codex/config.toml" not in manifest["files"]
    status = "MANUAL_REVIEW" if not valid else ("AFTER_VERIFIED" if actual == after else "BEFORE_VERIFIED")
    info = {"status":status,"lock_sha256":install.digest(raw),"operation":action,
            "target_sha256":actual,"stage_count":len(stages),"runtime":"NOT_VERIFIED"}
    if not apply:
        return info
    if not confirm or expect_lock != info["lock_sha256"] or not valid:
        raise ValueError("exact preview and quiescence/ACL confirmation required")
    # Do not replay or undo writes. Only retire the exact already-reconciled journal.
    if private_file(lock,16384).read_bytes()!=raw or optional_hash(target)!=actual or (state/"operation.lock").exists():
        raise ValueError("operation changed")
    for p in stages:
        if optional_hash(p)!=after:
            raise ValueError("stage changed")
        p.unlink()
    lock.unlink()
    return {**info,"status":"RECONCILED_WITHOUT_REPLAY","resolved_as":status}


def run(action, component=None, backup_id=None, apply=False, expect_lock=None, confirm_quiescent=False, confirm_private_acl=False):
    home,codex=install.roots()
    state=install.checked(codex/"nexo-harness")
    confirm=confirm_quiescent and confirm_private_acl
    if action=="reconcile-config":
        return config_reconciliation(codex,state,apply,expect_lock,confirm)
    locks=[state/"operation.lock",state/"mcp-config.lock",state/"addons/observability/capture-change.lock"]
    if action=="status":
        result={}
        for name,(filename,_) in COMPONENTS.items():
            try:
                result[name]=inspect_db(state/"addons"/name/filename,name)
            except (ValueError,OSError,sqlite3.Error):
                result[name]={"status":"UNAVAILABLE_OR_UNSAFE"}
        return {"status":"STATIC","pending_operation":any(install.checked(p).exists() for p in locks),
                "databases":result,"runtime":"NOT_VERIFIED"}
    if any(install.checked(p).exists() for p in locks):
        raise ValueError("pending operation; reconcile before backup")
    if action in ("backup","rehearse-learning"):
        component="learning" if action=="rehearse-learning" else component
        if component not in COMPONENTS:
            raise ValueError("component required")
        info=inspect_db(state/"addons"/component/COMPONENTS[component][0],component)
    elif action=="recover-copy":
        _,record=load_backup(state,backup_id)
        info={"backup_id":backup_id,"component":record["component"]}
    else:
        raise ValueError("unknown action")
    if not apply:
        return {"status":"PREVIEW","action":action,**info,"live_database_replaced":False}
    if not confirm:
        raise ValueError("confirm quiescence and private ACL")
    lock=install.checked(state/"mcp-config.lock")
    write_private(lock,(json.dumps({"schema":1,"action":"data-maintenance","operation":uuid.uuid4().hex})+"\n").encode("ascii"))
    try:
        if any(install.checked(p).exists() for p in (locks[0],locks[2])):
            raise ValueError("concurrent operation detected")
        return recover_copy(state,backup_id) if action=="recover-copy" else create_backup(state,component,action=="rehearse-learning")
    finally:
        # Only new private copies were written; never replace a live DB. An actual
        # process interruption leaves this lock for manual inspection.
        lock.unlink()


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("action",choices=("status","backup","rehearse-learning","recover-copy","reconcile-config"))
    ap.add_argument("--component",choices=tuple(COMPONENTS))
    ap.add_argument("--backup-id")
    ap.add_argument("--apply",action="store_true")
    ap.add_argument("--expect-lock-sha256")
    ap.add_argument("--confirm-quiescent",action="store_true")
    ap.add_argument("--confirm-private-acl",action="store_true")
    a=ap.parse_args()
    try:
        print(json.dumps(run(a.action,a.component,a.backup_id,a.apply,a.expect_lock_sha256,
            a.confirm_quiescent,a.confirm_private_acl),ensure_ascii=True,indent=2))
    except (ValueError,OSError,KeyError,TypeError,sqlite3.Error,RecursionError,manager.subprocess.SubprocessError):
        print("BLOCKED: inspect private data, backup integrity, pending operation and exact hashes.",file=sys.stderr)
        return 1
    return 0


if __name__=="__main__":
    raise SystemExit(main())
