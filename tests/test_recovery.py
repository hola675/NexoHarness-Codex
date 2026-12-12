"""Recovery tests use only synthetic SQLite and configuration fixtures."""
import importlib.util
import json
from pathlib import Path
import sqlite3
import tempfile
import unittest
from unittest.mock import Mock, patch

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location("recovery",ROOT/"tools/manage-recovery.py")
m=importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)


class RecoveryTests(unittest.TestCase):
    def test_open_db_closes_handle_when_initialization_fails(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "metrics.sqlite3"
            path.write_bytes(b"synthetic database placeholder")
            connection = Mock()
            connection.execute.side_effect = sqlite3.OperationalError("synthetic pragma failure")
            with patch.object(m.sqlite3, "connect", return_value=connection):
                with self.assertRaises(sqlite3.OperationalError):
                    m.open_db(path)
            connection.close.assert_called_once_with()

    def test_sqlite_copy_closes_source_if_destination_open_fails(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            source = root / "metrics.sqlite3"
            destination = root / "backup.sqlite3"
            source.write_bytes(b"synthetic source placeholder")
            source_db = Mock()
            write_placeholder = lambda path, data, verify_acl=False: Path(path).write_bytes(data)
            with patch.object(m, "inspect_db", return_value={"schema": 1}), \
                    patch.object(m, "write_private", side_effect=write_placeholder), \
                    patch.object(m, "open_db", return_value=source_db), \
                    patch.object(m.sqlite3, "connect", side_effect=sqlite3.OperationalError("synthetic destination failure")):
                with self.assertRaises(sqlite3.OperationalError):
                    m.sqlite_copy(source, destination, "observability")
            source_db.close.assert_called_once_with()

    def test_wal_backup_and_verified_copy(self):
        with tempfile.TemporaryDirectory() as d:
            home=Path(d).resolve()
            state=home/".codex/nexo-harness"
            root=state/"addons/observability"
            root.mkdir(parents=True)
            path=root/"metrics.sqlite3"
            db=sqlite3.connect(path)
            try:
                db.execute("PRAGMA journal_mode=WAL")
                db.executescript("CREATE TABLE attempts(id INTEGER PRIMARY KEY); PRAGMA user_version=1; INSERT INTO attempts VALUES(7);")
                db.commit()
                r=m.create_backup(state,"observability")
                self.assertEqual(r["backup"]["integrity"],"PASS")
                restored=m.recover_copy(state,r["backup_id"])
                copy=state/"recovery"/restored["backup_id"]/"metrics.sqlite3"
                check=sqlite3.connect(copy)
                try:
                    self.assertEqual(check.execute("SELECT id FROM attempts").fetchall(),[(7,)])
                finally:
                    check.close()
                self.assertEqual(db.execute("SELECT id FROM attempts").fetchall(),[(7,)])
                (state/"recovery"/r["backup_id"]/"metrics.sqlite3").write_bytes(b"tampered")
                with self.assertRaises(ValueError):
                    m.recover_copy(state,r["backup_id"])
            finally:
                db.close()

    def test_learning_rehearsal_preserves_original(self):
        spec=importlib.util.spec_from_file_location("ledger",ROOT/"tools/learning-ledger.py")
        ledger=importlib.util.module_from_spec(spec)
        spec.loader.exec_module(ledger)
        with tempfile.TemporaryDirectory() as d:
            state=Path(d).resolve()
            root=state/"addons/learning"
            ledger.init(root)
            db=sqlite3.connect(root/"learning.sqlite3")
            try:
                db.executescript("DROP TABLE human_decisions; PRAGMA user_version=3;")
            finally:
                db.close()
            before=(root/"learning.sqlite3").read_bytes()
            result=m.create_backup(state,"learning",True)
            self.assertEqual(result["rehearsal"]["from_schema"],3)
            self.assertEqual(result["rehearsal"]["to_schema"],4)
            self.assertEqual((root/"learning.sqlite3").read_bytes(),before)
            self.assertEqual(m.load_backup(state,result["backup_id"])[1]["backup"]["schema"],3)

    def test_config_reconcile_exact_before_after_and_unknown(self):
        with tempfile.TemporaryDirectory() as d:
            codex=Path(d).resolve()
            state=codex/"nexo-harness"
            state.mkdir()
            path=codex/"config.toml"
            lock=state/"mcp-config.lock"
            before,after=b"model='old'\n",b"model='old'\n# new\n"
            record={"schema":1,"operation":"a"*32,"action":"register","server":"nexo-learning",
                    "before_sha256":m.install.digest(before),"after_sha256":m.install.digest(after)}
            for data,expected in ((before,"BEFORE_VERIFIED"),(after,"AFTER_VERIFIED")):
                path.write_bytes(data)
                lock.write_text(json.dumps(record),encoding="utf-8")
                p=m.config_reconciliation(codex,state)
                self.assertEqual(p["status"],expected)
                with self.assertRaises(ValueError):
                    m.config_reconciliation(codex,state,True,"0"*64,True)
                self.assertEqual(m.config_reconciliation(codex,state,True,p["lock_sha256"],True)["status"],"RECONCILED_WITHOUT_REPLAY")
                self.assertEqual(path.read_bytes(),data)
                self.assertFalse(lock.exists())
            path.write_bytes(b"external change")
            lock.write_text(json.dumps(record),encoding="utf-8")
            p=m.config_reconciliation(codex,state)
            self.assertEqual(p["status"],"MANUAL_REVIEW")
            with self.assertRaises(ValueError):
                m.config_reconciliation(codex,state,True,p["lock_sha256"],True)
            self.assertTrue(lock.exists())

    def test_private_and_legacy_config_backup_reconciliation(self):
        with tempfile.TemporaryDirectory() as d:
            codex=Path(d).resolve()
            state=codex/"nexo-harness"
            state.mkdir()
            path=codex/"config.toml"
            before,after=b"model='old'\n",b"model='new'\n"
            path.write_bytes(after)
            op="b"*32
            name="mcp-"+op+".bak"
            private=m.manager.private_config_dir(state)
            m.manager.write_private_config(private/name,before)
            record={"schema":1,"operation":op,"action":"register","server":"nexo-learning",
                    "before_sha256":m.install.digest(before),"after_sha256":m.install.digest(after),
                    "backup":name,"backup_scope":"private-configuration"}
            lock=state/"mcp-config.lock"
            lock.write_text(json.dumps(record),encoding="utf-8")
            self.assertEqual(m.config_reconciliation(codex,state)["status"],"AFTER_VERIFIED")
            del record["backup_scope"]
            (state/name).write_bytes(before)
            lock.write_text(json.dumps(record),encoding="utf-8")
            self.assertEqual(m.config_reconciliation(codex,state)["status"],"AFTER_VERIFIED")

    def test_preview_and_pending_lock_no_mutation(self):
        with tempfile.TemporaryDirectory() as d:
            home=Path(d).resolve()
            codex=home/".codex"
            root=codex/"nexo-harness/addons/observability"
            root.mkdir(parents=True)
            db=sqlite3.connect(root/"metrics.sqlite3")
            try:
                db.executescript("CREATE TABLE attempts(id INTEGER PRIMARY KEY); PRAGMA user_version=1;")
            finally:
                db.close()
            with patch.object(m.install,"roots",return_value=(home,codex)):
                self.assertEqual(m.run("backup","observability")["status"],"PREVIEW")
                self.assertFalse((codex/"nexo-harness/recovery").exists())
                with self.assertRaises(ValueError):
                    m.run("backup","observability",apply=True)
                lock=codex/"nexo-harness/mcp-config.lock"
                lock.write_bytes(b"pending")
                with self.assertRaises(ValueError):
                    m.run("backup","observability",apply=True,confirm_quiescent=True,confirm_private_acl=True)
                self.assertEqual(lock.read_bytes(),b"pending")


if __name__=="__main__":
    unittest.main()
