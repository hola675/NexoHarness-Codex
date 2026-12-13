#!/usr/bin/env python3
"""Create a disposable Codex IDE pilot outside the harness repository (Python 3.11+)."""
# Version 0.5.1 | 2026-12-13
import argparse
import json
from pathlib import Path
import re
import sys
import tomllib

ROOT = Path(__file__).resolve().parents[1]
SKILLS = {"harness-workflow", "context-budget", "team-routing", "team-task-contract",
          "team-coordination", "team-context-recovery", "implementation-discipline", "focused-testing",
          "canonical-project-documentation"}
PILOT_SUPPORT = {"focused-testing": {"references/quality-baseline.md"}}
ROLES = {"team-atlas", "team-lumen", "team-nexo", "team-prisma", "team-forja",
         "team-faro", "team-veritas", "team-bastion", "team-agora"}

def safe_source(relative):
    candidate = ROOT / relative
    if not candidate.resolve().is_relative_to(ROOT):
        raise ValueError(f"source outside repository: {relative}")
    for part in (candidate, *candidate.parents):
        if part == ROOT:
            break
        if part.is_symlink() or getattr(part, "is_junction", lambda: False)():
            raise ValueError(f"linked source: {relative}")
    return candidate.read_bytes()

def make_plan():
    catalog = json.loads(safe_source("catalog/components.json"))["components"]
    ids = [row["id"] for row in catalog]
    if len(ids) != len(set(ids)):
        raise ValueError("duplicate component identifiers")
    index = {row["id"]: row for row in catalog}
    plan = {}
    for name in sorted(ROLES):
        row = index[name]
        relative = f".codex/agents/{name}.toml"
        if row["kind"] != "agent" or row["status"] != "included" or row["destination"] != relative:
            raise ValueError(f"invalid role record: {name}")
        data = safe_source(relative)
        agent = tomllib.loads(data.decode("utf-8"))
        if agent.get("name") != name or not agent.get("description") or not agent.get("developer_instructions"):
            raise ValueError(f"invalid agent profile: {name}")
        plan[relative] = data
    for name in sorted(SKILLS):
        row = index[name]
        relative = f"plugins/nexo-harness/skills/{name}/SKILL.md"
        if (row["kind"] != "skill" or row["status"] != "included" or
                row["source"]["type"] != "first-party" or row["destination"] != relative or
                row.get("dependencies")):
            raise ValueError(f"skill needs review before portable copying: {name}")
        data = safe_source(relative)
        header = data.decode("utf-8").split("---", 2)
        if len(header) != 3 or header[0] or not re.search(rf"^name: {name}\s*$", header[1], re.M) or not re.search(r"^description:\s*\S", header[1], re.M):
            raise ValueError(f"invalid skill frontmatter: {name}")
        plan[f".agents/skills/{name}/SKILL.md"] = data
        prefix = f"plugins/nexo-harness/skills/{name}/"
        allowed = PILOT_SUPPORT.get(name, set())
        declared = row.get("supportFiles", [])
        expected = {prefix + item for item in allowed}
        if set(declared) != expected or len(declared) != len(expected):
            raise ValueError(f"unreviewed portable skill support files: {name}")
        for item in sorted(allowed):
            plan[f".agents/skills/{name}/{item}"] = safe_source(prefix + item)
    config = safe_source(".codex/config.toml")
    policy = tomllib.loads(config.decode("utf-8"))
    # Only the reviewed portable coordination defaults; never copy user settings.
    if (set(policy) != {"model", "model_reasoning_effort", "developer_instructions",
                        "agents", "skills", "features"}
            or policy["model"] != "gpt-6-luna"
            or policy["model_reasoning_effort"] != "medium"
            or not isinstance(policy["developer_instructions"], str)
            or not policy["developer_instructions"].strip()
            or policy["agents"] != {"enabled": True, "max_concurrent_threads_per_session": 4,
                                    "default_subagent_model": "gpt-6-luna",
                                    "default_subagent_reasoning_effort": "medium"}
            or policy["skills"] != {"include_instructions": True, "max_context_tokens": 6000}
            or not isinstance(policy["features"], dict)
            or set(policy["features"]) != {"multi_agent_v2"}
            or not isinstance(policy["features"]["multi_agent_v2"], dict)
            or set(policy["features"]["multi_agent_v2"]) != {"enabled", "multi_agent_mode_hint_text"}
            or policy["features"]["multi_agent_v2"]["enabled"] is not True
            or not isinstance(policy["features"]["multi_agent_v2"]["multi_agent_mode_hint_text"], str)
            or not policy["features"]["multi_agent_v2"]["multi_agent_mode_hint_text"].strip()):
        raise ValueError("review changed project configuration before copying")
    plan[".codex/config.toml"] = config
    plan["AGENTS.md"] = safe_source("templates/vscode/AGENTS.md")
    plan["docs/PROJECT-STATE.md"] = safe_source("templates/vscode/PROJECT-STATE.md")
    for name in ("price.py", "stock.py", "test_acceptance.py"):
        plan[name] = safe_source(f"evals/vscode-pilot/{name}")
    return plan

