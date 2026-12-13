#!/usr/bin/env python3
"""Read-only local projection of NexoHarness source and curated proposal metadata."""
import argparse
import ast
import hashlib
import importlib.util
import json
import os
import operator
from pathlib import Path, PurePosixPath
import re
import sqlite3
import stat
import sys
from datetime import datetime, timezone

VERSION = "0.4.2"
MAX_FILE = 4 * 1024 * 1024
MAX_NODES = 500
MAX_EDGES = 1500
ID = re.compile(r"[a-z][a-z0-9-]{0,79}\Z")
OWN_TOOLS = {
    "nexo-context-output": ("tools/context-output.py", ("json_view", "serve")),
    "nexo-learning": ("tools/learning-ledger.py", ("add", "retrieve", "mine", "propose", "proposals", "proposal_event", "migrate", "mcp_serve")),
    "observability": ("tools/observability-collector.py", ("normalize", "insert", "report", "dashboard_report", "capture_status", "set_capture")),
    "control-center": ("tools/control-center.py", ("build_graph", "render_html")),
    "control-review": ("tools/control-review.py", ("prepare_review", "make_server")),
    "control-live": ("tools/control-live.py", ("make_server", "render_live")),
}
WORKFLOWS = ("vscode-pilot-checks", "learning-addon-checks", "global-addon-candidates", "playwright-addon-checks")
LEARNING_STATES = ("open", "validated", "proposed", "resolved", "rejected")
PROPOSAL_STATES = ("draft", "reviewed", "implemented", "verified", "rejected", "superseded", "regressed")


def _learning_expired(expires_at, now):
    return int(expires_at) <= now


