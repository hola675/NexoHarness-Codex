#!/usr/bin/env python3
"""Reproducible synthetic comparison of full artifacts and bounded Context MCP views."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
SERVER = ROOT / "tools" / "context-output.py"


def request(proc, request_id, method, params=None):
    frame = {"jsonrpc": "2.0", "id": request_id, "method": method}
    if params is not None:
        frame["params"] = params
    proc.stdin.write(json.dumps(frame, separators=(",", ":")) + "\n")
    proc.stdin.flush()
    return json.loads(proc.stdout.readline())


def main():
    workloads = {
        "log": ("synthetic.log", "\n".join(
            [f"step={i} status=ok detail=synthetic-padding-{i:04d}" for i in range(120)]
            + ["ERROR marker=E08C-LOG-731 request=synthetic-42"]),
            {"file": "synthetic.log", "mode": "match", "needle": "marker=E08C-LOG-731", "budget": 2048},
            ["marker=E08C-LOG-731", "request=synthetic-42"]),
        "json": ("synthetic.json", json.dumps({"noise": [f"pad-{i:04d}" for i in range(120)],
                                                 "result": {"marker": "E08C-JSON-284", "count": 731}},
                                                separators=(",", ":")),
                 {"file": "synthetic.json", "mode": "json", "pointer": "/result", "budget": 2048},
                 ["E08C-JSON-284", "731"]),
        "diff": ("synthetic.diff", "\n".join(
            [f" context synthetic-padding-{i:04d}" for i in range(120)]
            + ["diff --git a/src/synthetic.txt b/src/synthetic.txt", "--- a/src/synthetic.txt",
               "+++ b/src/synthetic.txt", "@@ -1 +1 @@", "+marker=E08C-DIFF-519"]),
                {"file": "synthetic.diff", "mode": "diff", "budget": 2048},
                ["@@ -1 +1 @@", "+marker=E08C-DIFF-519"]),
    }
    summaries = []
    with tempfile.TemporaryDirectory(prefix="nexoharness-context-benchmark-") as directory:
        artifact_root = Path(directory)
        for name, (filename, content, arguments, facts) in workloads.items():
            path = artifact_root / filename
            path.write_text(content + "\n", encoding="utf-8", newline="\n")
            proc = subprocess.Popen([sys.executable, "-B", str(SERVER), "--root", str(artifact_root), "mcp"],
                                    stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                                    text=True, encoding="utf-8")
            try:
                request(proc, 1, "initialize", {"protocolVersion": "2025-11-25", "capabilities": {},
                                                 "clientInfo": {"name": "synthetic-benchmark", "version": "1"}})
                proc.stdin.write(json.dumps({"jsonrpc": "2.0", "method": "notifications/initialized"}) + "\n")
                proc.stdin.flush()
                listing = request(proc, 2, "tools/list")
                called = request(proc, 3, "tools/call", {"name": "inspect_output", "arguments": arguments})
                first_text = called.get("result", {}).get("content", [{}])[0].get("text", "")
                first_view = json.loads(first_text) if first_text else {}
                responses = [first_text]
                calls = 1
                if name == "diff":
                    recovered = request(proc, 4, "tools/call", {"name": "inspect_output", "arguments": {
                        "file": filename, "mode": "range", "start": 125, "limit": 1,
                        "sha256": first_view["sha256"], "budget": 2048}})
                    responses.append(recovered["result"]["content"][0]["text"])
                    calls += 1
            finally:
                proc.stdin.close()
                proc.wait(timeout=10)
            result = called.get("result", {})
            listed_tools = listing.get("result", {}).get("tools", [])
            if (result.get("isError") or len(listed_tools) != 1
                    or listed_tools[0].get("name") != "inspect_output"):
                raise RuntimeError(f"{name}: MCP fixture call failed")
            returned = "\n".join(responses)
            preserved = sum(fact in content and fact in returned for fact in facts)
            if preserved != len(facts):
                raise RuntimeError(f"{name}: required synthetic fact omitted")
            summaries.append({"workload": name, "mcpCalls": calls, "listedTools": 1,
                              "sourceBytes": len(path.read_bytes()), "returnedTextBytes": len(returned.encode("utf-8")),
                              "requiredFacts": len(facts), "preservedFacts": preserved,
                              "status": "PASS"})
    print(json.dumps({"status": "PASS", "metric": "synthetic-literal-fact-preservation",
                      "runtime": "local MCP server over synthetic temporary fixtures",
                      "actualCodexTokens": "NOT_MEASURED", "cacheOrQuota": "NOT_MEASURED",
                      "semanticQuality": "NOT_MEASURED", "workloads": summaries,
                      "limitation": "Byte counts are not token savings or task quality."}, indent=2))


if __name__ == "__main__":
    main()