def prepare(target, preview, global_install=False, no_project_agents=False):
    # Only a new child of an existing parent, outside this checkout.
    target = target.absolute()
    parent = target.parent.resolve(strict=True)
    if not parent.is_dir() or target.parent != parent:
        raise ValueError("use a direct, existing, non-linked parent path")
    target = parent / target.name
    if target.exists() or target.is_symlink() or getattr(target, "is_junction", lambda: False)():
        raise ValueError("target must not exist; no existing project is modified")
    if target.is_relative_to(ROOT):
        raise ValueError("target must be outside harness repository")
    import os
    protected = [Path.home() / ".codex", Path.home() / ".agents"]
    if os.environ.get("CODEX_HOME"):
        protected.append(Path(os.environ["CODEX_HOME"]))
    if any(target.is_relative_to(p.resolve()) for p in protected):
        raise ValueError("refusing global Codex or agent directories")
    if global_install:
        plan = {"docs/PROJECT-STATE.md": safe_source("templates/vscode/PROJECT-STATE.md")}
        if not no_project_agents:
            plan["AGENTS.md"] = safe_source("evals/vscode-pilot/AGENTS.md")
        for name in ("price.py", "stock.py", "test_acceptance.py"):
            plan[name] = safe_source(f"evals/vscode-pilot/{name}")
    else:
        if no_project_agents:
            raise ValueError("--no-project-agents requires --global-install")
        plan = make_plan()
    if not preview:
        target.mkdir()
        # Exclusive writes. On interruption preserve partial directory for inspection.
        for relative, data in sorted(plan.items()):
            dest = target / relative
            dest.parent.mkdir(parents=True, exist_ok=True)
            with dest.open("xb") as handle:
                handle.write(data)
            if dest.read_bytes() != data:
                raise ValueError(f"copy verification failed: {relative}")
    return {"status": "PREVIEW" if preview else "PREPARED",
            "profiles": 0 if global_install else len(ROLES),
            "skills": 0 if global_install else len(SKILLS), "files": len(plan),
            "discovery": "user-global" if global_install else "isolated-local-fixture",
            "paths": sorted(plan), "runtime": "NOT_RUN"}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--target", required=True, type=Path)
    parser.add_argument("--preview", action="store_true")
    parser.add_argument("--global-install", action="store_true", help="fixture only; rely on previously installed user-global capabilities")
    parser.add_argument("--no-project-agents", action="store_true", help="global-install fixture only; exercise user-global instructions without project AGENTS.md")
    args = parser.parse_args()
    try:
        print(json.dumps(prepare(args.target, args.preview, args.global_install, args.no_project_agents), indent=2))
    except (OSError, ValueError, KeyError) as error:
        print(f"Pilot preparation failed: {error}", file=sys.stderr)
        return 1
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
