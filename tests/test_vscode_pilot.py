"""Exercise the actual portable preparer and its intentionally incomplete fixture."""
# Version 0.3.0 | 2026-12-09
import json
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

    def test_missing_parent(self):
        with tempfile.TemporaryDirectory() as temp:
            target = Path(temp).resolve() / "missing" / "pilot"
            result = self.run_prepare(target)
            self.assertNotEqual(result.returncode, 0)
            self.assertFalse(target.parent.exists())

if __name__ == "__main__":
    unittest.main()
