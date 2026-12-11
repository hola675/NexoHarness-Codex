"""Source graph and offline dashboard contract."""
import importlib.util
import json
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("control", ROOT / "tools/control-center.py")
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)


class ControlCenterTests(unittest.TestCase):
    def test_graph_catalog_relationships_and_provenance(self):
        graph = m.build_graph(ROOT)
        self.assertFalse(graph["runtime_certified"])
        self.assertEqual(graph["ledger_status"], "not-requested")
        nodes = {n["id"]: n for n in graph["nodes"]}
        self.assertEqual(sum(n["kind"] == "agent" for n in nodes.values()), 13)
        self.assertEqual(sum(n["kind"] == "skill" for n in nodes.values()), 49)
        self.assertEqual(nodes["own:nexo-context-output"]["version"], "0.2.0")
        self.assertEqual(nodes["own:nexo-learning"]["version"], "0.5.0")
        self.assertIn("own:nexo-learning:propose", nodes)
        self.assertTrue(any(e["from"] == "component:plugin-packager" and e["to"] == "component:harness-workflow" and e["relation"] == "depends-on" for e in graph["edges"]))
        self.assertTrue(all(e["from"] in nodes and e["to"] in nodes for e in graph["edges"]))
        self.assertTrue(all(e["evidence"] in ("declared", "static", "ledger-record") for e in graph["edges"]))
        self.assertEqual(graph["source_fingerprint"], m.build_graph(ROOT)["source_fingerprint"])

    def test_html_escapes_injected_markup_and_is_offline(self):
        template = (ROOT / "tools/control-center.html").read_text(encoding="utf-8")
        malicious = {"label": "</script><script>alert(1)</script>&"}
        page = m.render_html(malicious, template)
        self.assertNotIn(malicious["label"], page)
        self.assertIn("\\u003c/script\\u003e", page)
        self.assertIn("connect-src 'none'", page)
        self.assertIn("textContent", page)
        self.assertNotIn("<!--GRAPH_DATA-->", page)
        payload = page.split('id="data">', 1)[1].split("</script>", 1)[0]
        self.assertEqual(json.loads(payload), malicious)

    def test_cli_exclusive_output(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d).resolve() / "center.html"
            cmd = [sys.executable, "-B", str(ROOT / "tools/control-center.py"), "--source", str(ROOT), "--format", "html", "--output", str(path)]
            run = subprocess.run(cmd, capture_output=True, timeout=20)
            self.assertEqual(run.returncode, 0, run.stderr)
            first = path.read_bytes()
            self.assertIn(b"Nexo Control Center", first)
            run = subprocess.run(cmd, capture_output=True, timeout=20)
            self.assertNotEqual(run.returncode, 0)
            self.assertEqual(path.read_bytes(), first)

    def test_legacy_ledger_read_only_and_no_creation(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d).resolve()
            path = root / "learning.sqlite3"
            with self.assertRaises(ValueError):
                m.build_graph(ROOT, root)
            self.assertFalse(path.exists())
            db = sqlite3.connect(path)
            try:
                db.execute("PRAGMA user_version=1")
                db.commit()
            finally:
                db.close()
            before = path.read_bytes()
            graph = m.build_graph(ROOT, root)
            self.assertEqual(graph["ledger_status"], "unsupported-schema-1")
            self.assertEqual(path.read_bytes(), before)

    def test_proposals_only_export_metadata(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d).resolve()
            db = sqlite3.connect(root / "learning.sqlite3")
            db.executescript("CREATE TABLE proposals(id TEXT,target TEXT,baseline TEXT,state TEXT,payload TEXT,updated INT); PRAGMA user_version=3;")
            db.execute("INSERT INTO proposals VALUES(?,?,?,?,?,?)", ("a"*64,"context-budget","b"*40,"draft",json.dumps({"risk":"medium","affected_components":["context-budget"],"change":"PRIVATE TEST PROSE"}),1))
            db.commit()
            db.close()
            graph = m.build_graph(ROOT, root)
            self.assertEqual(graph["ledger_status"], "read-only-v3")
            self.assertNotIn("PRIVATE TEST PROSE", json.dumps(graph))
            self.assertTrue(any(e["from"]=="proposal:"+"a"*64 and e["to"]=="component:context-budget" and e["evidence"]=="ledger-record" for e in graph["edges"]))


if __name__ == "__main__":
    unittest.main()
