import importlib.util
import json
from pathlib import Path
import sqlite3
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from unittest.mock import Mock, patch

spec=importlib.util.spec_from_file_location("obs",Path(__file__).resolve().parents[1]/"tools/observability-collector.py")
obs=importlib.util.module_from_spec(spec)
spec.loader.exec_module(obs)

class CollectorTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.p=Path(self.tmp.name).resolve()
        self.w=self.p/"work"; self.w.mkdir()
        self.w2=self.p/"other"; self.w2.mkdir()
        self.ex=self.w/"sensitive"; self.ex.mkdir()
        self.root=self.p/"addon"
        obs.init(self.root,[str(self.w),str(self.w2)],[str(self.ex)])
        self.cfg=obs.read_settings(self.root)
        self.event={"hook_event_name":"PostModelRequest","cwd":str(self.w),"session_id":"synthetic-session",
                    "turn_id":"synthetic-turn","agent_id":"synthetic-agent","agent_type":"team-nexo",
                    "model":"gpt-6-luna","status":"completed",
                    "token_usage":{"input_tokens":100,"cached_input_tokens":40,"output_tokens":20,"reasoning_output_tokens":8},
                    "error":"SENSITIVE_MARKER","prompt":"SENSITIVE_MARKER","transcript_path":"SENSITIVE_MARKER"}
    def enable_fixture(self):
        self.cfg["enabled"]=True
        (self.root/"settings.json").write_text(json.dumps(self.cfg),encoding="utf-8")
    def test_disabled_and_collision(self):
        self.assertEqual(obs.insert(self.root,self.event),"DISABLED")
        with self.assertRaises(FileExistsError):
            obs.init(self.root,[str(self.w)],[])

    def test_settings_version_030_is_compatible_and_diagnosed(self):
        self.cfg["version"] = "0.3.0"
        (self.root/"settings.json").write_text(json.dumps(self.cfg), encoding="utf-8")
        self.assertEqual(obs.capture_status(self.root)["status"], "CONFIGURED_DISABLED")

    def test_capture_diagnostics_distinguish_missing_and_unsupported_schema(self):
        settings = self.root / "settings.json"
        original = settings.read_bytes()
        settings.unlink()
        with self.assertRaisesRegex(ValueError, "SETTINGS_MISSING"):
            obs.capture_status(self.root)
        settings.write_bytes(original)
        db = sqlite3.connect(self.root / "metrics.sqlite3")
        db.execute("PRAGMA user_version=9")
        db.close()
        with self.assertRaisesRegex(ValueError, "METRICS_SCHEMA_UNSUPPORTED"):
            obs.capture_status(self.root)

    def test_capture_diagnostics_distinguish_unsupported_settings_version(self):
        self.cfg["version"] = "0.9.9"
        (self.root/"settings.json").write_text(json.dumps(self.cfg), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "SETTINGS_VERSION_OR_SCHEMA_UNSUPPORTED"):
            obs.capture_status(self.root)

    def test_capture_diagnostics_distinguish_missing_destination(self):
        with self.assertRaisesRegex(ValueError, "DESTINATION_MISSING"):
            obs.capture_status(self.p / "absent-addon")

    def test_settings_version_error_code_is_private_and_specific(self):
        self.cfg["version"] = "private-version-marker"
        (self.root/"settings.json").write_text(json.dumps(self.cfg), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "SETTINGS_VERSION_OR_SCHEMA_UNSUPPORTED") as error:
            obs.capture_status(self.root)
        self.assertNotIn("private-version-marker", str(error.exception))
    def test_privacy_and_sums(self):
        self.enable_fixture()
        self.assertEqual(obs.insert(self.root,self.event),"RECORDED")
        self.assertEqual(obs.insert(self.root,self.event),"RECORDED")
        r=obs.report(self.root)
        self.assertEqual(r["observed_attempts"],2)
        self.assertEqual(r["usage"]["input_tokens"]["reported_sum"],200)
        self.assertEqual(r["usage"]["total_tokens"]["reported_sum"],None)
        self.assertNotIn("synthetic-session",json.dumps(r))
        self.assertNotIn(b"SENSITIVE_MARKER",(self.root/"metrics.sqlite3").read_bytes())
    def test_exclusions_and_two_workspaces(self):
        self.enable_fixture()
        self.assertEqual(obs.insert(self.root,dict(self.event,cwd=str(self.ex))),"SKIPPED")
        self.assertEqual(obs.insert(self.root,dict(self.event,cwd=str(self.p))),"SKIPPED")
        obs.insert(self.root,self.event)
        obs.insert(self.root,dict(self.event,cwd=str(self.w2)))
        self.assertEqual(len(obs.report(self.root)["workspace_role_groups"]),2)
    def test_unknown_and_invalid(self):
        self.enable_fixture()
        obs.insert(self.root,dict(self.event,token_usage=None))
        obs.insert(self.root,dict(self.event,token_usage={"input_tokens":True}))
        report=obs.report(self.root)
        self.assertEqual(report["usage"]["input_tokens"]["reported_attempts"],0)
        self.assertEqual(report["usage"]["input_tokens"]["status"],"NOT_AVAILABLE")
        self.assertEqual(report["usage"]["input_tokens"]["not_available_attempts"],2)

    def test_kronos_role_is_normalized_and_retained(self):
        self.cfg["enabled"] = True
        row = obs.normalize(dict(self.event, agent_type="Team-Kronos"), self.cfg, b"synthetic-salt", now=1234)
        self.assertIsNotNone(row)
        self.assertEqual(row[5], "kronos")

    def test_coverage_does_not_infer_unreported_metrics(self):
        self.enable_fixture()
        obs.insert(self.root,self.event)
        report=obs.report(self.root)
        coverage=report["metric_coverage"]
        self.assertEqual(coverage["model_request_calls"]["status"],"OBSERVED")
        self.assertEqual(coverage["retry_count"]["status"],"NOT_AVAILABLE")
        self.assertEqual(coverage["tool_calls"]["status"],"NOT_AVAILABLE")
        self.assertEqual(coverage["operation_durations"]["status"],"NOT_AVAILABLE")
        self.assertEqual(coverage["compactions"]["status"],"NOT_AVAILABLE")
        self.assertEqual(coverage["delegations"]["status"],"NOT_AVAILABLE")
        self.assertEqual(coverage["acceptance_results"]["status"],"NOT_AVAILABLE")
        self.assertEqual(coverage["runtime_contract"]["status"],"DOCUMENTED_EVENT_NOT_RUNTIME_VERIFIED")
        self.assertEqual(report["failed_attempts"],0)
        self.assertNotIn("SENSITIVE_MARKER",json.dumps(report))
    def test_retention_and_cap(self):
        self.enable_fixture()
        import time
        now=int(time.time())
        obs.insert(self.root,self.event,now-obs.RETENTION_SECONDS-1)
        with patch.object(obs,"MAX_ROWS",2):
            for _ in range(3): obs.insert(self.root,self.event,now)
        db=obs.connect(self.root,True)
        try:self.assertEqual(db.execute("SELECT COUNT(*) FROM attempts").fetchone()[0],2)
        finally:db.close()
    def test_concurrency(self):
        self.enable_fixture()
        with ThreadPoolExecutor(max_workers=4) as pool:
            results=list(pool.map(lambda _:obs.insert(self.root,self.event),range(12)))
        self.assertTrue(all(x in ("RECORDED","DROPPED_BUSY") for x in results))
        self.assertGreater(results.count("RECORDED"),0)
        self.assertEqual(obs.report(self.root)["observed_attempts"],results.count("RECORDED"))
        print("Concurrency fixture recorded/dropped:",results.count("RECORDED"),results.count("DROPPED_BUSY"))
        fixture_path = self.p
        self.tmp.cleanup()
        self.assertFalse(fixture_path.exists(), "Windows fixture cleanup retained an open handle")
    def test_dashboard_coverage_exact_sums_and_no_identities(self):
        self.enable_fixture()
        import time
        now = int(time.time())
        event = dict(self.event, token_usage={"input_tokens": 2**53-1, "output_tokens": 0})
        obs.insert(self.root, event, now-100)
        obs.insert(self.root, event, now-90)
        obs.insert(self.root, dict(self.event, agent_type="unknown", token_usage=None, status="failed"), now-80)
        r = obs.dashboard_report(self.root, 7, now)
        self.assertEqual(r["totals"]["attempts"],3)
        self.assertEqual(r["totals"]["usage"]["input_tokens"]["reported_sum"],str(2*(2**53-1)))
        self.assertEqual(r["totals"]["usage"]["input_tokens"]["status"],"PARTIAL")
        self.assertEqual(r["totals"]["usage"]["output_tokens"]["reported_sum"],"0")
        self.assertIsNone(r["totals"]["usage"]["total_tokens"]["reported_sum"])
        self.assertEqual(sum(x["attempts"] for x in r["by_role"]),3)
        self.assertEqual(sum(x["attempts"] for x in r["by_day"]),3)
        self.assertIn("active_threads",r["unavailable"])
        self.assertNotIn("synthetic-session",json.dumps(r))
        self.assertNotIn("workspace",json.dumps(r))

    def test_dashboard_legacy_settings_disabled_and_empty(self):
        self.cfg["version"]="0.1.0"
        (self.root/"settings.json").write_text(json.dumps(self.cfg),encoding="utf-8")
        r=obs.dashboard_report(self.root)
        self.assertEqual(r["status"],"NO_OBSERVED_EVENTS")
        self.assertFalse(r["collector_enabled"])
        self.assertIsNone(r["totals"]["usage"]["input_tokens"]["reported_sum"])
        with self.assertRaises(ValueError):
            obs.dashboard_report(self.root,True)

    def test_capture_settings_transition_is_explicit_and_reversible(self):
        before = (self.root/"settings.json").read_bytes()
        status = obs.capture_status(self.root)
        self.assertEqual(status["status"],"CONFIGURED_DISABLED")
        digest = status["settings_sha256"]
        with self.assertRaises(ValueError):
            obs.set_capture(self.root, True, digest, True, False)
        with self.assertRaises(ValueError):
            obs.set_capture(self.root, True, "0"*64, True, True)
        result = obs.set_capture(self.root, True, digest, True, True)
        self.assertEqual(result["status"],"UPDATED")
        self.assertEqual((self.root/result["backup"]).read_bytes(),before)
        self.assertEqual(obs.capture_status(self.root)["status"],"CONFIGURED_ENABLED")
        self.assertEqual(obs.insert(self.root,self.event),"RECORDED")
        disabled = obs.set_capture(self.root,False,result["settings_sha256"],True)
        self.assertEqual(disabled["status"],"UPDATED")
        self.assertEqual(obs.insert(self.root,self.event),"DISABLED")
        self.assertEqual(obs.dashboard_report(self.root)["totals"]["attempts"],1)
        self.assertFalse((self.root/"capture-change.lock").exists())

    def test_capture_respects_existing_lock(self):
        lock=self.root/"capture-change.lock"
        lock.write_text("existing",encoding="utf-8")
        with self.assertRaises(FileExistsError):
            obs.set_capture(self.root,False,obs.capture_status(self.root)["settings_sha256"],True)
        self.assertEqual(lock.read_text(encoding="utf-8"),"existing")

    def test_locked_database_bounded(self):
        self.enable_fixture()
        import time
        db=obs.connect(self.root)
        db.execute("BEGIN IMMEDIATE")
        start=time.monotonic()
        try:
            self.assertEqual(obs.insert(self.root,self.event),"DROPPED_BUSY")
            self.assertLess(time.monotonic()-start,2)
        finally:db.rollback();db.close()

    def test_insert_retries_busy_preflight_until_lock_released(self):
        self.enable_fixture()
        import threading
        import time
        db = sqlite3.connect(self.root / "metrics.sqlite3", timeout=0.15, check_same_thread=False)
        db.execute("BEGIN EXCLUSIVE")
        def release():
            time.sleep(0.20)
            db.rollback()
            db.close()
        worker = threading.Thread(target=release)
        worker.start()
        try:
            self.assertEqual(obs.insert(self.root, self.event), "RECORDED")
        finally:
            worker.join(timeout=2)
            if worker.is_alive():
                db.rollback()
                db.close()
                worker.join(timeout=1)

    def test_connect_closes_handle_when_pragma_setup_fails(self):
        connection = Mock()
        connection.execute.side_effect = sqlite3.OperationalError("synthetic pragma failure")
        obs._VALIDATED_DATABASES.clear()
        with patch.object(obs.sqlite3, "connect", return_value=connection):
            with self.assertRaises(sqlite3.OperationalError):
                obs.connect(self.root)
        connection.close.assert_called_once_with()

    def test_connect_closes_writable_handle_when_pragma_setup_fails(self):
        read = Mock()
        def read_execute(sql):
            cursor = Mock()
            if sql == "PRAGMA user_version": cursor.fetchone.return_value = (1,)
            elif sql.startswith("PRAGMA quick_check"): cursor.fetchone.return_value = ("ok",)
            elif "sqlite_master" in sql: cursor.__iter__ = Mock(return_value=iter([("attempts",)]))
            return cursor
        read.execute.side_effect = read_execute
        write = Mock()
        write.execute.side_effect = sqlite3.OperationalError("synthetic writable pragma failure")
        obs._VALIDATED_DATABASES.clear()
        with patch.object(obs.sqlite3, "connect", side_effect=[read, write]):
            with self.assertRaises(sqlite3.OperationalError):
                obs.connect(self.root)
        read.close.assert_called_once_with()
        write.close.assert_called_once_with()

    def test_quick_check_non_ok_is_reported_as_corruption(self):
        self.enable_fixture()
        obs._VALIDATED_DATABASES.clear()
        original = sqlite3.connect
        class ConnectionProxy:
            def __init__(self, db): self.db = db
            def execute(self, sql, *params):
                if sql.casefold().startswith("pragma quick_check"):
                    cursor = Mock()
                    cursor.fetchone.return_value = ("malformed synthetic page",)
                    return cursor
                return self.db.execute(sql, *params)
            def close(self): self.db.close()
        def connect(*args, **kwargs):
            db = original(*args, **kwargs)
            return ConnectionProxy(db) if "mode=ro" in str(args[0]) else db
        with patch.object(obs.sqlite3, "connect", side_effect=connect):
            with self.assertRaisesRegex(ValueError, "METRICS_DATABASE_CORRUPT"):
                obs.connect(self.root)

if __name__=="__main__":unittest.main()
