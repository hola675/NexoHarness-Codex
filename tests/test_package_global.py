import importlib.util
from pathlib import Path
import tempfile
import stat
import unittest
from unittest.mock import patch

spec = importlib.util.spec_from_file_location(
    "package_global", Path(__file__).resolve().parents[1] / "tools/package-global.py")
package_global = importlib.util.module_from_spec(spec)
spec.loader.exec_module(package_global)


class PackageGlobalTests(unittest.TestCase):
    def test_rejects_symlinked_worktree_source(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d) / "root"
            outside = Path(d) / "outside.txt"
            root.mkdir()
            outside.write_text("synthetic external bytes")
            source = root / "source.txt"
            source.write_text("synthetic linked bytes")
            original_lstat = Path.lstat

            def linked_lstat(path):
                if path == source:
                    return type("LinkStat", (), {"st_mode": stat.S_IFLNK, "st_file_attributes": 0})()
                return original_lstat(path)

            with patch.object(package_global, "ROOT", root):
                with patch.object(Path, "lstat", linked_lstat):
                    with self.assertRaisesRegex(ValueError, "linked worktree package source rejected"):
                        package_global.read_worktree_source("source.txt")

    def test_rejects_symlinked_parent_of_worktree_source(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d) / "root"
            outside = Path(d) / "outside"
            root.mkdir()
            outside.mkdir()
            (outside / "source.txt").write_text("synthetic external bytes")
            linked = root / "linked"
            linked.mkdir()
            (linked / "source.txt").write_text("synthetic linked bytes")
            original_lstat = Path.lstat

            def linked_lstat(path):
                if path == linked:
                    return type("LinkStat", (), {"st_mode": stat.S_IFLNK, "st_file_attributes": 0})()
                return original_lstat(path)

            with patch.object(package_global, "ROOT", root):
                with patch.object(Path, "lstat", linked_lstat):
                    with self.assertRaisesRegex(ValueError, "linked worktree package source rejected"):
                        package_global.read_worktree_source("linked/source.txt")


if __name__ == "__main__":
    unittest.main()
