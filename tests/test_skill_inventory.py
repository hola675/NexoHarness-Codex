"""Check evaluation coverage against the plugin catalog; not a runtime test."""
import json
import re
import subprocess
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]

class SkillInventoryTests(unittest.TestCase):
    def test_case_coverage(self):
        catalog = json.loads((ROOT / "catalog/components.json").read_text(encoding="utf-8"))
        matrix = json.loads((ROOT / "evals/skills/cases.json").read_text(encoding="utf-8"))
        self.assertEqual(matrix["schemaVersion"], 1)
        expected = [c["id"] for c in catalog["components"] if c["kind"] == "skill"]
        actual = [c["skill"] for c in matrix["cases"]]
        self.assertCountEqual(expected, actual)
        self.assertEqual(len(actual), len(set(actual)))
        for case in matrix["cases"]:
            for key in ("positive", "negative", "acceptance"):
                self.assertTrue(case[key].strip(), (case["skill"], key))
            self.assertEqual(case["status"], "NOT_RUN",
                             "Store observed results separately; the matrix defines scenarios only")

class CanonicalDocumentTests(unittest.TestCase):
    def test_active_map_and_legacy_redirects(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        section = readme.split("<!-- canonical-documents:start -->", 1)[1].split(
            "<!-- canonical-documents:end -->", 1)[0]
        paths = re.findall(r"^\- \[[^\]]+\]\(([^)]+)\)", section, re.M)
        self.assertGreater(len(paths), 0)
        self.assertLessEqual(len(paths), 10)
        self.assertEqual(len(paths), len(set(paths)))
        self.assertIn("README.md", paths)
        self.assertIn("AGENTS.md", paths)
        active = set(paths)
        for relative in paths:
            candidate = ROOT / relative
            self.assertTrue(candidate.resolve().is_relative_to(ROOT), relative)
            self.assertTrue(candidate.is_file(), relative)
            self.assertFalse(candidate.read_text(encoding="utf-8").startswith("# Retirado —"), relative)
        managed = list(ROOT.glob("*.md"))
        for directory in ("docs", "tasks", "catalog"):
            managed.extend((ROOT / directory).rglob("*.md"))
        legal = {"THIRD-PARTY-NOTICES.md", "LICENSE.md", "NOTICE.md"}
        for candidate in managed:
            relative = candidate.relative_to(ROOT).as_posix()
            if relative in active or relative in legal:
                continue
            content = candidate.read_text(encoding="utf-8")
            self.assertTrue(content.startswith("# Retirado — referencia de compatibilidad"), relative)
            self.assertLessEqual(len(content.splitlines()), 10, relative)
            self.assertIn("Contenido anterior en Git", content)
            links = re.findall(r"\[[^\]]+\]\(([^)]+)\)", content)
            local = [link for link in links if "://" not in link]
            self.assertTrue(local, relative)
            for link in local:
                destination = (candidate.parent / link).resolve()
                self.assertTrue(destination.is_relative_to(ROOT), relative)
                self.assertTrue(destination.is_file(), (relative, link))
                if destination.suffix == ".md":
                    self.assertIn(destination.relative_to(ROOT).as_posix(), active)

class NativeDoctorTests(unittest.TestCase):
    def test_static_doctor_distinguishes_source_from_runtime(self):
        result = subprocess.run(
            ["node", str(ROOT / "tools/doctor.mjs"), "--static", "--json"],
            cwd=ROOT, capture_output=True, encoding="utf-8", timeout=40)
        self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
        record = json.loads(result.stdout)
        self.assertTrue(record["staticOnly"])
        self.assertFalse(record["runtimeCertified"])
        self.assertEqual(record["scope"], "repository checks only")
        catalog = json.loads((ROOT / "catalog/components.json").read_text(encoding="utf-8"))
        count = sum(c["kind"] == "skill" for c in catalog["components"])
        self.assertEqual(record["skillMetadata"]["count"], count)
        self.assertGreater(record["skillMetadata"]["sourceBytes"], 0)
        self.assertIsNone(record["skillMetadata"]["runtimeTokens"])
        checks = {r["check"]: r["status"] for r in record["results"]}
        for check in ("cli-runtime", "ide-runtime",
                      "effective-skill-catalog", "codex-cli-version"):
            self.assertEqual(checks[check], "PENDING")
        self.assertEqual(checks["desktop-runtime"], "N/A")

if __name__ == "__main__":
    unittest.main()
