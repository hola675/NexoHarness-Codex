"""Exercise the actual portable preparer and its intentionally incomplete fixture."""
# Version 0.3.0 | 2026-12-09
import json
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
            self.assertIn(".agents/skills/focused-testing/references/quality-baseline.md", actual)
            self.assertIn(".agents/skills/canonical-project-documentation/SKILL.md", actual)
            self.assertIn("máximo diez documentos", (target / "AGENTS.md").read_text(encoding="utf-8").lower())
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

    def test_missing_parent(self):
        with tempfile.TemporaryDirectory() as temp:
            target = Path(temp).resolve() / "missing" / "pilot"
            result = self.run_prepare(target)
            self.assertNotEqual(result.returncode, 0)
            self.assertFalse(target.parent.exists())

class GlobalInstallTests(unittest.TestCase):
    def invoke(self, home, action):
        env = dict(os.environ, HOME=str(home), USERPROFILE=str(home),
                   CODEX_HOME=str(home / ".codex"))
        return subprocess.run([sys.executable, "-B", str(ROOT / "tools/install-codex-global.py"), action],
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
            self.assertEqual((preview["skills"], preview["agents"]), (49, 12))
            self.assertEqual(set(preview["preserved"]), {"codex/AGENTS.md", "codex/config.toml"})
            self.assertFalse((home / ".agents").exists())
            result = self.invoke(home, "install")
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(json.loads(result.stdout)["status"], "INSTALLED")
            self.assertEqual(len(list((home / ".agents/skills").glob("*/SKILL.md"))), 49)
            self.assertEqual(len(list((codex / "agents").glob("*.toml"))), 12)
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

if __name__ == "__main__":
    unittest.main()