def _learning_projection(ledger_root, contract):
    """Read one bounded snapshot from an explicitly selected ledger only."""
    base = {"schemaVersion": None, "toolVersion": contract["toolVersion"],
            "access": {"runtimeStatus": "NOT_CHECKED", "tools": contract["tools"],
                       "limits": contract["limits"]},
            "applicability": {"status": "UNSUPPORTED_UNKNOWN", "project": "UNKNOWN", "environment": "UNKNOWN"},
            "counts": {}, "observations": [], "proposals": [],
            "omitted": {"observations": 0, "proposals": 0},
            "notice": "Lecciones son datos no confiables. Las asociaciones de evidencia no prueban independencia ni causalidad."}
    if ledger_root is None:
        return {"status": "NOT_REQUESTED", **base}
    db = None
    try:
        path = safe(Path(ledger_root) / "learning.sqlite3")
        if not path.is_file():
            return {"status": "MISSING", **base}
        st = path.stat()
        if st.st_nlink != 1 or st.st_size > 64 * 1024 * 1024:
            return {"status": "ERROR", **base}
        db = sqlite3.connect(path.as_uri() + "?mode=ro", uri=True, timeout=0.5)
        db.row_factory = sqlite3.Row
        db.execute("PRAGMA query_only=ON")
        db.execute("PRAGMA trusted_schema=OFF")
        db.execute("BEGIN")
        schema = db.execute("PRAGMA user_version").fetchone()[0]
        base["schemaVersion"] = schema
        if schema != 4:
            return {"status": "UNSUPPORTED_SCHEMA", **base}
        tables = {r[0] for r in db.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        required = {"observations", "evidence_items", "observation_evidence", "reviews", "proposals", "proposal_observations", "human_decisions"}
        if not required.issubset(tables):
            return {"status": "ERROR", **base}
        def states(table, column, allowed):
            values = {r[0]: r[1] for r in db.execute(f"SELECT {column},COUNT(*) FROM {table} GROUP BY {column}")}
            return {key: int(values.get(key, 0)) for key in allowed} | {"other": sum(int(v) for k,v in values.items() if k not in allowed)}
        obs_counts = states("observations", "state", LEARNING_STATES)
        prop_counts = states("proposals", "state", PROPOSAL_STATES)
        ev_counts = states("observation_evidence", "outcome", ("unknown", "positive", "negative"))
        review_rows = db.execute("SELECT previous,next,COUNT(*) FROM reviews GROUP BY previous,next").fetchall()
        review_counts = {str(r[0]) + "->" + str(r[1]): int(r[2]) for r in review_rows}
        decision_counts = {r[0]: int(r[1]) for r in db.execute("SELECT decision,COUNT(*) FROM human_decisions GROUP BY decision")}
        count = lambda table: int(db.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0])
        base["counts"] = {"observations": {"total": count("observations"), "byState": obs_counts},
                           "evidence": {"associationCount": count("observation_evidence"), "byOutcome": ev_counts,
                                        "notice": "Una referencia compartida o repetida se cuenta como asociación; no equivale a recurrencia independiente."},
                           "proposals": {"total": count("proposals"), "byState": prop_counts},
                           "reviews": {"total": count("reviews"), "byTransition": review_counts},
                           "decisions": {"total": count("human_decisions"), "byDecision": decision_counts}}
        if not any((base["counts"]["observations"]["total"], base["counts"]["evidence"]["associationCount"],
                    base["counts"]["proposals"]["total"], base["counts"]["reviews"]["total"],
                    base["counts"]["decisions"]["total"])):
            return {"status": "NO_DATA", **base}
        now = int(datetime.now(timezone.utc).timestamp())
        obs_rows = db.execute("SELECT id,created,updated,target,role,kind,lesson,state,expires_at,affected_roles,skills FROM observations ORDER BY updated DESC,id LIMIT 51").fetchall()
        for row in obs_rows[:50]:
            ev = {r[0]: int(r[1]) for r in db.execute("SELECT outcome,COUNT(*) FROM observation_evidence WHERE observation_id=? GROUP BY outcome", (row["id"],))}
            base["observations"].append({"id": text_field(row["id"], 64), "created": row["created"], "updated": row["updated"],
                "target": text_field(row["target"],80), "role": text_field(row["role"],32), "kind": text_field(row["kind"],32),
                "affectedRoles": json.loads(row["affected_roles"]), "skills": json.loads(row["skills"]),
                "lesson": text_field(row["lesson"],480), "state": text_field(row["state"],24), "expiresAt": row["expires_at"],
                "expired": _learning_expired(row["expires_at"], now), "evidenceCount": sum(ev.values()),
                "evidenceCounts": {k: ev.get(k,0) for k in ("unknown","positive","negative")},
                "evidenceBalance": "mixed" if ev.get("positive") and ev.get("negative") else "positive" if ev.get("positive") else "negative" if ev.get("negative") else "unknown"})
        base["omitted"]["observations"] = max(0, count("observations") - len(base["observations"]))
        prop_rows = db.execute("SELECT id,target,author,baseline,payload,state,created,updated,implementation_revision FROM proposals ORDER BY updated DESC,id LIMIT 51").fetchall()
        for row in prop_rows[:50]:
            payload = json.loads(row["payload"])
            last = db.execute("SELECT stage,revision,decision,created FROM human_decisions WHERE proposal_id=? ORDER BY created DESC,rowid DESC LIMIT 1", (row["id"],)).fetchone()
            base["proposals"].append({"id": text_field(row["id"],64), "target": text_field(row["target"],80),
                "author": text_field(row["author"],32), "risk": text_field(payload.get("risk"),20), "state": text_field(row["state"],24),
                "created": row["created"], "updated": row["updated"], "baselineRevision": text_field(row["baseline"],40),
                "implementationRevision": text_field(row["implementation_revision"],40) if row["implementation_revision"] else None,
                "affectedComponents": [text_field(x,80) for x in payload.get("affected_components",[])[:12] if isinstance(x,str)],
                "observationCount": int(db.execute("SELECT COUNT(*) FROM proposal_observations WHERE proposal_id=?",(row["id"],)).fetchone()[0]),
                "lastDecision": ({"stage":last["stage"],"revision":last["revision"],"decision":last["decision"],"created":last["created"],"freshness":"NOT_REVALIDATED"} if last else None)})
        base["omitted"]["proposals"] = max(0, count("proposals") - len(base["proposals"]))
        return {"status": "READY", **base}
    except (ValueError, OSError, sqlite3.Error, TypeError, KeyError, json.JSONDecodeError, OverflowError):
        return {"status": "ERROR", **base}
    finally:
        if db is not None:
            db.close()


