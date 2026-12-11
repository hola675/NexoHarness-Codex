"""Synthetic CLI/MCP tests: output fidelity, bounded retrieval and scope."""
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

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

    def test_concurrent_path_replacement_is_refused(self):
        original_open = os.open
        replaced = False

        def replace_before_open(path, flags):
            nonlocal replaced
            if Path(path) == self.file and not replaced:
                replacement = self.root / "replacement.tmp"
                replacement.write_bytes(b"changed by concurrent writer\n")
                os.replace(replacement, self.file)
                replaced = True
            return original_open(path, flags)

        with patch.object(M.os, "open", side_effect=replace_before_open):
            with self.assertRaisesRegex(ValueError, "artifact changed; retry after writer closes"):
                self.view(mode="range")
        self.assertTrue(replaced)
        self.assertEqual(self.file.read_bytes(), b"changed by concurrent writer\n")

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
        other = self.root / "alias.log"
        try:
            os.link(self.file, other)
        except OSError:
            self.skipTest("hardlinks not supported in fixture filesystem")
        with self.assertRaises(ValueError):
            M.inspect_output(self.root, {"file": "alias.log"})

    def test_symlink_and_reparse_paths_refused(self):
        outside = Path(self.temp.name) / "outside.log"
        outside.write_text("synthetic only\n", encoding="utf-8")
        alias = self.root / "linked.log"
        try:
            os.symlink(outside, alias)
        except OSError:
            self.skipTest("symlink creation denied by this account or filesystem")
        with self.assertRaisesRegex(ValueError, "links/reparse points are not allowed"):
            M.inspect_output(self.root, {"file": alias.name})

        linked_root = Path(self.temp.name) / "linked-artifacts"
        try:
            os.symlink(self.root, linked_root, target_is_directory=True)
        except OSError:
            self.skipTest("directory symlink creation denied by this account or filesystem")
        with self.assertRaisesRegex(ValueError, "links/reparse points are not allowed"):
            M.inspect_output(linked_root, {"file": "build.log"})

    def test_file_size_and_line_count_limits(self):
        self.file.write_bytes(b"x" * (M.MAX_FILE + 1))
        with self.assertRaisesRegex(ValueError, "regular single-link file at most 4 MiB required"):
            self.view()

        self.file.write_bytes(b"x\n" * (M.MAX_LINES + 1))
        with self.assertRaisesRegex(ValueError, "too many lines; produce a smaller explicit artifact"):
            self.view()

    def test_json_exact_pointer_and_number(self):
        p = self.root / "result.json"
        p.write_text('{"a/b":{"~key":[12345678901234567890.123456789, true, null]},"other":2}', encoding="utf-8")
        q = {"file": "result.json", "mode": "json"}
        root = M.inspect_output(self.root, {**q, "limit": 1})
        self.assertEqual(root["rows"][0]["pointer"], "/a~1b")
        self.assertTrue(root["partial"])
        v = M.inspect_output(self.root, {**q, "pointer": "/a~1b/~0key/0", "sha256": root["sha256"]})
        self.assertEqual(v["rows"][0]["value"], "12345678901234567890.123456789")
        self.assertEqual(v["rows"][0]["kind"], "number")
        for ptr in ("/a~1b/~0key/01", "/a~2b", "/missing"):
            with self.assertRaises(ValueError):
                M.inspect_output(self.root, {**q, "pointer": ptr})
        p.write_text('{"a":1,"a":2}', encoding="utf-8")
        with self.assertRaises(ValueError):
            M.inspect_output(self.root, q)

    def test_json_bounded_and_paginated(self):
        p = self.root / "result.json"
        p.write_text(json.dumps([{"text": "x" * 2000}, 42, False]), encoding="utf-8")
        q = {"file": "result.json", "mode": "json", "limit": 1, "budget": 1024}
        v = M.inspect_output(self.root, q)
        self.assertEqual(v["next"]["start"], 2)
        self.assertEqual(v["rows"][0]["kind"], "object")
        v = M.inspect_output(self.root, {**q, "start": 2, "sha256": v["sha256"]})
        self.assertEqual(v["rows"][0]["value"], "42")
        self.assertLessEqual(len(M.encoded(v)), 1024)

    def test_json_malformed_and_insufficient_budget(self):
        p = self.root / "result.json"
        p.write_text('{"unterminated":', encoding="utf-8")
        with self.assertRaises(ValueError) as malformed:
            M.inspect_output(self.root, {"file": p.name, "mode": "json"})
        self.assertEqual(M.context_error_code(malformed.exception), "INVALID_ARGUMENT_OR_FORMAT")

        p.write_text('[1]', encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "invalid budget") as insufficient:
            M.inspect_output(self.root, {"file": p.name, "mode": "json", "budget": 1023})
        self.assertEqual(M.context_error_code(insufficient.exception), "INVALID_ARGUMENT_OR_FORMAT")

        keys = ["a"] * 256
        nested = ["x" * 2000]
        for _ in keys:
            nested = {"a": nested}
        p.write_text(json.dumps(nested), encoding="utf-8")
        pointer = "/" + "/".join(keys)
        with self.assertRaisesRegex(ValueError, "budget too small for JSON view") as output_bound:
            M.inspect_output(self.root, {"file": p.name, "mode": "json", "pointer": pointer, "budget": 1024})
        self.assertEqual(M.context_error_code(output_bound.exception), "OUTPUT_BOUND")

    def test_diff_navigation_and_exact_recovery(self):
        p = self.root / "changes.diff"
        p.write_text("diff --git a/a b/b\nrename from a\nrename to b\n@@ -1 +1 @@\n-old\n+new\ndiff --git a/c b/c\nGIT binary patch\nliteral 3\n", encoding="utf-8")
        q = {"file": "changes.diff", "mode": "diff"}
        v = M.inspect_output(self.root, {**q, "limit": 4})
        self.assertEqual([r["line"] for r in v["rows"]], [1, 2, 3, 4])
        tail = M.inspect_output(self.root, {**q, "start": v["next"]["start"], "sha256": v["sha256"]})
        self.assertEqual([r["line"] for r in tail["rows"]], [7, 8])
        exact = M.inspect_output(self.root, {**q, "mode": "range", "start": 5, "limit": 2, "sha256": v["sha256"]})
        self.assertEqual([r["text"] for r in exact["rows"]], ["-old", "+new"])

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
            {"id": 6, "method": "tools/call", "params": {"name": "inspect_output", "arguments": {"file": "build.log"}, "_meta": {"progressToken": "fixture", "opaque": "DO_NOT_ECHO"}}},
            {"id": 7, "method": "tools/call", "params": {"name": "inspect_output", "arguments": {"file": "build.log", "limit": None}}},
            {"id": 8, "method": "tools/call", "params": {"name": "inspect_output", "arguments": {"file": "build.log", "sha256": "0"*64}}},
            {"id": 9, "method": "tools/call", "params": {"name": "inspect_output", "arguments": {"file": "absent.log"}}},
            {"id": 10, "method": "tools/call", "params": {"name": "inspect_output", "arguments": {"file": "build.log"}, "_meta": "DO_NOT_ECHO"}},
            {"id": 11, "method": "tools/call", "params": {"name": "inspect_output", "arguments": {"file": "build.log"}, "task": {}}},
            {"id": 12, "method": "tools/call", "params": {"name": "inspect_output", "arguments": {"file": "build.log", "unknown": "DO_NOT_ECHO"}}},
            {"id": 13, "method": "tools/call", "params": {"name": "inspect_output", "arguments": {"file": "malformed.json", "mode": "json"}}},
            {"id": 14, "method": "tools/call", "params": {"name": "inspect_output", "arguments": {"file": "build.log", "budget": 1023}}},
        ]
        (self.root / "malformed.json").write_text('{"unterminated":', encoding="utf-8")
        keys = ["a"] * 256
        nested = ["x" * 2000]
        for _ in keys:
            nested = {"a": nested}
        long_name = "a" * 115 + ".json"
        (self.root / long_name).write_text(json.dumps(nested), encoding="utf-8")
        requests.append({"id": 15, "method": "tools/call", "params": {
            "name": "inspect_output", "arguments": {"file": long_name, "mode": "json",
            "pointer": "/" + "/".join(keys), "budget": 1024}}})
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
        self.assertEqual(messages[6]["result"], messages[3]["result"])
        for key, code in ((4, "ARTIFACT_SCOPE"), (7, "NULL_ARGUMENT"),
                          (8, "SHA_MISMATCH"), (9, "ARTIFACT_NOT_FOUND"),
                          (10, "INVALID_ENVELOPE"), (11, "INVALID_ENVELOPE"),
                          (12, "INVALID_ARGUMENT_OR_FORMAT"),
                          (13, "INVALID_ARGUMENT_OR_FORMAT"), (14, "INVALID_ARGUMENT_OR_FORMAT"),
                          (15, "OUTPUT_BOUND")):
            self.assertTrue(messages[key]["result"]["isError"])
            self.assertEqual(messages[key]["result"]["content"][0]["text"], "Context request rejected: " + code)
        self.assertNotIn(b"DO_NOT_ECHO", p.stdout)


if __name__ == "__main__":
    unittest.main()
