"""Synthetic diagnostic coverage, no real user directory or native execution."""
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("doctor_plus", ROOT/"tools/doctor-plus.py")
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)


class DoctorPlusTests(unittest.TestCase):
    def test_empty_and_pending_are_read_only(self):
        with tempfile.TemporaryDirectory() as d:
            home = Path(d).resolve()
            codex = home/".codex"
            result = m.diagnose(home, codex)
            self.assertFalse(codex.exists())
            self.assertFalse(result["runtime_certified"])
            self.assertIn("MISSING", {r["status"] for r in result["checks"]})
            state = codex/"nexo-harness"
            state.mkdir(parents=True)
            lock = state/"mcp-config.lock"
            lock.write_text("private pending", encoding="utf-8")
            result = m.diagnose(home, codex, True)
            self.assertEqual(result["checks"][0]["status"],"BLOCKED")
            self.assertEqual(len(result["checks"]),1)
            self.assertEqual(lock.read_text(encoding="utf-8"),"private pending")
            self.assertNotIn("private pending",json.dumps(result))

    def test_installed_graph_config_and_drift(self):
        with tempfile.TemporaryDirectory() as d:
            home = Path(d).resolve()
            codex = home/".codex"
            env = dict(os.environ, HOME=str(home), USERPROFILE=str(home), CODEX_HOME=str(codex))
            p = subprocess.run([sys.executable,"-B",str(ROOT/"tools/install-codex-global.py"),"install"],
                               env=env,capture_output=True,timeout=60)
            self.assertEqual(p.returncode,0,p.stderr)
            config=codex/"config.toml"
            config.write_bytes(config.read_bytes()+b'\n# PRIVATE_SENTINEL\n')
            config.write_bytes(config.read_bytes()+b'\n[hooks.state."fixture"]\ntrusted_hash = "fixture-trust"\n')
            before=config.read_bytes()
            r=m.diagnose(home,codex)
            rows={x["component"]:x for x in r["checks"]}
            self.assertEqual(rows["runtime-inventory"]["status"],"CHECKED")
            self.assertEqual(rows["skill-presence"]["evidence"]["physical_files"],49)
            self.assertEqual(rows["skill-presence"]["evidence"]["discovery"],"UNKNOWN")
            self.assertEqual(rows["skill-presence"]["evidence"]["execution"],"NOT_OBSERVED")
            self.assertEqual(rows["skill-presence"]["evidence"]["activity"], {
                "installed":"PRESENT", "discovered":"UNKNOWN", "enabled":"UNKNOWN",
                "session_available":"UNKNOWN", "invoked":"NOT_OBSERVED",
                "executed":"NOT_OBSERVED", "verified":"NOT_OBSERVED"})
            self.assertEqual(rows["agent-profile-presence"]["evidence"]["physical_files"],13)
            self.assertEqual(rows["agent-profile-presence"]["evidence"]["delegation"],"NOT_OBSERVED")
            self.assertEqual(rows["code-coordinator"]["evidence"]["identity"],"ROOT_CODE_COORDINATOR_DECLARED")
            self.assertEqual(rows["code-coordinator"]["evidence"]["delegation"],"NOT_OBSERVED")
            self.assertEqual(rows["code-coordinator"]["evidence"]["native_availability"],"UNKNOWN")
            self.assertEqual(rows["global-instruction-precedence"]["evidence"]["global_agents_md_effective"],"CANDIDATE")
            self.assertEqual(rows["configuration"]["status"],"CHECKED")
            self.assertEqual(rows["control-center"]["status"],"CHECKED")
            self.assertEqual(rows["nexo-learning"]["status"],"MISSING")
            self.assertFalse(rows["observability-hook"]["evidence"]["inline_hooks_present"])
            self.assertTrue(rows["observability-hook"]["evidence"]["native_hook_state_present"])
            self.assertNotIn("fixture-trust",json.dumps(r))
            self.assertNotIn("PRIVATE_SENTINEL",json.dumps(r))
            self.assertFalse(r["runtime_certified"])
            self.assertEqual(config.read_bytes(),before)
            path=codex/"nexo-harness/runtime/tools/control-center.py"
            path.write_bytes(path.read_bytes()+b"\n# drift\n")
            r=m.diagnose(home,codex)
            rows={x["component"]:x for x in r["checks"]}
            self.assertEqual(rows["runtime-inventory"]["status"],"ATTENTION")
            self.assertEqual(rows["control-center"]["status"],"BLOCKED")

    def test_global_override_shadowing_is_reported_without_reading_content(self):
        with tempfile.TemporaryDirectory() as d:
            home=Path(d).resolve(); codex=home/".codex"
            codex.mkdir(parents=True)
            override=codex/"AGENTS.override.md"
            override.write_text("PRIVATE_OVERRIDE_SENTINEL",encoding="utf-8")
            result=m.diagnose(home,codex)
            row=next(x for x in result["checks"] if x["component"]=="global-instruction-precedence")
            self.assertEqual(row["status"],"ATTENTION")
            self.assertTrue(row["evidence"]["global_override_present"])
            self.assertEqual(row["evidence"]["global_agents_md_effective"],"SHADOWED")
            self.assertNotIn("PRIVATE_OVERRIDE_SENTINEL",json.dumps(result))


if __name__=="__main__":
    unittest.main()
