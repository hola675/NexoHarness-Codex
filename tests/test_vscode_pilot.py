"""Exercise the actual portable preparer and its intentionally incomplete fixture."""
# Version 0.4.0 | 2026-12-12
import json
import importlib.util
from unittest.mock import patch
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "tools" / "prepare-vscode-pilot.py"

class PortablePilotTests(unittest.TestCase):
    def run_prepare(self, target, *args):
        return subprocess.run([sys.executable, "-B", str(SCRIPT), "--target", str(target), *args],
                              capture_output=True, text=True, encoding="utf-8")

    def test_preview_copy_and_conflict(self):
        with tempfile.TemporaryDirectory() as temp:
            target = Path(temp).resolve() / "NexoPilot"
            preview = self.run_prepare(target, "--preview")
            self.assertEqual(preview.returncode, 0, preview.stderr)
            manifest = json.loads(preview.stdout)
            self.assertEqual(manifest["status"], "PREVIEW")
            self.assertEqual((manifest["profiles"], manifest["skills"]), (9, 9))
            self.assertFalse(target.exists())

            prepared = self.run_prepare(target)
            self.assertEqual(prepared.returncode, 0, prepared.stderr)
            record = json.loads(prepared.stdout)
            self.assertEqual(record["status"], "PREPARED")
            self.assertEqual(record["runtime"], "NOT_RUN")
            actual = sorted(p.relative_to(target).as_posix() for p in target.rglob("*") if p.is_file())
            self.assertEqual(actual, manifest["paths"])
            self.assertEqual(len(actual), 25)
            import tomllib
            policy = tomllib.loads((target / ".codex/config.toml").read_text(encoding="utf-8"))
            self.assertEqual(policy, tomllib.loads((ROOT / ".codex/config.toml").read_text(encoding="utf-8")))
            self.assertTrue(policy["agents"]["enabled"])
            self.assertEqual(policy["agents"]["max_concurrent_threads_per_session"], 4)
            self.assertTrue(policy["features"]["multi_agent_v2"]["enabled"])
            self.assertNotIn("mcp_servers", policy)
            self.assertNotIn("projects", policy)
            self.assertNotIn("hooks", policy)
            self.assertIn(".agents/skills/focused-testing/references/quality-baseline.md", actual)
            self.assertIn(".agents/skills/canonical-project-documentation/SKILL.md", actual)
            instructions = (target / "AGENTS.md").read_text(encoding="utf-8")
            self.assertIn("At most ten active canonical docs", instructions)
            self.assertIn("neutral Spanish", instructions)
            for relative in actual:
                if relative.startswith(".agents/skills/"):
                    source = ROOT / "plugins/nexo-harness" / relative.removeprefix(".agents/")
                elif relative.startswith(".codex/"):
                    source = ROOT / relative
                elif relative in ("price.py", "stock.py", "test_acceptance.py"):
                    source = ROOT / "evals/vscode-pilot" / relative
                else:
                    source = ROOT / "templates/vscode" / Path(relative).name
                self.assertEqual((target / relative).read_bytes(), source.read_bytes(), relative)

            before = {name: (target / name).read_bytes() for name in actual}
            refused = self.run_prepare(target)
            self.assertNotEqual(refused.returncode, 0)
            self.assertIn("target must not exist", refused.stderr)
            self.assertEqual(before, {name: (target / name).read_bytes() for name in actual})

            baseline = subprocess.run([sys.executable, "-B", "-m", "unittest", "-v"],
                                      cwd=target, capture_output=True, text=True, encoding="utf-8")
            self.assertNotEqual(baseline.returncode, 0)
            self.assertIn("NotImplementedError: C05: implementar", baseline.stderr)
            self.assertIn("Ran 4 tests", baseline.stderr)
            self.assertNotIn("ImportError", baseline.stderr)

    def test_global_fixture_does_not_duplicate_capabilities(self):
        with tempfile.TemporaryDirectory() as temp:
            target = Path(temp).resolve() / "global-pilot"
            result = self.run_prepare(target, "--global-install")
            self.assertEqual(result.returncode, 0, result.stderr)
            manifest = json.loads(result.stdout)
            self.assertEqual((manifest["profiles"], manifest["skills"], manifest["files"]), (0, 0, 5))
            self.assertEqual(manifest["discovery"], "user-global")
            self.assertFalse((target / ".agents").exists())
            self.assertFalse((target / ".codex").exists())
            self.assertTrue((target / "test_acceptance.py").is_file())

    def test_global_fixture_can_isolate_global_instructions(self):
        with tempfile.TemporaryDirectory() as temp:
            target = Path(temp).resolve() / "global-only-pilot"
            result = self.run_prepare(target, "--global-install", "--no-project-agents")
            self.assertEqual(result.returncode, 0, result.stderr)
            manifest = json.loads(result.stdout)
            self.assertEqual(manifest["files"], 4)
            self.assertEqual(manifest["discovery"], "user-global")
            self.assertNotIn("AGENTS.md", manifest["paths"])
            self.assertFalse((target / "AGENTS.md").exists())
            self.assertTrue((target / "docs/PROJECT-STATE.md").is_file())
            refused = self.run_prepare(target.parent / "local-only", "--no-project-agents")
            self.assertNotEqual(refused.returncode, 0)

    def test_natural_pilot_scenarios_match_global_fixture(self):
        cases = json.loads((ROOT / "evals/skills/cases.json").read_text(encoding="utf-8"))
        rows = {row["id"]: row for row in cases["nativeBootstrapCases"]}
        protocol = (ROOT / "docs/vscode-pilot.md").read_text(encoding="utf-8")
        with tempfile.TemporaryDirectory() as temp:
            target = Path(temp).resolve() / "natural-pilot"
            result = self.run_prepare(target, "--global-install", "--no-project-agents")
            self.assertEqual(result.returncode, 0, result.stderr)
            simple = rows["simple-task-negative-activation"]["scenario"]
            audit = rows["native-delegation-positive-negative"]["scenario"]
            browser = rows["managed-browser-functional-positive"]["scenario"]
            for prompt in (simple, audit, browser):
                self.assertIn(prompt, protocol)
            for path in ("price.py", "stock.py"):
                self.assertTrue((target / path).is_file())
            self.assertIn("docs/PROJECT-STATE.md", simple)
            self.assertEqual((target / "docs/PROJECT-STATE.md").read_text(encoding="utf-8").splitlines()[0],
                             "# Estado del proyecto")
            self.assertFalse((target / "AGENTS.md").exists())

    def test_missing_parent(self):
        with tempfile.TemporaryDirectory() as temp:
            target = Path(temp).resolve() / "missing" / "pilot"
            result = self.run_prepare(target)
            self.assertNotEqual(result.returncode, 0)
            self.assertFalse(target.parent.exists())

