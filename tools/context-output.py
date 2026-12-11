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

VERSION = "0.2.1"
MAX_FILE = 4 * 1024 * 1024
MAX_LINES = 200_000
MAX_REQUEST = 32 * 1024
PROTOCOL = "2025-11-25"
NAME = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]{0,119}\.(?:log|txt|out|jsonl|json|diff|patch)\Z", re.I)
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
    if name.casefold() in {"auth.json", "credentials.json", "secrets.json", "config.json", "settings.json", "mcp.json", "hooks.json"}:
        raise ValueError("sensitive artifact filename refused")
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


class NumberLexeme(str):
    """Preserve JSON number spelling instead of rounding through binary floats."""


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("ambiguous duplicate JSON key")
        result[key] = value
    return result


def reject_constant(value):
    raise ValueError("non-standard JSON constant")


def json_kind(value):
    if isinstance(value, NumberLexeme):
        return "number"
    if value is None:
        return "null"
    if type(value) is bool:
        return "boolean"
    if isinstance(value, dict):
        return "object"
    if isinstance(value, list):
        return "array"
    return "string"


def pointer_value(value, pointer):
    if pointer == "":
        return value
    if not pointer.startswith("/"):
        raise ValueError("invalid JSON Pointer")
    for raw in pointer[1:].split("/"):
        if re.search(r"~(?![01])", raw):
            raise ValueError("invalid JSON Pointer escape")
        token = raw.replace("~1", "/").replace("~0", "~")
        if isinstance(value, dict) and token in value:
            value = value[token]
        elif isinstance(value, list) and re.fullmatch(r"0|[1-9][0-9]*", token) and len(token) <= 9 and int(token) < len(value):
            value = value[int(token)]
        else:
            raise ValueError("JSON Pointer not found")
    return value


def json_view(raw, pointer, start, limit, budget, result):
    # Strict parsing; duplicate keys, NaN, excessive nesting and invalid pointers fail.
    try:
        obj = json.loads(raw.decode("utf-8-sig"), object_pairs_hook=unique_object,
                         parse_int=NumberLexeme, parse_float=NumberLexeme,
                         parse_constant=reject_constant)
        value = pointer_value(obj, pointer)
    except RecursionError as exc:
        raise ValueError("JSON nesting exceeds supported depth") from exc
    kind = json_kind(value)
    is_container = kind in ("object", "array")
    result.update(pointer=pointer, kind=kind, rows=[], next=None,
                  total_items=len(value) if is_container else 1,
                  note="Structural view only; number values are exact JSON lexeme strings. Recover selected children by JSON Pointer or original raw range with SHA-256.")
    def descriptor(v):
        k = json_kind(v)
        if k in ("object", "array"):
            return {"kind": k, "items": len(v), "complete": False}
        return {"kind": k, "value": v, "complete": True}
    if kind == "object":
        entries = list(value.items())
    elif kind == "array":
        entries = list(enumerate(value))
    else:
        entries = [(None, value)]
    full = 0
    for index in range(start - 1, min(len(entries), start - 1 + limit)):
        key, child = entries[index]
        suffix = "" if key is None else "/" + str(key).replace("~", "~0").replace("/", "~1")
        child_pointer = pointer + suffix
        row = {"index": index + 1, "pointer": child_pointer, **descriptor(child)}
        result["rows"].append(row)
        if len(encoded(result)) + 120 > budget:
            result["rows"].pop()
            row = {"index": index + 1, "kind": json_kind(child), "complete": False,
                   "reason": "omitted by budget; use raw range"}
            if len(child_pointer) <= 512:
                row["pointer"] = child_pointer
            result["rows"].append(row)
            if len(encoded(result)) + 120 > budget:
                result["rows"].pop()
                if not result["rows"]:
                    raise ValueError("budget too small for JSON view; use raw range")
                break
        full += int(result["rows"][-1]["complete"])
    consumed = len(result["rows"])
    if start - 1 + consumed < len(entries):
        result["next"] = {"start": start + consumed}
    result["partial"] = full != len(entries)
    result["omitted_items"] = len(entries) - full
    if len(encoded(result)) > budget:
        raise ValueError("output bound exceeded")
    return result


