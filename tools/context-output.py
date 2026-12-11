#!/usr/bin/env python3
"""Bounded, recoverable views of explicitly authorized, non-sensitive log artifacts."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import sys

VERSION = "0.1.0"
MAX_FILE = 4 * 1024 * 1024
MAX_LINES = 200_000
MAX_REQUEST = 32 * 1024
PROTOCOL = "2025-11-25"
NAME = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]{0,119}\.(?:log|txt|out|jsonl)\Z", re.I)
MARKER = re.compile(r"\b(?:error|fail(?:ed|ure|ures)?|fatal|panic|traceback|exception|warning|denied|timeout|assertion)\b", re.I)


def encoded(value):
    return json.dumps(value, ensure_ascii=True, separators=(",", ":")).encode("ascii")


def safe_stat(path):
    s = path.lstat()
    if stat.S_ISLNK(s.st_mode) or getattr(s, "st_file_attributes", 0) & 0x400:
        raise ValueError("links/reparse points are not allowed")
    return s


def root_path(raw):
    p = Path(raw)
    if not p.is_absolute() or p == Path(p.anchor) or ".." in p.parts:
        raise ValueError("explicit absolute artifact directory required")
    for item in (*reversed(p.parents), p):
        if not stat.S_ISDIR(safe_stat(item).st_mode):
            raise ValueError("artifact directory required")
    return p


def read_file(root, name):
    if not isinstance(name, str) or not NAME.fullmatch(name) or ".." in name:
        raise ValueError("use a simple log artifact filename, not a path")
    # Windows reserved names and ADS, hidden files, nested paths and links are refused.
    if name.split(".")[0].upper() in {"CON", "PRN", "AUX", "NUL", *(f"COM{i}" for i in range(1, 10)), *(f"LPT{i}" for i in range(1, 10))}:
        raise ValueError("reserved filename")
    p = root_path(root) / name
    before = safe_stat(p)
    if not stat.S_ISREG(before.st_mode) or before.st_nlink != 1 or before.st_size > MAX_FILE:
        raise ValueError("regular single-link file at most 4 MiB required")
    flags = os.O_RDONLY | getattr(os, "O_BINARY", 0) | getattr(os, "O_NOFOLLOW", 0)
    def identity(s):
        return (s.st_dev, s.st_ino, s.st_size, s.st_mtime_ns, s.st_ctime_ns)
    def cross_identity(s):
        # CPython Windows path stat may expose birth time as ctime while
        # handle fstat exposes metadata change time (CPython issue #157671).
        # Retain ctime comparisons within each API and use shared file identity
        # and modification data across APIs.
        if os.name == "nt":
            return (s.st_dev, s.st_ino, s.st_size, s.st_mtime_ns,
                    getattr(s, "st_birthtime_ns", None))
        return identity(s)
    with os.fdopen(os.open(p, flags), "rb") as stream:
        opened = os.fstat(stream.fileno())
        if (not stat.S_ISREG(opened.st_mode) or opened.st_nlink != 1
                or getattr(opened, "st_file_attributes", 0) & 0x400
                or cross_identity(opened) != cross_identity(before)):
            raise ValueError("artifact changed; retry after writer closes")
        raw = stream.read(MAX_FILE + 1)
        after = os.fstat(stream.fileno())
        path_after = safe_stat(p)
    if (len(raw) > MAX_FILE or len(raw) != before.st_size
            or after.st_nlink != 1 or path_after.st_nlink != 1
            or identity(after) != identity(opened)
            or identity(path_after) != identity(before)
            or cross_identity(after) != cross_identity(path_after)):
        raise ValueError("artifact changed; retry after writer closes")
    if b"\x00" in raw:
        raise ValueError("binary input is not supported")
    # Preserve content of logical lines; raw file remains the authoritative bytes.
    text = raw.decode("utf-8-sig", errors="strict")
    lines = text.splitlines()
    if len(lines) > MAX_LINES:
        raise ValueError("too many lines; produce a smaller explicit artifact")
    return raw, lines


def integer(value, low, high, name):
    if type(value) is not int or not low <= value <= high:
        raise ValueError("invalid " + name)
    return value


def inspect_output(root, args):
    if not isinstance(args, dict) or set(args) - {"file", "mode", "needle", "start", "column", "limit", "budget", "sha256"}:
        raise ValueError("unknown argument")
    mode = args.get("mode", "preview")
    if mode not in ("preview", "match", "range"):
        raise ValueError("invalid mode")
    start = integer(args.get("start", 1), 1, MAX_LINES + 1, "start")
    column = integer(args.get("column", 1), 1, MAX_FILE + 1, "column")
    limit = integer(args.get("limit", 30), 1, 100, "limit")
    budget = integer(args.get("budget", 6000), 1024, 12000, "budget")
    needle = args.get("needle", "")
    if not isinstance(needle, str) or len(needle) > 256 or (mode == "match" and not needle):
        raise ValueError("match needs a literal needle of 1–256 characters")
    if column != 1 and mode != "range":
        raise ValueError("column is for range only")
    if mode == "preview" and start != 1:
        raise ValueError("preview always starts at line 1; use range or match for continuation")
    raw, lines = read_file(root, args.get("file"))
    digest = hashlib.sha256(raw).hexdigest()
    expected = args.get("sha256")
    if expected is not None and expected != digest:
        raise ValueError("artifact SHA-256 changed; do not reuse stale evidence")
    total = len(lines)
    if mode == "range":
        selected = list(range(start, min(total + 1, start + limit)))
        count = max(0, total - start + 1)
    elif mode == "match":
        folded = needle.casefold()
        matches = [i for i in range(start, total + 1) if folded in lines[i - 1].casefold()]
        selected, count = matches[:limit], len(matches)
    else:
        markers = [i for i, line in enumerate(lines, 1) if MARKER.search(line)]
        # Prefer early diagnostic matches, then head/tail; disclose heuristic and omissions.
        head = list(range(1, min(3, total) + 1))
        tail = list(range(max(1, total - 2), total + 1))
        selected = list(dict.fromkeys(head + tail + markers))[:limit]
        selected.sort()
        count = len(markers)
    result = {"file": args["file"], "sha256": digest, "source_bytes": len(raw),
              "total_lines": total, "mode": mode, "candidate_count": count,
              "rows": [], "omitted_lines": total, "partial": True,
              "next": None, "note": "View only; not test status. Preview markers are heuristic. Recover omitted detail using range/match and sha256."}
    if len(encoded(result)) > budget:
        raise ValueError("budget too small for metadata")
    full = 0
    for i in selected:
        text = lines[i - 1]
        offset = column - 1 if i == start and mode == "range" else 0
        if offset > len(text):
            raise ValueError("column outside line")
        row = {"line": i, "column": offset + 1, "text": text[offset:], "complete": offset == 0}
        result["rows"].append(row)
        if len(encoded(result)) + 96 > budget:
            result["rows"].pop()
            if mode == "range":
                # Exact Unicode character slice with a resumable cursor; no silent truncation.
                lo, hi = 0, len(text) - offset
                while lo < hi:
                    mid = (lo + hi + 1) // 2
                    row = {"line": i, "column": offset + 1, "text": text[offset:offset + mid], "complete": False}
                    result["rows"].append(row)
                    fits = len(encoded(result)) + 96 <= budget
                    result["rows"].pop()
                    if fits:
                        lo = mid
                    else:
                        hi = mid - 1
                if lo:
                    result["rows"].append({"line": i, "column": offset + 1, "text": text[offset:offset + lo], "complete": False})
                result["next"] = {"start": i if offset + lo < len(text) else i + 1,
                                  "column": offset + lo + 1 if offset + lo < len(text) else 1}
                break
            # A large match is still represented by a line reference for later range retrieval.
            marker = {"line": i, "text": "", "complete": False, "reason": "omitted by budget; use range"}
            result["rows"].append(marker)
            if len(encoded(result)) + 96 > budget:
                result["rows"].pop()
                if mode == "match":
                    result["next"] = {"start": i, "column": 1}
                break
        else:
            full += int(offset == 0)
    if result["next"] is None and mode != "preview" and count > len(selected) and selected:
        result["next"] = {"start": selected[-1] + 1, "column": 1}
    result["omitted_lines"] = total - full
    result["partial"] = full != total
    if len(encoded(result)) > budget:
        raise ValueError("output bound exceeded")
    return result


TOOL = {"name": "inspect_output", "description": "Read a bounded exact-line view of a named UTF-8 log in an explicitly approved artifact directory. No commands or writes. Recover omitted lines by SHA-256 and range; never infer test success from preview.",
        "inputSchema": {"type": "object", "additionalProperties": False, "required": ["file"],
                        "properties": {"file": {"type": "string"}, "mode": {"enum": ["preview", "match", "range"]},
                                       "needle": {"type": "string", "maxLength": 256},
                                       "start": {"type": "integer", "minimum": 1}, "column": {"type": "integer", "minimum": 1},
                                       "limit": {"type": "integer", "minimum": 1, "maximum": 100},
                                       "budget": {"type": "integer", "minimum": 1024, "maximum": 12000},
                                       "sha256": {"type": "string"}}},
        "annotations": {"readOnlyHint": True, "destructiveHint": False, "openWorldHint": False}}


def serve(root):
    root = root_path(root)
    phase = "new"
    def send(value):
        sys.stdout.buffer.write(encoded(value) + b"\n")
        sys.stdout.buffer.flush()
    while True:
        line = sys.stdin.buffer.readline(MAX_REQUEST + 1)
        if not line:
            return
        if len(line) > MAX_REQUEST or not line.endswith(b"\n"):
            return  # close rather than accumulating oversized frames
        request_id = None
        try:
            obj = json.loads(line)
            if not isinstance(obj, dict) or obj.get("jsonrpc") != "2.0" or not isinstance(obj.get("method"), str):
                send({"jsonrpc": "2.0", "id": None, "error": {"code": -32600, "message": "Invalid Request"}})
                continue
            request_id = obj.get("id")
            if "id" not in obj:
                if obj["method"] == "notifications/initialized" and phase == "initialized":
                    phase = "ready"
                continue
            if type(request_id) not in (int, str):
                raise ValueError("invalid request id")
            method, params = obj["method"], obj.get("params", {})
            if not isinstance(params, dict):
                raise ValueError("invalid params")
            if method == "ping":
                value = {}
            elif method == "initialize" and phase == "new":
                value = {"protocolVersion": PROTOCOL, "capabilities": {"tools": {"listChanged": False}},
                         "serverInfo": {"name": "nexo-context-output", "version": VERSION}}
                phase = "initialized"
            elif phase != "ready":
                send({"jsonrpc": "2.0", "id": request_id, "error": {"code": -32002, "message": "Not initialized"}})
                continue
            elif method == "tools/list":
                value = {"tools": [TOOL]}
            elif method == "tools/call" and params.get("name") == TOOL["name"]:
                try:
                    data = inspect_output(root, params.get("arguments", {}))
                    value = {"content": [{"type": "text", "text": encoded(data).decode("ascii")}], "isError": False}
                except (ValueError, OSError, UnicodeError):
                    value = {"content": [{"type": "text", "text": "Rejected artifact or arguments; check scope, SHA, encoding, bounds and writer state."}], "isError": True}
            else:
                send({"jsonrpc": "2.0", "id": request_id, "error": {"code": -32601, "message": "Method not found"}})
                continue
            send({"jsonrpc": "2.0", "id": request_id, "result": value})
        except (ValueError, TypeError, RecursionError):
            send({"jsonrpc": "2.0", "id": request_id, "error": {"code": -32602, "message": "Invalid request or parameters"}})


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--root", required=True, type=Path, help="absolute dedicated authorized artifact directory")
    sub = ap.add_subparsers(dest="action", required=True)
    sub.add_parser("mcp")
    view = sub.add_parser("view")
    view.add_argument("file")
    view.add_argument("--mode", choices=("preview", "match", "range"), default="preview")
    view.add_argument("--needle", default="")
    view.add_argument("--start", type=int, default=1)
    view.add_argument("--column", type=int, default=1)
    view.add_argument("--limit", type=int, default=30)
    view.add_argument("--budget", type=int, default=6000)
    view.add_argument("--sha256")
    args = vars(ap.parse_args())
    root, action = args.pop("root"), args.pop("action")
    try:
        if action == "mcp":
            serve(root)
        else:
            print(encoded(inspect_output(root, args)).decode("ascii"))
    except (ValueError, OSError, UnicodeError) as exc:
        print("context-output: " + (str(exc) if isinstance(exc, ValueError) and not isinstance(exc, UnicodeError) else "artifact rejected"), file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
