"""Check evaluation coverage against the plugin catalog; not a runtime test."""
import json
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

if __name__ == "__main__":
    unittest.main()