def inspect_output(root, args):
    if not isinstance(args, dict) or set(args) - {"file", "mode", "needle", "start", "column", "limit", "budget", "sha256", "pointer"}:
        raise ValueError("unknown argument")
    mode = args.get("mode", "preview")
    if mode not in ("preview", "match", "range", "json", "diff"):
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
    pointer = args.get("pointer", "")
    if not isinstance(pointer, str) or len(pointer) > 512 or (pointer and mode != "json"):
        raise ValueError("invalid pointer")
    raw, lines = read_file(root, args.get("file"))
    digest = hashlib.sha256(raw).hexdigest()
    expected = args.get("sha256")
    if expected is not None and expected != digest:
        raise ValueError("artifact SHA-256 changed; do not reuse stale evidence")
    total = len(lines)
    if mode == "json":
        if not args["file"].lower().endswith(".json"):
            raise ValueError("JSON mode requires a .json artifact")
        return json_view(raw, pointer, start, limit, budget,
                         {"file": args["file"], "sha256": digest, "source_bytes": len(raw), "mode": mode})
    if mode == "diff":
        if not args["file"].lower().endswith((".diff", ".patch")):
            raise ValueError("diff mode requires a .diff or .patch artifact")
        # Header navigation only, not a patch parser or validation of Git semantics.
        prefixes = ("diff --git ", "diff --cc ", "diff --combined ", "@@ ", "@@@ ",
                    "rename from ", "rename to ", "copy from ", "copy to ",
                    "new file mode ", "deleted file mode ", "old mode ", "new mode ",
                    "Binary files ", "GIT binary patch", "index ", "--- ", "+++ ")
        matches = [i for i in range(start, total + 1) if lines[i - 1].startswith(prefixes)]
        selected, count = matches[:limit], len(matches)
    elif mode == "range":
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
                if mode in ("match", "diff"):
                    result["next"] = {"start": i, "column": 1}
                break
        else:
            full += int(offset == 0)
    if result["next"] is None and mode != "preview" and count > len(selected) and selected:
        result["next"] = {"start": selected[-1] + 1, "column": 1}
    result["omitted_lines"] = total - full
    result["partial"] = full != total
    if mode == "diff":
        result["note"] = "Patch header navigation only; not a complete diff, counts, review or apply. Recover exact patch lines with range and SHA-256; combined/binary changes require native Git review."
    if len(encoded(result)) > budget:
        raise ValueError("output bound exceeded")
    return result


TOOL = {"name": "inspect_output", "description": "Read bounded exact lines, JSON Pointer views or diff header navigation of a named UTF-8 artifact in an explicitly approved artifact directory. No commands or writes. Recover omitted lines by SHA-256 and range; never infer test success from preview.",
        "inputSchema": {"type": "object", "additionalProperties": False, "required": ["file"],
                        "properties": {"file": {"type": "string"}, "mode": {"enum": ["preview", "match", "range", "json", "diff"]},
                                       "needle": {"type": "string", "maxLength": 256}, "pointer": {"type": "string", "maxLength": 512},
                                       "start": {"type": "integer", "minimum": 1}, "column": {"type": "integer", "minimum": 1},
                                       "limit": {"type": "integer", "minimum": 1, "maximum": 100},
                                       "budget": {"type": "integer", "minimum": 1024, "maximum": 12000},
                                       "sha256": {"type": "string"}}},
        "annotations": {"readOnlyHint": True, "destructiveHint": False, "openWorldHint": False}}


def call_error(code):
    # Only fixed diagnostic codes; never echo paths, arguments or exception text.
    return {"content": [{"type": "text", "text": "Context request rejected: " + code}], "isError": True}


def context_error_code(exc):
    if isinstance(exc, UnicodeError):
        return "INVALID_ENCODING"
    if isinstance(exc, FileNotFoundError):
        return "ARTIFACT_NOT_FOUND"
    if isinstance(exc, PermissionError):
        return "ACCESS_DENIED"
    if isinstance(exc, OSError):
        return "ARTIFACT_IO"
    reason = str(exc)
    if reason == "artifact SHA-256 changed; do not reuse stale evidence":
        return "SHA_MISMATCH"
    if reason == "artifact changed; retry after writer closes":
        return "ARTIFACT_CHANGED"
    if reason in ("links/reparse points are not allowed", "explicit absolute artifact directory required",
                  "artifact directory required", "use a simple log artifact filename, not a path",
                  "sensitive artifact filename refused", "reserved filename",
                  "regular single-link file at most 4 MiB required"):
        return "ARTIFACT_SCOPE"
    if reason in ("output bound exceeded", "budget too small for metadata",
                  "budget too small for JSON view; use raw range",
                  "too many lines; produce a smaller explicit artifact"):
        return "OUTPUT_BOUND"
    return "INVALID_ARGUMENT_OR_FORMAT"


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
                args = params.get("arguments", {})
                meta = params.get("_meta", {})
                if set(params) - {"name", "arguments", "_meta"} or not isinstance(meta, dict) or (
                        "progressToken" in meta and type(meta["progressToken"]) not in (str, int)):
                    value = call_error("INVALID_ENVELOPE")
                elif not isinstance(args, dict):
                    value = call_error("INVALID_ARGUMENT_OBJECT")
                elif any(v is None for v in args.values()):
                    value = call_error("NULL_ARGUMENT")
                else:
                    try:
                        data = inspect_output(root, args)
                        value = {"content": [{"type": "text", "text": encoded(data).decode("ascii")}], "isError": False}
                    except (ValueError, OSError, UnicodeError) as exc:
                        value = call_error(context_error_code(exc))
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
    view.add_argument("--mode", choices=("preview", "match", "range", "json", "diff"), default="preview")
    view.add_argument("--needle", default="")
    view.add_argument("--pointer", default="")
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