def safe(path):
    p = Path(os.path.abspath(path))
    for part in reversed((p, *p.parents)):
        try:
            s = part.lstat()
        except FileNotFoundError:
            continue
        if stat.S_ISLNK(s.st_mode) or getattr(s, "st_file_attributes", 0) & 0x400:
            raise ValueError("links or reparse points refused")
    return p


def read_source(root, relative, fingerprints):
    posix = PurePosixPath(relative)
    if posix.is_absolute() or ".." in posix.parts or "\\" in relative or ":" in relative:
        raise ValueError("invalid source path")
    path = safe(root.joinpath(*posix.parts))
    st = path.stat()
    if not stat.S_ISREG(st.st_mode) or st.st_nlink != 1 or st.st_size > MAX_FILE:
        raise ValueError("source must be a bounded regular file")
    with path.open("rb") as stream:
        data = stream.read(MAX_FILE + 1)
    after = path.stat()
    if len(data) != st.st_size or len(data) > MAX_FILE or (st.st_size, st.st_mtime_ns, st.st_ino) != (after.st_size, after.st_mtime_ns, after.st_ino):
        raise ValueError("source changed during read")
    fingerprints[relative] = hashlib.sha256(data).hexdigest()
    return data.decode("utf-8-sig")


def identifier(value):
    if not isinstance(value, str) or not ID.fullmatch(value):
        raise ValueError("invalid catalog identifier")
    return value


def text_field(value, limit=240):
    if not isinstance(value, str):
        return ""
    return value[:limit]


def static_integer(expression):
    """Evaluate bounded integer literals/operators from source AST without execution."""
    if type(expression) is int:
        return expression
    if isinstance(expression, ast.Constant) and type(expression.value) is int:
        return expression.value
    if isinstance(expression, ast.BinOp):
        left, right = static_integer(expression.left), static_integer(expression.right)
        operations = {ast.Add: operator.add, ast.Sub: operator.sub,
                      ast.Mult: operator.mul, ast.FloorDiv: operator.floordiv}
        fn = operations.get(type(expression.op))
        if fn is not None:
            try:
                value = fn(left, right)
            except ArithmeticError as exc:
                raise ValueError("invalid bounded integer expression") from exc
            if type(value) is int and abs(value) <= 1_000_000_000:
                return value
    raise ValueError("expected bounded integer constant")


def _ast_dict_value(node, key):
    if not isinstance(node, ast.Dict):
        return None
    for candidate, value in zip(node.keys, node.values):
        if isinstance(candidate, ast.Constant) and candidate.value == key:
            return value
    return None


def _ast_path(node, *keys):
    for key in keys:
        node = _ast_dict_value(node, key)
        if node is None:
            return None
    return node


def _ast_string(node):
    return node.value if isinstance(node, ast.Constant) and isinstance(node.value, str) else None


def _ast_bool(node):
    return node.value if isinstance(node, ast.Constant) and type(node.value) is bool else None


def _ast_int(node):
    try:
        return static_integer(node) if node is not None else None
    except (ValueError, ArithmeticError):
        return None