class GlobalInstallTests(unittest.TestCase):
    def invoke(self, home, action, *args):
        env = dict(os.environ, HOME=str(home), USERPROFILE=str(home),
                   CODEX_HOME=str(home / ".codex"))
        return subprocess.run([sys.executable, "-B", str(ROOT / "tools/install-codex-global.py"), action, *args],
                              env=env, capture_output=True, text=True, encoding="utf-8", timeout=60)

    def test_global_preview_install_status_remove(self):
        with tempfile.TemporaryDirectory() as temp:
            home = Path(temp).resolve()
            codex = home / ".codex"
            codex.mkdir()
            config = codex / "config.toml"
            config.write_text("# existing settings\n", encoding="utf-8")
            instructions = codex / "AGENTS.md"
            instructions.write_text("# existing instructions\n", encoding="utf-8")
            result = self.invoke(home, "preview")
            self.assertEqual(result.returncode, 0, result.stderr)
            preview = json.loads(result.stdout)
            self.assertEqual((preview["skills"], preview["agents"]), (49, 13))
            self.assertEqual(set(preview["preserved"]), {"codex/AGENTS.md", "codex/config.toml"})
            self.assertFalse((home / ".agents").exists())
            result = self.invoke(home, "install")
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(json.loads(result.stdout)["status"], "INSTALLED")
            self.assertEqual(len(list((home / ".agents/skills").glob("*/SKILL.md"))), 49)
            self.assertEqual(len(list((codex / "agents").glob("*.toml"))), 13)
            self.assertTrue((home / ".agents/vendor/agent-harness-skills/LICENSE").is_file())
            self.assertTrue((home / ".agents/skills/design-system/references/crystal-world.md").is_file())
            self.assertEqual(config.read_text(encoding="utf-8"), "# existing settings\n")
            self.assertEqual(instructions.read_text(encoding="utf-8"), "# existing instructions\n")
            self.assertEqual(json.loads(self.invoke(home, "status").stdout)["status"], "MANAGED")
            self.assertNotEqual(self.invoke(home, "install").returncode, 0)
            edited = codex / "agents/team-atlas.toml"
            original = edited.read_bytes()
            edited.write_bytes(original + b"\n# user modification\n")
            self.assertEqual(json.loads(self.invoke(home, "status").stdout)["status"], "DRIFT")
            self.assertNotEqual(self.invoke(home, "remove").returncode, 0)
            self.assertTrue(edited.is_file())
            edited.write_bytes(original)
            self.assertEqual(json.loads(self.invoke(home, "remove").stdout)["status"], "REMOVED")
            self.assertEqual(config.read_text(encoding="utf-8"), "# existing settings\n")
            self.assertEqual(instructions.read_text(encoding="utf-8"), "# existing instructions\n")
            self.assertEqual(json.loads(self.invoke(home, "status").stdout)["status"], "NOT_MANAGED")
            reinstalled = self.invoke(home, "install")
            self.assertEqual(reinstalled.returncode, 0, reinstalled.stderr)
            self.assertEqual(json.loads(self.invoke(home, "remove").stdout)["status"], "REMOVED")

    def test_runtime_owned_inventory_and_data_boundary(self):
        spec = importlib.util.spec_from_file_location("nexo_global", ROOT / "tools/install-codex-global.py")
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        with tempfile.TemporaryDirectory() as temp:
            home = Path(temp).resolve()
            codex = home / ".codex"
            data = codex / "nexo-harness/addons/learning/learning.sqlite3"
            data.parent.mkdir(parents=True)
            data.write_bytes(b"unique synthetic historical data")
            preview = json.loads(self.invoke(home, "preview").stdout)
            self.assertEqual(preview["runtimeFiles"], len(module.RUNTIME_FILES))
            runtime = codex / "nexo-harness/runtime"
            self.assertFalse(runtime.exists())
            result = self.invoke(home, "install")
            self.assertEqual(result.returncode, 0, result.stderr)
            manifest = json.loads((codex/"nexo-harness/installed.json").read_text(encoding="utf-8"))
            for relative in module.RUNTIME_FILES:
                path = runtime / relative
                self.assertEqual(path.read_bytes(), (ROOT/relative).read_bytes())
                self.assertEqual(manifest["files"][module.RUNTIME_PREFIX+relative], module.digest(path.read_bytes()))
            env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
            graph = subprocess.run([sys.executable,"-B",str(runtime/"tools/control-center.py"),
                                    "--source",str(runtime)], env=env,capture_output=True,encoding="utf-8",timeout=30)
            self.assertEqual(graph.returncode,0,graph.stderr)
            self.assertFalse(json.loads(graph.stdout)["runtime_certified"])
            unknown = runtime/"tools/extra.py"
            unknown.write_text("unowned",encoding="utf-8")
            self.assertNotEqual(self.invoke(home,"update").returncode,0)
            self.assertNotEqual(self.invoke(home,"remove").returncode,0)
            self.assertTrue(unknown.exists())
            unknown.unlink()
            config=codex/"config.toml"
            saved=config.read_bytes()
            config.write_bytes(saved+b"\n[mcp_servers.nexo-learning]\nenabled=false\n")
            self.assertNotEqual(self.invoke(home,"remove").returncode,0)
            config.write_bytes(saved)
            self.assertEqual(json.loads(self.invoke(home,"status").stdout)["runtimeFilesTracked"],len(module.RUNTIME_FILES))
            self.assertEqual(json.loads(self.invoke(home,"remove").stdout)["status"],"REMOVED")
            self.assertEqual(data.read_bytes(),b"unique synthetic historical data")
            self.assertFalse((runtime/"tools/control-center.py").exists())

    def test_runtime_collision_refuses_before_mutation(self):
        with tempfile.TemporaryDirectory() as temp:
            home=Path(temp).resolve()
            path=home/".codex/nexo-harness/runtime/tools/learning-ledger.py"
            path.parent.mkdir(parents=True)
            path.write_bytes(b"foreign runtime")
            result=self.invoke(home,"install")
            self.assertNotEqual(result.returncode,0)
            self.assertEqual(path.read_bytes(),b"foreign runtime")
            self.assertFalse((home/".agents").exists())

    def test_global_collision_refuses_before_write(self):
        with tempfile.TemporaryDirectory() as temp:
            home = Path(temp).resolve()
            existing = home / ".agents/skills/design-system/SKILL.md"
            existing.parent.mkdir(parents=True)
            existing.write_bytes(b"unowned")
            result = self.invoke(home, "install")
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(existing.read_bytes(), b"unowned")
            self.assertFalse((home / ".codex").exists())

    def test_update_and_recovery_of_interrupted_delta(self):
        spec = importlib.util.spec_from_file_location("nexo_global", ROOT / "tools/install-codex-global.py")
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        for recovery in ("resume", "rollback"):
            with self.subTest(recovery=recovery), tempfile.TemporaryDirectory() as temp:
                home = Path(temp).resolve()
                self.assertEqual(self.invoke(home, "install").returncode, 0)
                codex = home / ".codex"
                manifest = codex / "nexo-harness/installed.json"
                record = json.loads(manifest.read_text(encoding="utf-8"))
                # Simulate a previous managed release with a different agent.
                target = codex / "agents/team-atlas.toml"
                desired = target.read_bytes()
                previous = desired + b"\n# previous release\n"
                target.write_bytes(previous)
                record["version"] = "0.0.1-fixture"
                record["files"]["codex/agents/team-atlas.toml"] = module.digest(previous)
                manifest.write_text(json.dumps(record), encoding="utf-8")
                prior_manifest = manifest.read_bytes()
                preview = self.invoke(home, "update-preview")
                self.assertEqual(preview.returncode, 0, preview.stderr)
                self.assertEqual(json.loads(preview.stdout)["replaced"], 1)
                self.assertEqual(target.read_bytes(), previous)
                self.assertEqual(manifest.read_bytes(), prior_manifest)
                original = module.transition_file
                def interrupt(path, before, after, operation):
                    original(path, before, after, operation)
                    if path == target:
                        raise OSError("synthetic interruption after first replacement")
                with patch.object(module, "roots", return_value=(home, codex)):
                    with patch.object(module, "transition_file", side_effect=interrupt):
                        with self.assertRaisesRegex(OSError, "synthetic interruption"):
                            module.run("update")
                self.assertEqual(target.read_bytes(), desired)
                self.assertEqual(manifest.read_bytes(), prior_manifest)
                self.assertEqual(json.loads(self.invoke(home, "status").stdout)["status"], "INTERRUPTED")
                self.assertNotEqual(self.invoke(home, recovery).returncode, 0)
                self.assertNotEqual(self.invoke(home, "update").returncode, 0)
                # Unknown content must not be overwritten even during recovery.
                target.write_bytes(b"unexpected user edit")
                self.assertNotEqual(self.invoke(home, recovery, "--confirm-quiescent").returncode, 0)
                self.assertEqual(target.read_bytes(), b"unexpected user edit")
                target.write_bytes(desired)
                result = self.invoke(home, recovery, "--confirm-quiescent")
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(target.read_bytes(), desired if recovery == "resume" else previous)
                self.assertFalse((codex / "nexo-harness/operation.lock").exists())
                self.assertEqual(json.loads(self.invoke(home, "status").stdout)["status"], "MANAGED")
                if recovery == "rollback":
                    self.assertEqual(manifest.read_bytes(), prior_manifest)
                    update = self.invoke(home, "update")
                    self.assertEqual(update.returncode, 0, update.stderr)
                    self.assertEqual(json.loads(update.stdout)["status"], "UPDATED")
                self.assertEqual(json.loads(self.invoke(home, "update").stdout)["status"], "UNCHANGED")
                self.assertEqual(json.loads(self.invoke(home, "remove").stdout)["status"], "REMOVED")

    def test_update_add_remove_and_manifest_boundary(self):
        spec = importlib.util.spec_from_file_location("nexo_global", ROOT / "tools/install-codex-global.py")
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        with tempfile.TemporaryDirectory() as temp:
            home = Path(temp).resolve()
            codex = home / ".codex"
            codex.mkdir()
            config = codex / "config.toml"
            config.write_bytes(b"# personal settings\n")
            self.assertEqual(self.invoke(home, "install").returncode, 0)
            manifest = codex / "nexo-harness/installed.json"
            record = json.loads(manifest.read_text(encoding="utf-8"))
            legacy = codex / "agents/team-legacy.toml"
            legacy.write_bytes(b"# synthetic retired component\n")
            record["files"]["codex/agents/team-legacy.toml"] = module.digest(legacy.read_bytes())
            new = codex / "agents/team-agora.toml"
            desired = new.read_bytes()
            new.unlink()
            del record["files"]["codex/agents/team-agora.toml"]
            record["version"] = "0.0.1-fixture"
            manifest.write_text(json.dumps(record), encoding="utf-8")
            prior = manifest.read_bytes()
            result = self.invoke(home, "update-preview")
            self.assertEqual(result.returncode, 0, result.stderr)
            preview = json.loads(result.stdout)
            self.assertEqual((preview["added"], preview["removed"]), (1, 1))
            self.assertFalse(new.exists())
            self.assertTrue(legacy.exists())
            original = module.transition_file
            def interrupt(path, before, after, operation):
                original(path, before, after, operation)
                if path == manifest:
                    raise OSError("synthetic interruption after manifest")
            with patch.object(module, "roots", return_value=(home, codex)):
                with patch.object(module, "transition_file", side_effect=interrupt):
                    with self.assertRaisesRegex(OSError, "synthetic interruption"):
                        module.run("update")
            self.assertEqual(new.read_bytes(), desired)
            self.assertFalse(legacy.exists())
            self.assertNotEqual(manifest.read_bytes(), prior)
            # Even after manifest publication the pending journal supports rollback.
            result = self.invoke(home, "rollback", "--confirm-quiescent")
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(manifest.read_bytes(), prior)
            self.assertFalse(new.exists())
            self.assertTrue(legacy.exists())
            result = self.invoke(home, "update")
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(new.read_bytes(), desired)
            self.assertFalse(legacy.exists())
            self.assertEqual(config.read_bytes(), b"# personal settings\n")
            self.assertFalse(list(home.rglob("*.nexo-*.tmp")))
            self.assertFalse((codex / "nexo-harness/operation.lock").exists())
            self.assertEqual(json.loads(self.invoke(home, "status").stdout)["status"], "MANAGED")

    def test_update_refreshes_only_managed_unchanged_instructions(self):
        spec = importlib.util.spec_from_file_location("nexo_global", ROOT / "tools/install-codex-global.py")
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        for managed in (True, False):
            with self.subTest(managed=managed), tempfile.TemporaryDirectory() as temp:
                home = Path(temp).resolve()
                codex = home / ".codex"
                codex.mkdir()
                instructions = codex / "AGENTS.md"
                previous = b"# prior instructions\n"
                if not managed:
                    instructions.write_bytes(previous)
                installed = self.invoke(home, "install")
                self.assertEqual(installed.returncode, 0, installed.stderr)
                manifest = codex / "nexo-harness/installed.json"
                record = json.loads(manifest.read_text(encoding="utf-8"))
                config = codex / "config.toml"
                prior_config = b"# older managed settings\n"
                config.write_bytes(prior_config)
                record["files"]["codex/config.toml"] = module.digest(prior_config)
                record["version"] = "0.0.1-fixture"
                if managed:
                    instructions.write_bytes(previous)
                    record["files"]["codex/AGENTS.md"] = module.digest(previous)
                else:
                    self.assertNotIn("codex/AGENTS.md", record["files"])
                manifest.write_text(json.dumps(record), encoding="utf-8")
                prior = manifest.read_bytes()
                preview = self.invoke(home, "update-preview")
                self.assertEqual(preview.returncode, 0, preview.stderr)
                result = json.loads(preview.stdout)
                self.assertEqual(result["replaced"], int(managed))
                self.assertEqual(instructions.read_bytes(), previous)
                self.assertEqual(manifest.read_bytes(), prior)
                if managed:
                    instructions.write_bytes(b"# user edited managed instructions\n")
                    self.assertNotEqual(self.invoke(home, "update").returncode, 0)
                    self.assertEqual(instructions.read_bytes(), b"# user edited managed instructions\n")
                    instructions.write_bytes(previous)
                updated = self.invoke(home, "update")
                self.assertEqual(updated.returncode, 0, updated.stderr)
                desired = (ROOT / "templates/vscode/AGENTS.md").read_bytes()
                self.assertEqual(instructions.read_bytes(), desired if managed else previous)
                self.assertEqual(config.read_bytes(), prior_config)
                self.assertEqual(json.loads(self.invoke(home, "status").stdout)["status"], "MANAGED")
                self.assertEqual(json.loads(self.invoke(home, "update").stdout)["status"], "UNCHANGED")

if __name__ == "__main__":
    unittest.main()
