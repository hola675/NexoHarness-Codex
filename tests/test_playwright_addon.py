import importlib.util
import tempfile
from pathlib import Path
import unittest

spec = importlib.util.spec_from_file_location("addon", Path(__file__).resolve().parents[1] / "tools/playwright-addon.py")
addon = importlib.util.module_from_spec(spec)
spec.loader.exec_module(addon)


class AddonTests(unittest.TestCase):
    def test_origin_and_scope(self):
        self.assertEqual(addon.origin("http://127.0.0.1:8000/x"), "http://127.0.0.1:8000")
        for value in ("https://example.com:443", "file:///tmp/x", "http://localhost", "http://user@localhost:80"):
            with self.assertRaises(ValueError):
                addon.origin(value)

    def test_command_controls(self):
        addon.check_args(["snapshot", "--depth=3"])
        addon.check_args(["eval", "() => innerWidth"])
        for args in (["attach"], ["open", "http://localhost:80", "--persistent"], ["close-all"],
                     ["run-code", "code"], ["snapshot", "--filename=../x"], ["goto"], ["screenshot", "../x"]):
            with self.assertRaises(ValueError):
                addon.check_args(args)

    def test_lock_rejects_drift(self):
        import base64
        sri = addon.ROOT_INTEGRITY
        dist = {"tarball": addon.REGISTRY + "/@playwright/cli/-/cli-" + addon.VERSION + ".tgz", "integrity": sri}
        entries = {"": {"dependencies": {"@playwright/cli": addon.VERSION}},
                   "node_modules/@playwright/cli": {"version": addon.VERSION, "resolved": dist["tarball"],
                        "integrity": sri, "dependencies": dict.fromkeys(addon.DEPS, addon.ALPHA)}}
        for name, integrity in addon.DEPS.items():
            entries["node_modules/" + name] = {"version": addon.ALPHA, "integrity": integrity,
                "resolved": f"{addon.REGISTRY}/{name}/-/{name}-{addon.ALPHA}.tgz"}
        entries["node_modules/playwright"]["dependencies"] = {"playwright-core": addon.ALPHA}
        lock = {"lockfileVersion": 3, "packages": entries}
        addon.validate_lock(lock, dist)
        entries["node_modules/playwright"]["integrity"] = "sha512-" + base64.b64encode(b"a" * 64).decode()
        with self.assertRaises(ValueError):
            addon.validate_lock(lock, dist)

    def test_config_uses_owned_profile_and_sandbox(self):
        from unittest.mock import patch
        with tempfile.TemporaryDirectory() as d:
            directory = Path(d) / "session"
            with patch.object(addon, "browser_path", return_value="chrome"):
                c = addon.config(Path(d), directory, "http://127.0.0.1:8080/")
            self.assertEqual(c["browser"]["userDataDir"], str(directory / "profile"))
            self.assertTrue(c["browser"]["launchOptions"]["chromiumSandbox"])
            self.assertEqual(c["network"]["allowedOrigins"], ["http://127.0.0.1:8080"])

    def test_existing_destination_rejected(self):
        from unittest.mock import patch
        with tempfile.TemporaryDirectory() as d:
            root = Path(d) / "existing"
            root.mkdir()
            (root / "keep").write_text("untouched")
            with patch.object(addon, "node_info", return_value=("node", "npm", "v22.0.0")), patch.object(addon, "browser_path", return_value="chrome"):
                with self.assertRaises(FileExistsError):
                    addon.install(root)
            self.assertEqual((root / "keep").read_text(), "untouched")
            self.assertEqual(len(list(root.iterdir())), 1)


if __name__ == "__main__":
    unittest.main()
