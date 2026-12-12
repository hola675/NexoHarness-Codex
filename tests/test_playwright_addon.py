import importlib.util
import tempfile
from pathlib import Path
import unittest

spec = importlib.util.spec_from_file_location("addon", Path(__file__).resolve().parents[1] / "tools/playwright-addon.py")
addon = importlib.util.module_from_spec(spec)
spec.loader.exec_module(addon)


class AddonTests(unittest.TestCase):
    def test_disable_refuses_extra_skill_files_without_deleting_owned_files(self):
        from unittest.mock import patch
        import hashlib
        import json
        with tempfile.TemporaryDirectory() as d:
            root = Path(d) / "addon"
            root.mkdir()
            skill = Path(d) / ".agents/skills" / addon.SKILL_NAME
            skill.mkdir(parents=True)
            content = "owned skill"
            (skill / "SKILL.md").write_text(content)
            pending = skill / "SKILL.md.update-pending"
            pending.write_text("interrupted replacement")
            digest = hashlib.sha256(content.encode()).hexdigest()
            (root / "discovery.json").write_text(json.dumps({"skill": addon.SKILL_NAME, "sha256": digest}))
            with patch.object(addon, "DEFAULT_ROOT", root), patch.object(addon, "skill_path", return_value=skill):
                with self.assertRaisesRegex(ValueError, "discovery drift"):
                    addon.disable(root)
            self.assertEqual((skill / "SKILL.md").read_text(), content)
            self.assertEqual(pending.read_text(), "interrupted replacement")
            self.assertTrue((root / "discovery.json").is_file())

    def test_managed_skill_update_preview_and_drift_guard(self):
        from unittest.mock import patch
        import json
        with tempfile.TemporaryDirectory() as d:
            root = Path(d) / "addon"
            root.mkdir()
            home = Path(d) / "home"
            (home / ".agents/skills").mkdir(parents=True)
            skill = home / ".agents/skills" / addon.SKILL_NAME
            skill.mkdir(parents=True)
            (root / "nexo-playwright.py").write_text("# managed launcher")
            old = "old owned skill"
            (skill / "SKILL.md").write_text(old)
            import hashlib
            digest = hashlib.sha256(old.encode()).hexdigest()
            (root / "discovery.json").write_text(json.dumps({"skill": addon.SKILL_NAME, "sha256": digest}))
            with patch.dict("os.environ", {"CODEX_HOME": str(Path(d) / "custom-codex-home")}), \
                    patch.object(Path, "home", return_value=home):
                preview = addon.skill_update_preview(root)
                self.assertTrue(preview["updateRequired"])
                result = addon.update_skill(root)
                self.assertEqual(result["status"], "UPDATED")
                self.assertIn("check exposed native browser/CDP tools", (skill / "SKILL.md").read_text())
                rolled_back = addon.recover_skill_update(root, rollback=True)
                self.assertEqual(rolled_back["status"], "ROLLED_BACK")
                self.assertEqual((skill / "SKILL.md").read_text(), old)
                (skill / "SKILL.md").write_text("user changed it")
                with self.assertRaisesRegex(ValueError, "drift"):
                    addon.skill_update_preview(root)

    def test_interrupted_skill_update_resume_installs_target_before_receipt(self):
        from unittest.mock import patch
        import hashlib
        import json
        with tempfile.TemporaryDirectory() as d:
            root = Path(d) / "addon"
            root.mkdir()
            home = Path(d) / "home"
            skill = home / ".agents/skills" / addon.SKILL_NAME
            skill.mkdir(parents=True)
            (root / "nexo-playwright.py").write_text("# managed launcher")
            old = "old owned skill"
            (skill / "SKILL.md").write_text(old)
            previous = hashlib.sha256(old.encode()).hexdigest()
            (root / "discovery.json").write_text(json.dumps({"skill": addon.SKILL_NAME, "sha256": previous}))
            with patch.object(Path, "home", return_value=home):
                preview = addon.skill_update_preview(root)
                (root / "discovery-update-backup.json").write_text(json.dumps({
                    "skill": addon.SKILL_NAME, "previous": old, "previousSha256": previous,
                    "targetSha256": preview["targetSha256"]}))
                target_bytes = addon.managed_skill_content(root).encode("utf-8")
                (skill / "SKILL.md.update-pending").write_bytes(target_bytes)
                (skill / "SKILL.md.recovery-pending").write_bytes(target_bytes)
                receipt_bytes = (json.dumps({
                    "skill": addon.SKILL_NAME, "sha256": preview["targetSha256"]}, indent=2) + "\n").encode()
                (root / "discovery.json.update-pending").write_bytes(receipt_bytes)
                (root / "discovery-recovery-pending.json").write_bytes((json.dumps({
                    "skill": addon.SKILL_NAME, "sha256": preview["targetSha256"]}, indent=2) + "\n").encode())
                result = addon.recover_skill_update(root)
                self.assertEqual(result["status"], "RESUMED")
                self.assertEqual(addon.sha(skill / "SKILL.md"), preview["targetSha256"])
                self.assertEqual(json.loads((root / "discovery.json").read_text())["sha256"], preview["targetSha256"])
                self.assertFalse((root / "discovery-update-backup.json").exists())
                self.assertFalse((skill / "SKILL.md.update-pending").exists())
                self.assertFalse((root / "discovery-recovery-pending.json").exists())
                self.assertFalse((root / "discovery.json.update-pending").exists())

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

    def test_close_without_ack_preserves_profile(self):
        with tempfile.TemporaryDirectory() as d:
            directory = Path(d)
            profile = directory / "profile"
            profile.mkdir()
            (profile / "keep").write_text("untouched")
            with self.assertRaises(ValueError):
                addon.close_profile(directory, "test", "Browser 'nexo-test' is not open.")
            self.assertTrue((profile / "keep").is_file())
            self.assertFalse((directory / "closed").exists())
            addon.close_profile(directory, "test", "Browser 'nexo-test' closed")
            self.assertFalse(profile.exists())
            self.assertTrue((directory / "closed").exists())

    def test_command_output_uses_files_and_keeps_timeout_evidence(self):
        from unittest.mock import patch
        import subprocess
        with tempfile.TemporaryDirectory() as d:
            directory = Path(d)
            def fake_run(*args, **kwargs):
                self.assertNotIn("capture_output", kwargs)
                kwargs["stdout"].write(b"synthetic-output")
                kwargs["stderr"].write(b"synthetic-error")
                raise subprocess.TimeoutExpired("synthetic", 60)
            with patch.object(addon.subprocess, "run", side_effect=fake_run):
                with self.assertRaisesRegex(ValueError, "timed out"):
                    addon.command_result(["node"], directory, {}, "open")
            self.assertEqual(len(list(directory.glob("command-*"))), 2)

    def test_marker_requires_result_not_echo(self):
        self.assertFalse(addon.observed_marker("### Ran code\nreturn 'NEXO_OK'", "NEXO_OK"))
        self.assertTrue(addon.observed_marker('### Result\n"NEXO_OK"', "NEXO_OK"))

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
