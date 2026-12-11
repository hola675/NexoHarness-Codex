"""Exercise the launcher using a synthetic user profile only."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT=Path(__file__).resolve().parents[1]


class ManagerTests(unittest.TestCase):
    def test_global_entry_status_and_source_boundaries(self):
        with tempfile.TemporaryDirectory() as d:
            home=Path(d).resolve()
            codex=home/".codex"
            env=dict(os.environ,HOME=str(home),USERPROFILE=str(home),CODEX_HOME=str(codex))
            def run(script,*args):
                return subprocess.run([sys.executable,"-I","-B",str(script),*args],
                    env=env,capture_output=True,timeout=90)
            manager=ROOT/"tools/nexo-manager.py"
            p=run(manager,"install")
            self.assertEqual(p.returncode,0,p.stderr)
            self.assertFalse(codex.exists())
            self.assertEqual(json.loads(p.stdout)["status"],"PREVIEW")
            p=run(manager,"install","--apply","--confirm-quiescent")
            self.assertEqual(p.returncode,0,p.stderr)
            runtime=codex/"nexo-harness/runtime"
            installed=runtime/"tools/nexo-manager.py"
            self.assertTrue((runtime/"NexoHarness.cmd").is_file())
            p=run(installed,"status")
            self.assertEqual(p.returncode,0,p.stderr)
            self.assertEqual(json.loads(p.stdout)["status"],"MANAGED")
            p=run(installed,"doctor")
            self.assertEqual(p.returncode,0,p.stderr)
            self.assertFalse(json.loads(p.stdout)["runtime_certified"])
            p=run(installed,"mcp","status")
            self.assertEqual(p.returncode,0,p.stderr)
            self.assertEqual(json.loads(p.stdout)["servers"]["nexo-learning"],"ABSENT")
            self.assertNotEqual(run(installed,"update").returncode,0)
            p=run(installed,"update","--source",str(ROOT))
            self.assertEqual(p.returncode,0,p.stderr)
            self.assertEqual(json.loads(p.stdout)["status"],"UPDATE_PREVIEW")
            self.assertNotEqual(run(runtime/"tools/install-codex-global.py","update").returncode,0)
            self.assertNotEqual(run(installed,"remove","--source",str(ROOT)).returncode,0)
            self.assertNotEqual(run(installed,"capture","--root="+str(home),"capture-status").returncode,0)
            self.assertNotEqual(run(installed,"review","--proposal","a"*64).returncode,0)
            self.assertFalse((codex/"nexo-harness/addons").exists())
            if os.name == "nt":
                for args in (("mcp","status"),("hooks","status"),("capture","capture-status"),
                             ("recovery","status"),("doctor","--check-databases")):
                    q=subprocess.run([str(runtime/"NexoHarness.cmd"),*args],env=env,
                                     capture_output=True,timeout=90)
                    self.assertNotIn(b"Invalid action",q.stdout)
                    self.assertNotEqual(q.returncode,2)


if __name__=="__main__":
    unittest.main()