def learning_contract(tree):
    """Extract bounded source declarations without importing or evaluating ledger code."""
    assignments = {target.id: item.value for item in tree.body if isinstance(item, ast.Assign)
                   for target in item.targets if isinstance(target, ast.Name)}
    version = _ast_string(assignments.get("VERSION")) or "UNKNOWN"

    def schema_branches(schema):
        """Return statically declared schema branches without evaluating source."""
        branches = _ast_dict_value(schema, "oneOf")
        if isinstance(branches, ast.List):
            return [item for item in branches.elts if isinstance(item, ast.Dict)]
        return [schema] if isinstance(schema, ast.Dict) else []

    query_schema = _ast_dict_value(assignments.get("QUERY_TOOL"), "inputSchema")
    query_branches = schema_branches(query_schema)

    def property_nodes(branches, name):
        result = []
        for branch in branches:
            properties = _ast_dict_value(branch, "properties")
            node = _ast_dict_value(properties, name)
            if isinstance(node, ast.Dict):
                result.append(node)
        return result

    action_values = []
    for action_node in property_nodes(query_branches, "action"):
        value = _ast_string(_ast_dict_value(action_node, "const"))
        enum_node = _ast_dict_value(action_node, "enum")
        if value is not None:
            action_values.append(value)
        elif isinstance(enum_node, ast.List):
            action_values.extend(value for item in enum_node.elts
                                 if (value := _ast_string(item)) is not None)

    def maximum_property(name, key):
        values = [_ast_int(_ast_dict_value(node, key)) for node in property_nodes(query_branches, name)]
        usable = [value for value in values if value is not None]
        return max(usable) if usable else None

    def tool(name, exposure=None):
        declaration = assignments.get(name)
        name_value = _ast_string(_ast_dict_value(declaration, "name"))
        readonly = _ast_bool(_ast_path(declaration, "annotations", "readOnlyHint"))
        actions_node = _ast_path(declaration, "inputSchema", "properties", "action", "enum")
        actions = None
        if isinstance(actions_node, ast.List):
            parsed = [_ast_string(item) for item in actions_node.elts]
            if all(item is not None for item in parsed):
                actions = parsed
        if name == "QUERY_TOOL" and action_values:
            actions = sorted(set(action_values))
        result = {"name": name_value or "NOT_DECLARED",
                  "readOnly": readonly if readonly is not None else "UNKNOWN",
                  "actions": actions if actions is not None else "NOT_DECLARED"}
        if exposure is not None:
            result["exposure"] = exposure
        return result
    query, record = tool("QUERY_TOOL"), tool("DRAFT_TOOL", "ONLY_WITH_--allow-drafts")
    lesson_node = _ast_path(assignments.get("OBSERVATION_SCHEMA"), "properties", "lesson", "maxLength")
    limits = {"maxRequestBytes": _ast_int(assignments.get("MCP_MAX_REQUEST")) or "UNKNOWN",
              "maxResultBytes": _ast_int(assignments.get("MCP_MAX_RESULT")) or "UNKNOWN",
              "maxQueryChars": maximum_property("query", "maxLength") or "UNKNOWN",
              "maxRetrieveItems": maximum_property("limit", "maximum") or "UNKNOWN",
              "maxObservations": _ast_int(assignments.get("MAX_ROWS")) or "UNKNOWN",
              "maxLessonChars": _ast_int(lesson_node) or "UNKNOWN",
              "maxValidityDays": _ast_int(assignments.get("MAX_VALIDITY_DAYS")) or "UNKNOWN",
              "maxProjectionRecords": 50}
    return {"toolVersion": version, "tools": [query, record], "limits": limits}


