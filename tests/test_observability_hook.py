"""Synthetic hook declaration and preservation checks."""
import importlib.util
import json
import os
import subprocess
import sys
import tempfile
from unittest.mock import patch
from pathlib import Path
import unittest

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location("hook",ROOT/"tools/manage-observability-hook.py")
m=importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)


class HookTests(unittest.TestCase):
    def setUp(self):
        self.group=m.make_group("C:/Python/python.exe","C:/Path with space/observability-collector.py","C:/Data")
        self.raw=b'{"description":"preserve","hooks":{"Stop":[{"hooks":[{"type":"command","command":"existing"}]}]}}'

    def test_registration_remove_and_no_duplicate(self):
        after,_=m.plan(self.raw,"register",self.group)
        obj=json.loads(after)
        self.assertEqual(obj["hooks"]["Stop"],json.loads(self.raw)["hooks"]["Stop"])
        self.assertEqual(obj["hooks"][m.EVENT],[self.group])
        self.assertIn("& 'C:/Python/python.exe'",self.group["hooks"][0]["commandWindows"])
        self.assertIn("'-I' '-B'",self.group["hooks"][0]["commandWindows"])
        self.assertEqual(m.plan(after,"register",self.group)[0],after)
        removed,_=m.plan(after,"remove",self.group,m.fingerprint(self.group))
        self.assertEqual(json.loads(removed),json.loads(self.raw))

    def test_legacy_requires_exact_single_group(self):
        obj=json.loads(self.raw)
        old={"hooks":[{"type":"command","command":"python C:/observability/observability-collector.py collect"}]}
        obj["hooks"][m.EVENT]=[old]
        raw=json.dumps(obj).encode()
        self.assertEqual(m.plan(raw,"status",self.group)[1][0]["kind"],"LEGACY_CANDIDATE")
        for action in ("register","remove","replace-legacy"):
            with self.assertRaises(ValueError):
                m.plan(raw,action,self.group,"0"*64)
        new,_=m.plan(raw,"replace-legacy",self.group,m.fingerprint(old))
        self.assertEqual(json.loads(new)["hooks"][m.EVENT],[self.group])
        obj["hooks"][m.EVENT].append(old)
        with self.assertRaises(ValueError):
            m.plan(json.dumps(obj).encode(),"replace-legacy",self.group,m.fingerprint(old))

    def test_native_state_is_not_an_inline_hook(self):
        for cfg in ({}, {"hooks": {}}, {"hooks": {"state": {}}},
                    {"hooks": {"state": {"fixture": {"trusted_hash": "a"*64, "enabled": True}}}}):
            self.assertFalse(m.inline_hooks_present(cfg))
        for cfg in ({"hooks": None}, {"hooks": []}, {"hooks": {"state": []}},
                    {"hooks": {"state": {}, "PostModelRequest": []}},
                    {"hooks": {"future_event": []}}):
            self.assertTrue(m.inline_hooks_present(cfg))

    def test_state_only_preview_preserves_config_and_rejects_real_inline(self):
        with tempfile.TemporaryDirectory() as d:
            home = Path(d).resolve()
            codex = home / ".codex"
            env = dict(os.environ, HOME=str(home), USERPROFILE=str(home), CODEX_HOME=str(codex))
            proc = subprocess.run([sys.executable, "-B", str(ROOT/"tools/install-codex-global.py"), "install"],
                                  env=env, capture_output=True, timeout=60)
            self.assertEqual(proc.returncode, 0, proc.stderr)
            config = codex / "config.toml"
            state = codex / "nexo-harness"
            data = state / "addons/observability"
            workspace = home / "workspace"
            workspace.mkdir()
            proc = subprocess.run([sys.executable, "-B", str(ROOT/"tools/observability-collector.py"),
                                   "--root", str(data), "init", "--allow-root", str(workspace)],
                                  capture_output=True, timeout=30)
            self.assertEqual(proc.returncode, 0, proc.stderr)
            original = config.read_bytes() + b'\n[hooks.state."fixture"]\ntrusted_hash = "fixture-trust"\n'
            config.write_bytes(original)
            old = {"hooks": [{"type": "command", "command": "python C:/observability/observability-collector.py collect"}]}
            hooks = codex / "hooks.json"
            raw = json.dumps({"hooks": {m.EVENT: [old]}}).encode()
            hooks.write_bytes(raw)
            key = m.fingerprint(old)
            with patch.object(m.install, "roots", return_value=(home, codex)):
                status = m.run("status")
                self.assertFalse(status["inline_hooks_present"])
                self.assertTrue(status["native_hook_state_present"])
                preview = m.run("replace-legacy", expect_group=key)
                self.assertEqual(preview["status"], "PREVIEW")
                self.assertEqual(config.read_bytes(), original)
                self.assertEqual(hooks.read_bytes(), raw)
                self.assertFalse((state/"mcp-config.lock").exists())
                for extra in (b'\n[[hooks.PostModelRequest]]\nmatcher = ".*"\n',):
                    config.write_bytes(original + extra)
                    self.assertTrue(m.run("status")["inline_hooks_present"])
                    with self.assertRaises(ValueError):
                        m.run("replace-legacy", expect_group=key)
                    self.assertEqual(hooks.read_bytes(), raw)
                config.write_bytes(original)
                self.assertEqual(m.run("status")["config_sha256"], m.install.digest(original))

    def test_duplicate_json_and_marker_drift(self):
        with self.assertRaises(ValueError):
            m.parse_hooks(b'{"hooks":{},"hooks":{}}')
        changed=json.loads(json.dumps(self.group))
        changed["hooks"][0]["timeout"]=99
        raw=json.dumps({"hooks":{m.EVENT:[changed]}}).encode()
        self.assertEqual(m.plan(raw,"status",self.group)[1][0]["kind"],"MANAGED_MARKER_DRIFT")
        with self.assertRaises(ValueError):
            m.plan(raw,"remove",self.group,m.fingerprint(changed))


if __name__=="__main__":
    unittest.main()
