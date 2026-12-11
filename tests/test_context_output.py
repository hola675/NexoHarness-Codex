"""Synthetic CLI/MCP tests: output fidelity, bounded retrieval and scope."""
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / "tools/context-output.py"
SPEC = importlib.util.spec_from_file_location("context_output", SCRIPT)
M = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(M)


class ContextOutputTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name).resolve() / "artifacts"
        self.root.mkdir()
        self.file = self.root / "build.log"
        self.file.write_text("OK repetitive output\n" * 5000 + "ERROR exact E42\n" + "OK again\n" * 5000, encoding="utf-8")

    def view(self, **kwargs):
        return M.inspect_output(self.root, {"file": "build.log", **kwargs})

    def test_preview_recovers_middle_failure(self):
        before = self.file.read_bytes()
        view = self.view(budget=3000)
        self.assertTrue(view["partial"])
        self.assertEqual(view["total_lines"], 10001)
        self.assertIn({"line": 5001, "column": 1, "text": "ERROR exact E42", "complete": True}, view["rows"])
        self.assertLess(len(M.encoded(view)), len(before) // 10)
        self.assertEqual(self.file.read_bytes(), before)
        exact = self.view(mode="range", start=5000, limit=3, sha256=view["sha256"])
        self.assertEqual(exact["rows"][1]["text"], "ERROR exact E42")
        print("synthetic source/result bytes:", len(before), len(M.encoded(view)))

    def test_literal_match_pagination(self):
        self.file.write_text("aa\nBb\nBB\nbb\n", encoding="utf-8")
        a = self.view(mode="match", needle="bb", limit=2)
        self.assertEqual([r["line"] for r in a["rows"]], [2, 3])
        b = self.view(mode="match", needle="bb", start=a["next"]["start"], sha256=a["sha256"])
        self.assertEqual([r["line"] for r in b["rows"]], [4])

    def test_long_unicode_line_recoverable(self):
        text = "á漢🙂" * 600
        self.file.write_text(text, encoding="utf-8")
        pieces = []
        start = column = 1
        for _ in range(100):
            v = self.view(mode="range", start=start, column=column, budget=1024)
            self.assertLessEqual(len(M.encoded(v)), 1024)
            pieces.extend(r["text"] for r in v["rows"])
            if v["next"] is None:
                break
            start, column = v["next"]["start"], v["next"]["column"]
        self.assertEqual("".join(pieces), text)

    def test_existing_file_rewritten_before_read(self):
        self.file.write_text("initial\n", encoding="utf-8")
        self.file.write_text("updated after creation\n", encoding="utf-8")
        v = self.view(mode="range")
        self.assertEqual(v["rows"][0]["text"], "updated after creation")

    def test_changed_hash_refused(self):
        old = self.view()["sha256"]
        self.file.write_text("changed", encoding="utf-8")
        with self.assertRaises(ValueError):
            self.view(mode="range", sha256=old)

    def test_scope_and_bad_inputs(self):
        for name in ("../build.log", "sub/build.log", "C:/build.log", "build.log:secret", ".env", "CON.log", "auth.json"):
            with self.subTest(name=name), self.assertRaises(ValueError):
                M.inspect_output(self.root, {"file": name})
        for args in ({"budget": True}, {"limit": 101}, {"mode": "match"}, {"unknown": 1}):
            with self.assertRaises(ValueError):
                self.view(**args)
        self.file.write_bytes(b"\x00")
        with self.assertRaises(ValueError):
            self.view()
        self.file.write_bytes(b"\xff")
        with self.assertRaises(UnicodeError):
            self.view()

    def test_hardlink_refused(self):
        import os
        other = self.root / "alias.log"
        try:
            os.link(self.file, other)
        except OSError:
            self.skipTest("hardlinks not supported in fixture filesystem")
        with self.assertRaises(ValueError):
            M.inspect_output(self.root, {"file": "alias.log"})

    def test_cli(self):
        p = subprocess.run([sys.executable, "-B", str(SCRIPT), "--root", str(self.root), "view", "build.log"],
                           capture_output=True, timeout=10)
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertEqual(json.loads(p.stdout)["total_lines"], 10001)

    def test_mcp_stdio_handshake_and_read_only(self):
        requests = [
            {"id": 1, "method": "initialize", "params": {"protocolVersion": M.PROTOCOL, "capabilities": {}, "clientInfo": {"name": "fixture", "version": "1"}}},
            {"method": "notifications/initialized"},
            {"id": 2, "method": "tools/list"},
            {"id": 3, "method": "tools/call", "params": {"name": "inspect_output", "arguments": {"file": "build.log"}}},
            {"id": 4, "method": "tools/call", "params": {"name": "inspect_output", "arguments": {"file": "../build.log"}}},
            {"id": 5, "method": "tools/call", "params": {"name": "execute", "arguments": {}}},
        ]
        payload = b"".join(M.encoded({"jsonrpc": "2.0", **r}) + b"\n" for r in requests)
        p = subprocess.run([sys.executable, "-B", str(SCRIPT), "--root", str(self.root), "mcp"],
                           input=payload, capture_output=True, timeout=10)
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertEqual(p.stderr, b"")
        messages = {m["id"]: m for m in map(json.loads, p.stdout.splitlines())}
        self.assertEqual(messages[1]["result"]["protocolVersion"], M.PROTOCOL)
        self.assertEqual(len(messages[2]["result"]["tools"]), 1)
        self.assertFalse(messages[3]["result"]["isError"])
        self.assertTrue(messages[4]["result"]["isError"])
        self.assertEqual(messages[5]["error"]["code"], -32601)


if __name__ == "__main__":
    unittest.main()