def context_contract(tree, version):
    tool_assignment = next((item for item in tree.body if isinstance(item, ast.Assign)
                            and any(isinstance(target, ast.Name) and target.id == "TOOL"
                                    for target in item.targets)), None)
    constants = {target.id: item.value for item in tree.body if isinstance(item, ast.Assign)
                 for target in item.targets if isinstance(target, ast.Name)}
    if tool_assignment is None:
        raise ValueError("context MCP tool declaration missing")
    declaration = ast.literal_eval(tool_assignment.value)
    if not isinstance(declaration, dict) or not isinstance(declaration.get("name"), str):
        raise ValueError("context MCP tool declaration invalid")
    schema = declaration.get("inputSchema", {})
    properties = schema.get("properties", {}) if isinstance(schema, dict) else {}
    modes = properties.get("mode", {}).get("enum", [])
    if not isinstance(modes, list) or not modes or any(not isinstance(mode, str) for mode in modes):
        raise ValueError("context MCP tool modes missing")
    limits = {
        "maxFileBytes": static_integer(constants["MAX_FILE"]),
        "maxLines": static_integer(constants["MAX_LINES"]),
        "maxRequestBytes": static_integer(constants["MAX_REQUEST"]),
        "minBudgetBytes": static_integer(properties["budget"]["minimum"]),
        "maxBudgetBytes": static_integer(properties["budget"]["maximum"]),
        "maxItems": static_integer(properties["limit"]["maximum"]),
    }
    return {
        "version": version,
        "declarationStatus": "SOURCE_DECLARED",
        "nativeDiscoveryStatus": "NOT_VERIFIED_BY_PANEL",
        "exposedTools": [{"name": declaration["name"],
                          "description": text_field(declaration.get("description", ""), 320),
                          "readOnly": declaration.get("annotations", {}).get("readOnlyHint") is True,
                          "modes": modes}],
        "internalFunctions": [
            {"name": "json_view", "role": "Función auxiliar de vista estructural JSON"},
            {"name": "serve", "role": "Bucle del servidor MCP stdio"}],
        "limits": limits,
        "recovery": ["Rango fijado por SHA-256", "Coincidencia literal", "JSON Pointer", "Navegación de encabezados diff"],
        "testSource": "tests/test_context_output.py",
        "metricsStatus": "NOT_INSTRUMENTED",
        "securityStatus": "SOURCE_CONTROLS_ONLY_NOT_RUNTIME_CERTIFIED",
        "securityControls": [
            "Nombres simples dentro de una raíz explícita; se rechazan rutas y nombres sensibles",
            "Se rechazan enlaces simbólicos, puntos de reanálisis y archivos con varios enlaces",
            "UTF-8 estricto, límites de archivo/líneas/solicitud/salida y rechazo de hashes obsoletos",
            "MCP no expone escritura, captura ni ejecución de comandos"],
        "activeRootStatus": "CONFIGURATION_NOT_READ_BY_PANEL",
    }


