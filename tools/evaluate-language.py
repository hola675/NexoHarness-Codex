#!/usr/bin/env python3
"""Measure prompt excerpts locally; never invoke models."""
import argparse
import hashlib
import json
import subprocess
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]

def evaluate(use_tokens):
    data = json.loads((ROOT / "evals/fixtures/linguistic-cases.json").read_text(encoding="utf-8"))
    variants = data["variantIds"]
    if len(variants) != len(set(variants)) or variants[0] != "es-original":
        raise ValueError("invalid inventory")
    for case in data["cases"]:
        if set(case["variants"]) != set(variants) or not case["criteria"]:
            raise ValueError("missing variant or criteria")
        source = subprocess.check_output(["git", "show", data["baselineCommit"] + ":" + case["sourcePath"]], cwd=ROOT, timeout=30)
        def oid(blob):
            return hashlib.sha1(f"blob {len(blob)}\0".encode() + blob).hexdigest()
        if oid(source) != case["sourceBlob"]:
            source = source.replace(b"\r\n", b"\n")
        if oid(source) != case["sourceBlob"] or case["variants"]["es-original"] not in source.decode("utf-8"):
            raise ValueError("frozen source anchor mismatch")
        if any(not isinstance(s, str) or not s.strip() for s in case["variants"].values()):
            raise ValueError("empty candidate")
    encoding = None
    if use_tokens:
        import tiktoken
        import importlib.metadata
        if importlib.metadata.version("tiktoken") != "0.12.0":
            raise ValueError("use pinned tiktoken 0.12.0")
        with patch("tiktoken.load.read_file", side_effect=RuntimeError("cache public vocabulary first")):
            encoding = tiktoken.get_encoding("o200k_base")
    def measure(s):
        return {"characters": len(s), "utf8Bytes": len(s.encode("utf-8")),
                "tokens": len(encoding.encode_ordinary(s)) if encoding else None}
    rows = []
    for v in variants:
        per_case = {c["id"]: measure(c["variants"][v]) for c in data["cases"]}
        totals = {k: sum(row[k] for row in per_case.values()) if k != "tokens" or encoding else None
                  for k in ("characters", "utf8Bytes", "tokens")}
        rows.append({"variant": v, **totals, "cases": per_case})
    for row in rows:
        row["characterDeltaPct"] = round(100 * (row["characters"] / rows[0]["characters"] - 1), 2)
        row["tokenDeltaPct"] = round(100 * (row["tokens"] / rows[0]["tokens"] - 1), 2) if encoding else None
    # Measure complete migrated files against the frozen baseline.
    catalog = json.loads((ROOT / "catalog/components.json").read_text(encoding="utf-8"))
    paths = ["templates/vscode/AGENTS.md"] + sorted(
        row["destination"] for row in catalog["components"]
        if row.get("evidence", {}).get("linguisticMigration") == "candidate")
    reference_paths = sorted({p for row in catalog["components"]
                              if row.get("evidence", {}).get("referenceLinguisticMigration") == "candidate"
                              for p in row["evidence"]["referenceLinguisticPaths"]})
    for p in reference_paths:
        if not any(p in row.get("supportFiles", []) for row in catalog["components"]):
            raise ValueError("reference not declared in supportFiles")
    migrated = []
    for path in paths + reference_paths:
        previous = subprocess.check_output(["git", "show", data["baselineCommit"] + ":" + path],
                                           cwd=ROOT, timeout=30).decode("utf-8")
        current = (ROOT / path).read_text(encoding="utf-8")
        migrated.append({"path": path, "before": measure(previous), "after": measure(current)})
    totals = {side: {key: sum(row[side][key] for row in migrated)
                     if key != "tokens" or encoding else None
                     for key in ("characters", "utf8Bytes", "tokens")}
              for side in ("before", "after")}
    groups = {}
    for label, selected in (("instructions", paths), ("references", reference_paths)):
        subset = [row for row in migrated if row["path"] in selected]
        groups[label] = {"count": len(subset), "totals": {side: {key: sum(row[side][key] for row in subset)
                          if key != "tokens" or encoding else None
                          for key in ("characters", "utf8Bytes", "tokens")} for side in ("before", "after")}}
    return {"sourceCommit": data["baselineCommit"], "migration": {"files": migrated, "totals": totals, "groups": groups}, "cases": len(data["cases"]),
            "tokenizer": "o200k_base / tiktoken 0.12.0" if encoding else None,
            "sharedOutputPolicy": measure(data["sharedOutputPolicy"]), "rows": rows,
            "semanticEquivalence": "NOT_RUN", "modelExecution": "NOT_RUN",
            "limitations": "Separately encoded excerpts/files; references on demand, not assumed session context; public tokenizer proxy, not Codex runtime or billed usage."}

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tokens", action="store_true")
    args = parser.parse_args()
    print(json.dumps(evaluate(args.tokens), indent=2))