def build_graph(source_root, ledger_root=None):
    root = safe(source_root)
    if not root.is_dir():
        raise ValueError("source directory required")
    fingerprints = {}
    nodes, edges = {}, {}
    warnings = []

    def node(key, label, kind, version="", status="", source="", details=None):
        if key in nodes:
            raise ValueError("duplicate node: " + key)
        if len(nodes) >= MAX_NODES:
            raise ValueError("graph node capacity exceeded")
        nodes[key] = {"id": key, "label": label, "kind": kind,
                      "version": text_field(version, 80), "status": text_field(status, 80),
                      "source": source, "details": details or {}}

    def edge(a, b, relation, source, evidence="declared"):
        if a not in nodes or b not in nodes:
            raise ValueError("missing graph endpoint")
        k = (a, b, relation, source)
        if k not in edges:
            if len(edges) >= MAX_EDGES:
                raise ValueError("graph edge capacity exceeded")
            edges[k] = {"from": a, "to": b, "relation": relation, "source": source, "evidence": evidence}

    def load_json(path):
        return json.loads(read_source(root, path, fingerprints))

    component_path = "catalog/components.json"
    provider_path = "catalog/providers.json"
    manifest_path = "plugins/nexo-harness/plugin.json"
    components = load_json(component_path)["components"]
    registry = load_json(provider_path)
    manifest = load_json(manifest_path)
    node("core", "NexoHarness CORE", "core", manifest["version"], "source", manifest_path)
    node("coordinator:code", "Code Coordinator", "coordinator", status="declared",
         source="templates/vscode/AGENTS.md",
         details={"collaboration_mode": "Default", "execution_mode": "native Codex host",
                  "activity": "NOT_OBSERVED", "runtime_certified": False})
    edge("coordinator:code", "core", "leads", "templates/vscode/AGENTS.md", "static")
    for c in components:
        name = identifier(c["id"])
        key = "component:" + name
        kind = c["kind"]
        if kind not in ("agent", "skill", "tool"):
            raise ValueError("unexpected component kind")
        destination = c.get("destination", "")
        node(key, name, kind, c["source"].get("version", ""), c["status"], component_path,
             {"destination": text_field(destination, 240),
              "catalog_checks": {k: text_field(v, 80) for k, v in c.get("evidence", {}).items()
                                 if k in ("currentCatalogValidation", "currentPackageVerification", "currentVscodeInvocation", "functionalEquivalence")}})
        edge("core", key, "catalogs", component_path)
        if kind == "agent":
            edge("coordinator:code", key, "delegates-to", component_path, "static")
    for c in components:
        for dep in c.get("dependencies", []):
            target = "component:" + dep
            if target in nodes:
                edge("component:" + c["id"], target, "depends-on", component_path)
            else:
                warnings.append("Unresolved component dependency: " + text_field(dep))
    for p in registry["providers"]:
        name = identifier(p["id"])
        key = "provider:" + name
        node(key, name, "provider", p["source"].get("version", ""), p["availability"], provider_path,
             {"modality": text_field(p.get("modality", "")),
              "function": text_field(p.get("function", "")),
              "lifecycle": {k: text_field(v, 80) for k, v in p.get("lifecycle", {}).items()},
              "evidence_scope": text_field(p.get("lastEvidence", {}).get("scope", ""))})
        edge("core", key, "catalogs", provider_path)
        for role in p.get("responsibleSpecialists", []):
            target = "core" if role == "coordinator" else "component:" + (role if role.startswith("team-") else "team-" + role)
            if target in nodes:
                edge(target, key, "responsible-for", provider_path)
            else:
                warnings.append("Unresolved provider role: " + text_field(role))
        for dep in p.get("dependencies", []):
            if not isinstance(dep, str) or len(dep) > 160:
                raise ValueError("invalid dependency")
            target = "dependency:" + dep
            if target not in nodes:
                node(target, dep, "dependency", status="declared", source=provider_path)
            edge(key, target, "depends-on", provider_path)
    # Parse fixed first-party source paths without importing or executing them.
    context_snapshot = None
    learning_contract_snapshot = None
    for name, (path, functions) in OWN_TOOLS.items():
        tree = ast.parse(read_source(root, path, fingerprints), filename=path)
        declarations = {item.name: item for item in tree.body if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef))}
        version = ""
        for item in tree.body:
            if isinstance(item, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "VERSION" for t in item.targets):
                if isinstance(item.value, ast.Constant) and isinstance(item.value.value, str):
                    version = item.value.value
        key = "own:" + name
        node(key, name, "own-tool", version, "source", path)
        edge("core", key, "contains", path, "static")
        if name == "nexo-context-output":
            context_snapshot = context_contract(tree, version)
            for exposed in context_snapshot["exposedTools"]:
                target = key + ":mcp:" + exposed["name"]
                node(target, exposed["name"], "tool", version, "source-declared", path,
                     {"discovery": context_snapshot["nativeDiscoveryStatus"],
                      "read_only": exposed["readOnly"], "modes": exposed["modes"]})
                edge(key, target, "declares", path, "static")
        if name == "nexo-learning":
            learning_contract_snapshot = learning_contract(tree)
        for function in functions:
            if function not in declarations:
                raise ValueError("missing first-party declaration: " + function)
            entry = declarations[function]
            target = key + ":" + function
            node(target, function, "function", version, "declared", path,
                 {"line": entry.lineno, "signature_parameters": [a.arg for a in entry.args.args]})
            edge(key, target, "declares", path, "static")
    for workflow in WORKFLOWS:
        path = ".github/workflows/" + workflow + ".yml"
        read_source(root, path, fingerprints)
        key = "workflow:" + workflow
        node(key, workflow, "workflow", status="source", source=path)
        edge("core", key, "contains", path, "static")
    learning_intelligence = _learning_projection(ledger_root, learning_contract_snapshot or {
        "toolVersion": "UNKNOWN", "tools": [], "limits": {"maxProjectionRecords": 50}})
    ledger_status = {"NOT_REQUESTED":"not-requested", "MISSING":"missing", "NO_DATA":"read-only-v4-empty",
                     "READY":"read-only-v4", "UNSUPPORTED_SCHEMA":"unsupported-schema-" + str(learning_intelligence.get("schemaVersion")),
                     "ERROR":"unavailable"}[learning_intelligence["status"]]
    if learning_intelligence["status"] == "UNSUPPORTED_SCHEMA":
        warnings.append("Ledger requires explicit migration; no writes performed.")
    if learning_intelligence["status"] == "ERROR":
        warnings.append("Explicit ledger unavailable, malformed or unsafe; no writes performed.")
    if learning_intelligence["omitted"]["observations"] or learning_intelligence["omitted"]["proposals"]:
        warnings.append("Learning intelligence records are bounded to the 50 most recently updated per type.")
    for proposal in learning_intelligence["proposals"]:
        if not re.fullmatch(r"[0-9a-f]{64}", proposal["id"]) or not re.fullmatch(r"[0-9a-f]{40}", proposal["baselineRevision"]):
            continue
        key = "proposal:" + proposal["id"]
        target = proposal["target"]
        node(key, "Propuesta " + proposal["id"][:12], "proposal", proposal["baselineRevision"], proposal["state"],
             "learning.sqlite3/proposals", {"target": target, "risk": proposal["risk"]})
        edge("own:nexo-learning", key, "records", "learning.sqlite3/proposals", "ledger-record")
        for component in sorted(set(proposal["affectedComponents"]) | {target}):
            if not ID.fullmatch(component):
                continue
            matches = [k for k in ("component:" + component, "own:" + component, "provider:" + component) if k in nodes]
            if len(matches) == 1:
                edge(key, matches[0], "affects", "learning.sqlite3/proposals", "ledger-record")
            else:
                warnings.append("Unresolved or ambiguous proposal target: " + component)
    # Detect changes to the selected source files during the collection.
    verified = {}
    for path in fingerprints:
        read_source(root, path, verified)
    if verified != fingerprints:
        raise ValueError("source changed while building graph")
    digest = hashlib.sha256(json.dumps(fingerprints, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    return {"schema": 1, "version": VERSION, "created_utc": datetime.now(timezone.utc).isoformat(),
            "source_fingerprint": digest, "source_files": fingerprints,
            "ledger_status": ledger_status, "runtime_certified": False,
            "native_lifecycle": {
                "evidence_source": "NO_NATIVE_SESSION_EVENT_SOURCE",
                "stages": {"installed": "UNKNOWN", "discovered": "UNKNOWN", "enabled": "UNKNOWN",
                           "session_available": "UNKNOWN", "invoked": "NOT_OBSERVED",
                           "executed": "NOT_OBSERVED", "verified": "NOT_OBSERVED"},
                "runtime_certified": False},
            "context_intelligence": context_snapshot,
            "learning_intelligence": learning_intelligence,
            "notice": "Source snapshot and declared relations; not a live runtime, call graph or authenticated approval.",
            "warnings": sorted(set(warnings)), "nodes": list(nodes.values()), "edges": list(edges.values())}


def metrics_snapshot(root, days=7):
    if root is None:
        return {"status": "NOT_REQUESTED", "notice": "No metrics directory was authorized for this view."}
    # Load only the shipped sibling implementation, not code selected by the source argument.
    spec = importlib.util.spec_from_file_location("nexo_observability", Path(__file__).with_name("observability-collector.py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    try:
        return module.dashboard_report(safe(root), days)
    except (ValueError, OSError, sqlite3.Error, TypeError, KeyError, OverflowError):
        return {"status": "UNAVAILABLE", "notice": "Metrics database or settings missing, busy, unsupported or unsafe; no writes performed."}


def database_health(root, filename, schemas):
    if root is None:
        return {"status": "NOT_REQUESTED"}
    db = None
    try:
        path = safe(Path(root) / filename)
        if not path.is_file():
            return {"status": "MISSING"}
        st = path.stat()
        if st.st_nlink != 1 or st.st_size > 64 * 1024 * 1024:
            return {"status": "UNSAFE_OR_OVERSIZED"}
        db = sqlite3.connect(path.as_uri() + "?mode=ro", uri=True, timeout=0.2)
        db.execute("PRAGMA query_only=ON")
        db.execute("PRAGMA trusted_schema=OFF")
        db.execute("BEGIN")
        schema = db.execute("PRAGMA user_version").fetchone()[0]
        if schema not in schemas:
            return {"status": "UNSUPPORTED_SCHEMA", "schema": schema}
        # Bound expensive integrity operations; do not expose raw database errors.
        import time
        deadline = time.monotonic() + 1.0
        db.set_progress_handler(lambda: int(time.monotonic() >= deadline), 1000)
        quick = db.execute("PRAGMA quick_check(1)").fetchone()
        foreign = db.execute("PRAGMA foreign_key_check").fetchone()
        if quick != ("ok",):
            return {"status": "CORRUPT", "schema": schema, "quick_check": "FAIL",
                    "foreign_key_check": "NOT_RUN",
                    "notice": "Bounded SQLite checks only; not full integrity or runtime certification."}
        return {"status": "CHECKED" if foreign is None else "ISSUES",
                "schema": schema, "quick_check": "PASS" if quick == ("ok",) else "FAIL",
                "foreign_key_check": "PASS" if foreign is None else "FAIL",
                "notice": "Bounded SQLite checks only; not full integrity or runtime certification."}
    except (ValueError, OSError, sqlite3.Error):
        return {"status": "UNAVAILABLE_OR_TIMEOUT"}
    finally:
        if db is not None:
            db.close()


def build_snapshot(source, ledger=None, observability=None, days=7, check_databases=False):
    graph = build_graph(source, ledger)
    graph["metrics"] = metrics_snapshot(observability, days)
    graph["health"] = {"status": "NOT_REQUESTED"} if not check_databases else {
        "status": "BOUNDED_READ_ONLY",
        "learning": database_health(ledger, "learning.sqlite3", (4,)),
        "observability": database_health(observability, "metrics.sqlite3", (1,))}
    return graph


def render_html(graph, template):
    # JSON is data, not executable JS. Escape all characters that could close the script element.
    payload = json.dumps(graph, ensure_ascii=True, separators=(",", ":")).replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026")
    if template.count("<!--GRAPH_DATA-->") != 1:
        raise ValueError("invalid control center template")
    return template.replace("<!--GRAPH_DATA-->", payload)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", required=True, type=Path)
    parser.add_argument("--ledger", type=Path, help="explicit existing curated ledger (optional)")
    parser.add_argument("--observability", type=Path, help="explicit existing metrics directory (optional)")
    parser.add_argument("--days", type=int, choices=range(1,31), default=7)
    parser.add_argument("--check-databases", action="store_true", help="explicit bounded read-only SQLite checks")
    parser.add_argument("--format", choices=("json", "html"), default="json")
    parser.add_argument("--output", type=Path, help="new file only; required for HTML")
    args = parser.parse_args()
    try:
        graph = build_snapshot(args.source, args.ledger, args.observability, args.days, args.check_databases)
        if args.format == "html":
            if args.output is None:
                raise ValueError("HTML requires a new output path")
            template = read_source(safe(args.source), "tools/control-center.html", {})
            output = render_html(graph, template)
        else:
            # ASCII JSON is lossless and independent of Windows console code page.
            output = json.dumps(graph, ensure_ascii=True, indent=2)
        if args.output is None:
            print(output)
        else:
            path = safe(args.output)
            if path.suffix.lower() != ("." + args.format):
                raise ValueError("output extension must match format")
            with path.open("x", encoding="utf-8", newline="\n") as stream:
                stream.write(output)
            print("CREATED", path.name)
    except (ValueError, OSError, sqlite3.Error, KeyError, TypeError, SyntaxError, RecursionError) as exc:
        print("BLOCKED:", str(exc), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
