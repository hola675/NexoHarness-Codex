#!/usr/bin/env python3
"""Local, explicitly curated learning ledger. Never reads sessions or edits skills."""
import argparse
from datetime import datetime, timezone
import difflib
import hashlib
import json
import os
from pathlib import Path
import re
import sqlite3
import stat
import sys
import time
import unicodedata

ROOT = Path(os.environ.get("CODEX_HOME", str(Path.home() / ".codex"))) / "nexo-harness/addons/learning"
VERSION = "0.6.1"
DB_VERSION = 4
ROLES = {"atlas", "lumen", "nexo", "prisma", "forja", "faro", "veritas", "bastion", "agora", "kronos", "coordinator"}
KINDS = {"correction", "failure", "repetition", "decision", "improvement"}
OUTCOMES = {"unknown", "positive", "negative"}
TRANSITIONS = {
    "open": {"validated", "rejected"},
    "validated": {"proposed", "rejected"},
    "proposed": {"resolved", "rejected"},
    "resolved": set(),
    "rejected": set(),
}
BASE_FIELDS = {"role", "kind", "target", "lesson", "evidence"}
OPTIONAL_FIELDS = {"outcome", "affected_roles", "skills", "validity_days"}
MAX_ROWS = 10000
MAX_VALIDITY_DAYS = 3650
DEFAULT_VALIDITY_DAYS = 365
SCHEMA = """
CREATE TABLE observations (
 id TEXT PRIMARY KEY,
 created INTEGER NOT NULL,
 updated INTEGER NOT NULL,
 role TEXT NOT NULL CHECK(role IN ('atlas','lumen','nexo','prisma','forja','faro','veritas','bastion','agora','kronos','coordinator')),
 kind TEXT NOT NULL CHECK(kind IN ('correction','failure','repetition','decision','improvement')),
 target TEXT NOT NULL,
 lesson TEXT NOT NULL,
 canonical_lesson TEXT NOT NULL,
 affected_roles TEXT NOT NULL,
 skills TEXT NOT NULL,
 expires_at INTEGER NOT NULL,
 state TEXT NOT NULL DEFAULT 'open' CHECK(state IN ('open','validated','proposed','resolved','rejected')),
 UNIQUE(role, kind, target, canonical_lesson)
);
CREATE INDEX observations_state ON observations(state, expires_at, created, id);
CREATE TABLE evidence_items (
 id TEXT PRIMARY KEY,
 ref TEXT NOT NULL UNIQUE,
 created INTEGER NOT NULL
);
CREATE TABLE observation_evidence (
 observation_id TEXT NOT NULL REFERENCES observations(id),
 evidence_id TEXT NOT NULL REFERENCES evidence_items(id),
 observed_at INTEGER NOT NULL,
 outcome TEXT NOT NULL CHECK(outcome IN ('unknown','positive','negative')),
 PRIMARY KEY(observation_id, evidence_id)
);
CREATE TABLE reviews (
 id INTEGER PRIMARY KEY,
 observation_id TEXT NOT NULL REFERENCES observations(id),
 created INTEGER NOT NULL,
 previous TEXT NOT NULL,
 next TEXT NOT NULL,
 evidence_id TEXT NOT NULL REFERENCES evidence_items(id),
 UNIQUE(observation_id, previous, next, evidence_id)
);
"""
PROPOSAL_SCHEMA = """
CREATE TABLE proposals (
 id TEXT PRIMARY KEY, target TEXT NOT NULL, author TEXT NOT NULL,
 baseline TEXT NOT NULL, payload TEXT NOT NULL, snapshot TEXT NOT NULL,
 created INTEGER NOT NULL, updated INTEGER NOT NULL,
 state TEXT NOT NULL CHECK(state IN ('draft','reviewed','implemented','verified','rejected','superseded','regressed')),
 implementation_revision TEXT
);
CREATE INDEX proposals_state ON proposals(state,target,created,id);
CREATE TABLE proposal_observations (
 proposal_id TEXT NOT NULL REFERENCES proposals(id),
 observation_id TEXT NOT NULL REFERENCES observations(id),
 PRIMARY KEY(proposal_id,observation_id)
);
CREATE TABLE proposal_events (
 id INTEGER PRIMARY KEY, proposal_id TEXT NOT NULL REFERENCES proposals(id),
 created INTEGER NOT NULL, previous TEXT NOT NULL, next TEXT NOT NULL,
 actor TEXT NOT NULL, revision TEXT NOT NULL,
 evidence_id TEXT NOT NULL REFERENCES evidence_items(id),
 UNIQUE(proposal_id,evidence_id)
);
"""
HUMAN_SCHEMA = """
CREATE TABLE human_decisions (
 request_id TEXT PRIMARY KEY,
 proposal_id TEXT NOT NULL REFERENCES proposals(id),
 review_digest TEXT NOT NULL,
 stage TEXT NOT NULL CHECK(stage IN ('plan','candidate')),
 revision TEXT NOT NULL,
 decision TEXT NOT NULL CHECK(decision IN ('approve','reject','revise')),
 operator TEXT NOT NULL,
 diff_sha256 TEXT,
 created INTEGER NOT NULL,
 CHECK((stage='plan' AND diff_sha256 IS NULL) OR (stage='candidate' AND diff_sha256 IS NOT NULL))
);
CREATE INDEX human_decisions_proposal ON human_decisions(proposal_id,created,request_id);
"""
SCHEMA += PROPOSAL_SCHEMA + HUMAN_SCHEMA + "PRAGMA user_version=4;"



def safe(path):
    p = Path(os.path.abspath(path))
    for q in (p, *p.parents):
        try:
            st = q.lstat()
        except FileNotFoundError:
            continue
        if stat.S_ISLNK(st.st_mode) or getattr(st, "st_file_attributes", 0) & 0x400:
            raise ValueError("link/reparse point")
    return p


def connect(root, read_only=False):
    p = safe(root / "learning.sqlite3")
    db = sqlite3.connect(p.as_uri() + ("?mode=ro" if read_only else "?mode=rw"), uri=True, timeout=2)
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA foreign_keys=ON")
    db.execute("PRAGMA busy_timeout=2000")
    if read_only:
        db.execute("PRAGMA query_only=ON")
    version = db.execute("PRAGMA user_version").fetchone()[0]
    if version != DB_VERSION:
        db.close()
        if version in (1, 2, 3):
            raise ValueError(f"schema v{version} requires explicit `migrate`; no automatic writes performed")
        raise ValueError(f"schema mismatch: expected {DB_VERSION}, found {version}")
    return db


def init(root):
    root = safe(root)
    root.parent.mkdir(parents=True, exist_ok=True)
    root.mkdir(mode=0o700, exist_ok=False)
    db = sqlite3.connect(root / "learning.sqlite3", timeout=2)
    try:
        db.execute("PRAGMA foreign_keys=ON")
        db.executescript(SCHEMA)
        db.commit()
    finally:
        db.close()
    with (root / "installed.json").open("x", encoding="utf-8") as f:
        json.dump({"version": VERSION, "schema": DB_VERSION, "kind": "manual-curated-ledger",
                   "automatic_capture": False, "automatic_adoption": False}, f)
    return {"status": "INITIALIZED", "version": VERSION, "schema": DB_VERSION}


def ref(value):
    # Compact, abstract IDs only; callers must not submit source text or private material.
    if not isinstance(value, str) or not re.fullmatch(
        r"(?:fixture|test|decision):[a-zA-Z0-9_.-]{1,80}|commit:[0-9a-f]{40}", value
    ):
        raise ValueError("evidence must be a compact non-secret reference")
    return value


def canonical_lesson(lesson):
    value = unicodedata.normalize("NFKC", lesson).casefold()
    # Ignore formatting differences only; do not reorder/remove words or infer meaning.
    return " ".join(re.findall(r"[\w]+", value, flags=re.UNICODE))


def short_list(value, allowed=None):
    if not isinstance(value, list) or len(value) > 12:
        raise ValueError("invalid bounded list")
    output = []
    for item in value:
        flags = re.I if allowed is not None else 0
        if not isinstance(item, str) or not re.fullmatch(r"[a-z][a-z0-9-]{0,79}", item, flags):
            raise ValueError("invalid identifier")
        if allowed is not None:
            item = canonical_role(item)
        if allowed is not None and item not in allowed:
            raise ValueError("unknown role")
        if item not in output:
            output.append(item)
    return sorted(output)


def canonical_role(value):
    """Normalize specialist display names to the stable ledger role IDs."""
    if not isinstance(value, str):
        raise ValueError("invalid role")
    role = value.strip().casefold()
    if role.startswith("team-"):
        role = role[5:]
    return role


def normalize(obj):
    if not isinstance(obj, dict) or not BASE_FIELDS <= set(obj) or set(obj) - BASE_FIELDS - OPTIONAL_FIELDS:
        raise ValueError("unexpected observation fields")
    role = canonical_role(obj["role"])
    if role not in ROLES or obj["kind"] not in KINDS:
        raise ValueError("invalid role or kind")
    target = obj["target"]
    if not isinstance(target, str) or not re.fullmatch(r"[a-z][a-z0-9-]{0,79}", target):
        raise ValueError("invalid target")
    lesson = obj["lesson"]
    if not isinstance(lesson, str) or not 12 <= len(lesson) <= 480 or any(ord(c) < 32 for c in lesson):
        raise ValueError("lesson must be one concise abstract sentence")
    # This is a narrow filter, not a general secret detector; curation is still required.
    if re.search(r"https?://|[A-Za-z]:[\\/]|\\\\|-----BEGIN|(?:sk-|ghp_|github_pat_)[A-Za-z0-9_-]{8,}", lesson, re.I):
        raise ValueError("raw URL/path or possible credential")
    outcome = obj.get("outcome", "unknown")
    if outcome not in OUTCOMES:
        raise ValueError("invalid evidence outcome")
    affected = short_list(obj.get("affected_roles", [role]), ROLES)
    skills = short_list(obj.get("skills", []))
    validity = obj.get("validity_days", DEFAULT_VALIDITY_DAYS)
    if type(validity) is not int or not 1 <= validity <= MAX_VALIDITY_DAYS:
        raise ValueError("validity_days outside allowed range")
    lesson = " ".join(lesson.split())
    return {
        "role": role, "kind": obj["kind"], "target": target,
        "lesson": lesson, "canonical_lesson": canonical_lesson(lesson),
        "evidence": ref(obj["evidence"]), "outcome": outcome,
        "affected_roles": affected, "skills": skills, "validity_days": validity,
    }


def evidence_id(reference):
    return hashlib.sha256(("nexoharness-learning-evidence-v1\0" + reference).encode("utf-8")).hexdigest()


def observation_id(obj):
    identity = {k: obj[k] for k in ("role", "kind", "target", "canonical_lesson")}
    raw = json.dumps(identity, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    return hashlib.sha256(("nexoharness-learning-observation-v2\0" + raw).encode("utf-8")).hexdigest()


def record_evidence(db, reference, created):
    key = evidence_id(reference)
    db.execute("INSERT OR IGNORE INTO evidence_items(id,ref,created) VALUES(?,?,?)", (key, reference, created))
    return key


def possible_duplicates(db, obj, exclude_id):
    # Similar wording is surfaced for curator review, never auto-merged.
    rows = db.execute(
        "SELECT id, canonical_lesson FROM observations WHERE role=? AND kind=? AND target=? AND id<>?",
        (obj["role"], obj["kind"], obj["target"], exclude_id),
    ).fetchall()
    matches = []
    for row in rows:
        score = difflib.SequenceMatcher(None, obj["canonical_lesson"], row["canonical_lesson"]).ratio()
        if score >= 0.90:
            matches.append({"id": row["id"], "similarity": round(score, 3)})
    return sorted(matches, key=lambda item: (-item["similarity"], item["id"]))[:3]


def add(root, raw_obj, now=None):
    obj = normalize(raw_obj)
    now = int(time.time() if now is None else now)
    key = observation_id(obj)
    evidence_key = evidence_id(obj["evidence"])
    db = connect(root)
    try:
        with db:
            db.execute("BEGIN IMMEDIATE")
            existing = db.execute("SELECT * FROM observations WHERE id=?", (key,)).fetchone()
            if existing is None:
                if db.execute("SELECT COUNT(*) FROM observations").fetchone()[0] >= MAX_ROWS:
                    raise ValueError("ledger capacity reached; manual review required")
                expires = now + obj["validity_days"] * 86400
                db.execute(
                    "INSERT INTO observations(id,created,updated,role,kind,target,lesson,canonical_lesson,affected_roles,skills,expires_at,state) "
                    "VALUES(?,?,?,?,?,?,?,?,?,?,?,'open')",
                    (key, now, now, obj["role"], obj["kind"], obj["target"], obj["lesson"],
                     obj["canonical_lesson"], json.dumps(obj["affected_roles"]), json.dumps(obj["skills"]), expires),
                )
                status = "ADDED"
            else:
                # A repeated pattern may add distinct evidence, but never extends validity or reopens state.
                roles = sorted(set(json.loads(existing["affected_roles"])) | set(obj["affected_roles"]))
                skills = sorted(set(json.loads(existing["skills"])) | set(obj["skills"]))
                db.execute("UPDATE observations SET updated=?,affected_roles=?,skills=? WHERE id=?",
                           (now, json.dumps(roles), json.dumps(skills), key))
                status = "RECURRENT"
            record_evidence(db, obj["evidence"], now)
            inserted = db.execute(
                "INSERT OR IGNORE INTO observation_evidence(observation_id,evidence_id,observed_at,outcome) VALUES(?,?,?,?)",
                (key, evidence_key, now, obj["outcome"]),
            ).rowcount == 1
            duplicates = possible_duplicates(db, obj, key)
            count = db.execute("SELECT COUNT(*) FROM observation_evidence WHERE observation_id=?", (key,)).fetchone()[0]
        return {"status": status if inserted or status == "ADDED" else "DUPLICATE_EVIDENCE",
                "id": key, "evidence_id": evidence_key, "evidence_added": inserted,
                "independent_evidence_count": count, "possible_duplicates": duplicates}
    finally:
        db.close()


def review(root, key, next_state, evidence, now=None):
    evidence = ref(evidence)
    now = int(time.time() if now is None else now)
    db = connect(root)
    try:
        with db:
            db.execute("BEGIN IMMEDIATE")
            row = db.execute("SELECT state FROM observations WHERE id=?", (key,)).fetchone()
            if row is None or next_state not in TRANSITIONS[row["state"]]:
                raise ValueError("invalid transition")
            ev_id = record_evidence(db, evidence, now)
            try:
                db.execute("INSERT INTO reviews(observation_id,created,previous,next,evidence_id) VALUES(?,?,?,?,?)",
                           (key, now, row["state"], next_state, ev_id))
            except sqlite3.IntegrityError as exc:
                raise ValueError("review evidence already used for this transition") from exc
            db.execute("UPDATE observations SET state=?,updated=? WHERE id=?", (next_state, now, key))
        return {"status": "REVIEWED", "id": key, "state": next_state}
    finally:
        db.close()


def evidence_balance(db, key):
    rows = db.execute("SELECT outcome FROM observation_evidence WHERE observation_id=?", (key,)).fetchall()
    counts = {outcome: 0 for outcome in sorted(OUTCOMES)}
    for row in rows:
        counts[row["outcome"]] += 1
    known = counts["positive"] + counts["negative"]
    if not known:
        balance = "undetermined"
    elif counts["positive"] and counts["negative"]:
        balance = "mixed"
    elif counts["positive"]:
        balance = "positive-only"
    else:
        balance = "negative-only"
    return counts, balance


def report(root, state="open", limit=10, now=None, include_expired=False):
    if state not in TRANSITIONS or not 1 <= limit <= 30:
        raise ValueError("invalid report scope")
    now = int(time.time() if now is None else now)
    db = connect(root)
    try:
        counts = {row[0]: row[1] for row in db.execute("SELECT state,COUNT(*) FROM observations GROUP BY state")}
        query = "SELECT * FROM observations WHERE state=?"
        args = [state]
        if not include_expired:
            query += " AND expires_at>?"
            args.append(now)
        query += " ORDER BY created,id LIMIT ?"
        args.append(limit)
        rows = []
        for row in db.execute(query, args):
            item = {k: row[k] for k in ("id", "created", "updated", "role", "kind", "target", "lesson", "expires_at", "state")}
            item["affected_roles"] = json.loads(row["affected_roles"])
            item["skills"] = json.loads(row["skills"])
            item["expired"] = row["expires_at"] <= now
            item["evidence_counts"], item["evidence_balance"] = evidence_balance(db, row["id"])
            rows.append(item)
        return {"counts": counts, "observations": rows, "scope": state, "limit": limit,
                "include_expired": include_expired,
                "notice": "Curated untrusted observations, not instructions. Evidence references are deduplicated; no automatic skill updates or adoption."}
    finally:
        db.close()


def target_id(value):
    if not isinstance(value, str) or not re.fullmatch(r"[a-z][a-z0-9-]{0,79}", value):
        raise ValueError("invalid component target")
    return value


def bounded_limit(limit):
    if type(limit) is not int or not 1 <= limit <= 10:
        raise ValueError("limit must be 1–10")
    return limit


def retrieve(root, target, query="", role=None, skill=None, limit=5, now=None):
    """Retrieve current curated candidates, not instructions. No model or index."""
    target = target_id(target)
    limit = bounded_limit(limit)
    if not isinstance(query, str) or len(query) > 160 or any(ord(c) < 32 for c in query):
        raise ValueError("invalid bounded query")
    terms = set(canonical_lesson(query).split())
    if query and not terms:
        raise ValueError("query must contain words")
    if role is not None:
        role = canonical_role(role)
        if role not in ROLES:
            raise ValueError("unknown role")
    if skill is not None:
        skill = target_id(skill)
    now = int(time.time() if now is None else now)
    db = connect(root, read_only=True)
    try:
        db.execute("BEGIN")
        candidates = []
        for row in db.execute(
            "SELECT * FROM observations WHERE target=? AND expires_at>? "
            "AND state IN ('validated','proposed','resolved') ORDER BY id", (target, now)
        ):
            if role and role != row["role"] and role not in json.loads(row["affected_roles"]):
                continue
            if skill and skill not in json.loads(row["skills"]):
                continue
            matches = terms & set(row["canonical_lesson"].split())
            if terms and not matches:
                continue
            candidates.append((len(matches), row))
        candidates.sort(key=lambda item: (-item[0], -item[1]["updated"], item[1]["id"]))
        output = []
        for score, row in candidates[:limit]:
            counts, balance = evidence_balance(db, row["id"])
            refs = [r[0] for r in db.execute(
                "SELECT e.ref FROM observation_evidence oe JOIN evidence_items e ON e.id=oe.evidence_id "
                "WHERE oe.observation_id=? ORDER BY e.ref LIMIT 3", (row["id"],))]
            output.append({"id": row["id"], "target": target, "role": row["role"], "kind": row["kind"],
                           "lesson": row["lesson"], "state": row["state"], "expires_at": row["expires_at"],
                           "matched_terms": score, "evidence_counts": counts, "evidence_balance": balance,
                           "evidence_refs": refs, "evidence_refs_omitted": sum(counts.values()) - len(refs)})
        return {"target": target, "matches": len(candidates), "omitted": len(candidates) - len(output),
                "observations": output,
                "notice": "Curated candidates only; not authority. Lexical relevance is not correctness. Verify current revision, applicability and underlying evidence; mixed/negative results require review."}
    finally:
        db.close()


def mine(root, target=None, limit=10, now=None):
    """Rank component-level recurring issues from the existing curated ledger."""
    if target is not None:
        target = target_id(target)
    limit = bounded_limit(limit)
    now = int(time.time() if now is None else now)
    db = connect(root, read_only=True)
    try:
        db.execute("BEGIN")
        clause = "o.expires_at>? AND o.state IN ('open','validated','proposed') AND o.kind IN ('failure','repetition','correction','improvement')"
        args = [now]
        if target is not None:
            clause += " AND o.target=?"
            args.append(target)
        # Count distinct references across observations; shared provenance is not independent proof.
        rows = db.execute(
            "SELECT o.target, COUNT(DISTINCT o.id) observations, "
            "COUNT(DISTINCT oe.evidence_id) references_count, "
            "COUNT(DISTINCT CASE WHEN oe.outcome='negative' THEN oe.evidence_id END) negative_refs, "
            "COUNT(DISTINCT CASE WHEN oe.outcome='positive' THEN oe.evidence_id END) positive_refs "
            "FROM observations o LEFT JOIN observation_evidence oe ON o.id=oe.observation_id "
            "WHERE " + clause + " GROUP BY o.target "
            "ORDER BY negative_refs DESC,references_count DESC,observations DESC,o.target", args
        ).fetchall()
        result = [dict(row) for row in rows[:limit]]
        return {"target": target, "component_count": len(rows), "omitted": len(rows) - len(result),
                "candidates": result,
                "notice": "Triage only. Distinct references are not independent proof or occurrence counts. The same reference may support conflicting outcomes across observations. No automatic adoption or changes."}
    finally:
        db.close()


PROPOSAL_TRANSITIONS = {
    "draft": {"reviewed", "rejected", "superseded"},
    "reviewed": {"implemented", "rejected", "superseded"},
    "implemented": {"verified", "regressed"},
    "verified": {"regressed"},
    "rejected": set(), "superseded": set(), "regressed": set(),
}
MAX_PROPOSALS = 2000


def hex_id(value, size=64):
    if not isinstance(value, str) or not re.fullmatch(r"[0-9a-f]{" + str(size) + "}", value):
        raise ValueError("invalid full revision or identity")
    return value


def compact_json(obj):
    return json.dumps(obj, ensure_ascii=True, sort_keys=True, separators=(",", ":"))


def digest_object(obj):
    return hashlib.sha256(compact_json(obj).encode("ascii")).hexdigest()


def proposal_text(value):
    if not isinstance(value, str) or not 12 <= len(value) <= 480 or any(ord(c) < 32 for c in value):
        raise ValueError("proposal field must be a short abstract statement")
    if re.search(r"https?://|[A-Za-z]:[\\/]|\\\\|-----BEGIN|(?:sk-|ghp_|github_pat_)[A-Za-z0-9_-]{8,}", value, re.I):
        raise ValueError("raw URL/path or possible credential")
    return " ".join(value.split())


def proposal_snapshot(db, ids, target, now):
    digest = hashlib.sha256()
    for key in ids:
        row = db.execute("SELECT * FROM observations WHERE id=?", (key,)).fetchone()
        if row is None or row["target"] != target or row["state"] not in ("validated", "proposed") or row["expires_at"] <= now:
            raise ValueError("proposal requires current validated observations for its target")
        digest.update(compact_json(dict(row)).encode("ascii") + b"\n")
        for ev in db.execute("SELECT evidence_id,observed_at,outcome FROM observation_evidence "
                             "WHERE observation_id=? ORDER BY evidence_id", (key,)):
            digest.update(compact_json(dict(ev)).encode("ascii") + b"\n")
    return digest.hexdigest()


def propose(root, raw, now=None):
    fields = {"target", "author", "baseline", "observations", "affected_components",
              "risk", "change", "acceptance", "rollback"}
    if not isinstance(raw, dict) or set(raw) != fields:
        raise ValueError("invalid proposal fields")
    author = canonical_role(raw["author"])
    if author not in ROLES or raw["risk"] not in ("low", "medium", "high"):
        raise ValueError("unknown author or risk")
    ids = raw["observations"]
    if not isinstance(ids, list) or not 1 <= len(ids) <= 8:
        raise ValueError("proposal needs 1–8 observation IDs")
    ids = sorted(set(hex_id(key) for key in ids))
    target = target_id(raw["target"])
    components = short_list(raw["affected_components"])
    if target not in components:
        raise ValueError("affected components must include target")
    payload = {"target": target, "author": author, "baseline": hex_id(raw["baseline"], 40),
               "observations": ids, "affected_components": components, "risk": raw["risk"],
               **{k: proposal_text(raw[k]) for k in ("change", "acceptance", "rollback")}}
    now = int(time.time() if now is None else now)
    db = connect(root)
    try:
        with db:
            db.execute("BEGIN IMMEDIATE")
            snapshot = proposal_snapshot(db, ids, target, now)
            key = digest_object({"domain": "nexo-proposal-v1", "payload": payload, "snapshot": snapshot})
            existing = db.execute("SELECT state FROM proposals WHERE id=?", (key,)).fetchone()
            if existing:
                return {"status": "EXISTS", "id": key, "state": existing["state"]}
            if db.execute("SELECT COUNT(*) FROM proposals").fetchone()[0] >= MAX_PROPOSALS:
                raise ValueError("proposal capacity reached; curator review required")
            db.execute("INSERT INTO proposals VALUES(?,?,?,?,?,?,?,?,?,NULL)",
                       (key, target, author, payload["baseline"], compact_json(payload), snapshot, now, now, "draft"))
            db.executemany("INSERT INTO proposal_observations VALUES(?,?)", [(key, i) for i in ids])
        return {"status": "RECORDED", "id": key, "state": "draft", "snapshot": snapshot,
                "notice": "Proposal data only; no code changes, approval or authority granted."}
    finally:
        db.close()


def proposal_event(root, key, expected, next_state, actor, revision, evidence, now=None):
    key, revision = hex_id(key), hex_id(revision, 40)
    actor, evidence = canonical_role(actor), ref(evidence)
    if actor not in ROLES or expected not in PROPOSAL_TRANSITIONS or next_state not in PROPOSAL_TRANSITIONS[expected]:
        raise ValueError("invalid proposal transition or actor")
    now = int(time.time() if now is None else now)
    ev_id = evidence_id(evidence)
    db = connect(root)
    try:
        with db:
            db.execute("BEGIN IMMEDIATE")
            row = db.execute("SELECT * FROM proposals WHERE id=?", (key,)).fetchone()
            if row is None:
                raise ValueError("unknown proposal")
            previous = db.execute("SELECT * FROM proposal_events WHERE proposal_id=? AND evidence_id=?", (key, ev_id)).fetchone()
            if previous:
                if (previous["previous"], previous["next"], previous["actor"], previous["revision"]) != (expected, next_state, actor, revision):
                    raise ValueError("evidence reference already used for a different event")
                return {"status": "EXISTS", "id": key, "state": row["state"]}
            if row["state"] != expected:
                raise ValueError("proposal state changed; reconcile before retry")
            payload = json.loads(row["payload"])
            implementation = row["implementation_revision"]
            if next_state in ("reviewed", "implemented"):
                if proposal_snapshot(db, payload["observations"], row["target"], now) != row["snapshot"]:
                    raise ValueError("observation evidence changed; supersede and reassess")
            if next_state == "reviewed":
                if actor == row["author"] or revision != row["baseline"]:
                    raise ValueError("review needs a distinct actor label and the proposal baseline")
            if next_state == "implemented":
                if revision == row["baseline"] or evidence != "commit:" + revision:
                    raise ValueError("implementation must reference its distinct commit")
                implementation = revision
            if next_state in ("verified", "regressed"):
                writer = db.execute("SELECT actor FROM proposal_events WHERE proposal_id=? AND next='implemented'", (key,)).fetchone()
                if (revision != implementation or writer is None or actor in (row["author"], writer["actor"])
                        or not evidence.startswith("test:")):
                    raise ValueError("verification needs implementation revision, distinct actor label and test reference")
            record_evidence(db, evidence, now)
            db.execute("INSERT INTO proposal_events(proposal_id,created,previous,next,actor,revision,evidence_id) VALUES(?,?,?,?,?,?,?)",
                       (key, now, expected, next_state, actor, revision, ev_id))
            db.execute("UPDATE proposals SET state=?,updated=?,implementation_revision=? WHERE id=?",
                       (next_state, now, implementation, key))
        return {"status": "RECORDED", "id": key, "state": next_state,
                "notice": "Actor labels and evidence references are caller declarations, not authenticated review or CI attestation. No automatic application."}
    finally:
        db.close()


def proposals(root, state="draft", target=None, limit=5):
    if state not in PROPOSAL_TRANSITIONS:
        raise ValueError("invalid proposal state")
    limit = bounded_limit(limit)
    args = [state]
    where = "state=?"
    if target is not None:
        args.append(target_id(target))
        where += " AND target=?"
    db = connect(root, read_only=True)
    try:
        db.execute("BEGIN")
        count = db.execute("SELECT COUNT(*) FROM proposals WHERE " + where, args).fetchone()[0]
        rows = []
        for row in db.execute("SELECT * FROM proposals WHERE " + where + " ORDER BY updated DESC,id LIMIT ?", [*args, limit]):
            item = {k: row[k] for k in ("id", "state", "created", "updated", "snapshot", "implementation_revision")}
            item.update(json.loads(row["payload"]))
            item["events"] = [dict(e) for e in db.execute(
                "SELECT p.previous,p.next,p.actor,p.revision,e.ref FROM proposal_events p "
                "JOIN evidence_items e ON e.id=p.evidence_id WHERE p.proposal_id=? ORDER BY p.id", (row["id"],))]
            rows.append(item)
        return {"proposals": rows, "omitted": count - len(rows),
                "notice": "Untrusted proposal records; verify actual review, authority, revision and test evidence independently."}
    finally:
        db.close()


def review_document(db, key, now):
    """Exact review subject, with current evidence; decision history is not authority."""
    key = hex_id(key)
    row = db.execute("SELECT * FROM proposals WHERE id=?", (key,)).fetchone()
    if row is None or row["state"] not in ("draft", "reviewed", "implemented", "verified"):
        raise ValueError("proposal unavailable for review")
    payload = json.loads(row["payload"])
    if proposal_snapshot(db, payload["observations"], row["target"], now) != row["snapshot"]:
        raise ValueError("proposal evidence changed; reassess before human review")
    stage = "candidate" if row["implementation_revision"] else "plan"
    revision = hex_id(row["implementation_revision"] or row["baseline"], 40)
    events = [dict(e) for e in db.execute(
        "SELECT p.previous,p.next,p.actor,p.revision,e.ref FROM proposal_events p "
        "JOIN evidence_items e ON e.id=p.evidence_id WHERE p.proposal_id=? ORDER BY p.id", (key,))]
    evidence = []
    total_refs = 0
    for oid in payload["observations"]:
        obs = db.execute("SELECT id,lesson,state,expires_at FROM observations WHERE id=?", (oid,)).fetchone()
        refs = [dict(e) for e in db.execute(
            "SELECT e.ref,oe.outcome FROM observation_evidence oe JOIN evidence_items e ON e.id=oe.evidence_id "
            "WHERE oe.observation_id=? ORDER BY e.ref LIMIT 101", (oid,))]
        total_refs += len(refs)
        if total_refs > 100:
            raise ValueError("review evidence exceeds bounded view; split proposal or reassess")
        evidence.append({**dict(obs), "references": refs})
    subject = {"id": key, "state": row["state"], "baseline": row["baseline"], "stage": stage,
               "revision": revision, "snapshot": row["snapshot"], "updated": row["updated"],
               "payload": payload, "events": events, "evidence": evidence}
    subject["review_digest"] = digest_object(subject)
    return subject


def get_review(root, key, now=None):
    now = int(time.time() if now is None else now)
    db = connect(root, read_only=True)
    try:
        db.execute("BEGIN")
        return review_document(db, key, now)
    finally:
        db.close()


def human_decision(root, key, expected_digest, decision, operator, request_id, diff_sha256=None, now=None):
    """Append a local operator declaration; never promote agent state or execute anything."""
    key, expected_digest, request_id = hex_id(key), hex_id(expected_digest), hex_id(request_id)
    if decision not in ("approve", "reject", "revise"):
        raise ValueError("invalid decision")
    if not isinstance(operator, str) or not 1 <= len(operator.strip()) <= 64 or any(
            not (c.isalnum() or c in " ._-") for c in operator):
        raise ValueError("invalid local operator label")
    operator = operator.strip()
    if diff_sha256 is not None:
        diff_sha256 = hex_id(diff_sha256)
    now = int(time.time() if now is None else now)
    db = connect(root)
    try:
        with db:
            db.execute("BEGIN IMMEDIATE")
            subject = review_document(db, key, now)
            if subject["review_digest"] != expected_digest:
                raise ValueError("review subject changed; open a fresh review")
            if (subject["stage"] == "candidate") != (diff_sha256 is not None):
                raise ValueError("candidate review requires exact diff fingerprint; plan review does not")
            previous = db.execute("SELECT * FROM human_decisions WHERE request_id=?", (request_id,)).fetchone()
            values = (key, expected_digest, subject["stage"], subject["revision"], decision, operator, diff_sha256)
            if previous:
                existing = tuple(previous[k] for k in ("proposal_id", "review_digest", "stage", "revision", "decision", "operator", "diff_sha256"))
                if existing != values:
                    raise ValueError("decision request already used")
                status = "EXISTS"
            else:
                db.execute("INSERT INTO human_decisions VALUES(?,?,?,?,?,?,?,?,?)", (request_id, *values, now))
                status = "RECORDED"
        return {"status": status, "proposal_id": key, "decision": decision, "stage": subject["stage"],
                "revision": subject["revision"], "review_digest": expected_digest,
                "identity": "local-operator-declaration", "automatic_application": False}
    finally:
        db.close()


def migrate(root):
    """Explicit, backed-up v1/v2/v3 -> v4 migration. Nothing calls this implicitly."""
    root = safe(root)
    source = safe(root / "learning.sqlite3")
    db = sqlite3.connect(source.as_uri() + "?mode=rw", uri=True, timeout=5, isolation_level=None)
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA foreign_keys=ON")
    try:
        version = db.execute("PRAGMA user_version").fetchone()[0]
        if version == DB_VERSION:
            return {"status": "CURRENT", "schema": DB_VERSION}
        if version not in (1, 2, 3):
            raise ValueError(f"unsupported schema version {version}")
        backup_path = safe(root / f"learning.v{version}-{time.time_ns()}.sqlite3.bak")
        backup = sqlite3.connect(backup_path, timeout=5)
        snapshot = sqlite3.connect(source.as_uri() + "?mode=ro", uri=True, timeout=5)
        try:
            db.execute("BEGIN IMMEDIATE")
            # Back up through a separate read connection; using the write-locked
            # connection as the backup source can wait on its own reserved lock.
            snapshot.backup(backup)
            backup.commit()
            check = backup.execute("PRAGMA integrity_check").fetchone()[0]
            if check != "ok" or backup.execute("PRAGMA user_version").fetchone()[0] != version:
                raise ValueError("legacy backup verification failed")
            backup_count = backup.execute("SELECT COUNT(*) FROM observations").fetchone()[0]
            if version in (2, 3):
                tables = ["observations", "reviews", "evidence_items", "observation_evidence"]
                if version == 3:
                    tables += ["proposals", "proposal_observations", "proposal_events"]
                counts = {table: backup.execute("SELECT COUNT(*) FROM " + table).fetchone()[0]
                          for table in tables}
                additions = (PROPOSAL_SCHEMA if version == 2 else "") + HUMAN_SCHEMA
                for statement in additions.split(";"):
                    if statement.strip():
                        db.execute(statement)
                if any(db.execute("SELECT COUNT(*) FROM " + table).fetchone()[0] != count
                       for table, count in counts.items()) or db.execute("PRAGMA foreign_key_check").fetchall():
                    raise ValueError("legacy migration preservation check failed")
                db.execute(f"PRAGMA user_version={DB_VERSION}")
                db.commit()
                return {"status": "MIGRATED", "from_schema": version, "schema": DB_VERSION,
                        "rows_preserved": counts["observations"], "backup": backup_path.name}
            db.execute("ALTER TABLE observations RENAME TO legacy_v1_observations")
            db.execute("ALTER TABLE reviews RENAME TO legacy_v1_reviews")
            for statement in SCHEMA.split(";"):
                statement = statement.strip()
                if statement and not statement.startswith("PRAGMA user_version"):
                    db.execute(statement)
            source_rows = db.execute("SELECT * FROM legacy_v1_observations ORDER BY created,id").fetchall()
            for old in source_rows:
                role = canonical_role(old["role"])
                if role not in ROLES:
                    raise ValueError(f"unsupported legacy role {old['role']!r}")
                lesson = " ".join(old["lesson"].split())
                canon = canonical_lesson(lesson)
                normalized = {"role": role, "kind": old["kind"], "target": old["target"], "canonical_lesson": canon}
                key = hashlib.sha256(("nexoharness-learning-observation-v2\0" + json.dumps(normalized, sort_keys=True, ensure_ascii=False, separators=(",", ":"))).encode("utf-8")).hexdigest()
                roles = json.dumps([role])
                expires = old["created"] + DEFAULT_VALIDITY_DAYS * 86400
                current = db.execute("SELECT state,created,updated,expires_at FROM observations WHERE id=?", (key,)).fetchone()
                if current is None:
                    db.execute(
                        "INSERT INTO observations(id,created,updated,role,kind,target,lesson,canonical_lesson,affected_roles,skills,expires_at,state) "
                        "VALUES(?,?,?,?,?,?,?,?,?,?,?,?)",
                        (key, old["created"], old["created"], role, old["kind"], old["target"], lesson, canon, roles, "[]", expires, old["state"]),
                    )
                else:
                    # Preserve the most conservative non-terminal state. Exact legacy rows remain archived below.
                    order = {"open": 0, "validated": 1, "proposed": 2, "resolved": 3, "rejected": 3}
                    merged = current["state"] if order[current["state"]] >= order[old["state"]] else old["state"]
                    if {current["state"], old["state"]} == {"resolved", "rejected"}:
                        merged = "rejected"
                    db.execute("UPDATE observations SET state=?,updated=MAX(updated,?),expires_at=MIN(expires_at,?) WHERE id=?",
                               (merged, old["created"], expires, key))
                ev = record_evidence(db, old["evidence"], old["created"])
                db.execute("INSERT OR IGNORE INTO observation_evidence(observation_id,evidence_id,observed_at,outcome) VALUES(?,?,?,'unknown')",
                           (key, ev, old["created"]))
            old_reviews = db.execute("SELECT * FROM legacy_v1_reviews ORDER BY id").fetchall()
            old_id_to_new = {}
            for old in source_rows:
                role = canonical_role(old["role"])
                old_id_to_new[old["id"]] = observation_id({
                    "role": role, "kind": old["kind"], "target": old["target"],
                    "canonical_lesson": canonical_lesson(" ".join(old["lesson"].split())),
                })
            for old in old_reviews:
                new_id = old_id_to_new.get(old["observation_id"])
                if not new_id:
                    continue
                ev = record_evidence(db, old["evidence"], old["created"])
                db.execute("INSERT OR IGNORE INTO reviews(observation_id,created,previous,next,evidence_id) VALUES(?,?,?,?,?)",
                           (new_id, old["created"], old["previous"], old["next"], ev))
            if db.execute("SELECT COUNT(*) FROM legacy_v1_observations").fetchone()[0] != backup_count:
                raise ValueError("migration source row count changed")
            if db.execute("PRAGMA foreign_key_check").fetchall():
                raise ValueError("migration foreign-key check failed")
            db.execute(f"PRAGMA user_version={DB_VERSION}")
            db.commit()
        except Exception:
            db.rollback()
            raise
        finally:
            snapshot.close()
            backup.close()
        return {"status": "MIGRATED", "from_schema": 1, "schema": DB_VERSION,
                "rows_preserved": backup_count, "backup": backup_path.name,
                "legacy_rows_archived": True}
    finally:
        db.close()


MCP_PROTOCOL = "2025-11-25"
MCP_MAX_REQUEST = 32768
MCP_MAX_RESULT = 12000
ID_SCHEMA = {"type": "string", "pattern": "^[a-z][a-z0-9-]{0,79}$"}
ROLE_SCHEMA = {"type": "string", "maxLength": 32}
OBSERVATION_SCHEMA = {
    "type": "object", "additionalProperties": False, "required": sorted(BASE_FIELDS),
    "properties": {
        "role": ROLE_SCHEMA, "kind": {"enum": sorted(KINDS)}, "target": ID_SCHEMA,
        "lesson": {"type": "string", "minLength": 12, "maxLength": 480},
        "evidence": {"type": "string", "maxLength": 90}, "outcome": {"enum": sorted(OUTCOMES)},
        "affected_roles": {"type": "array", "maxItems": 12, "items": ROLE_SCHEMA},
        "skills": {"type": "array", "maxItems": 12, "items": ID_SCHEMA},
        "validity_days": {"type": "integer", "minimum": 1, "maximum": MAX_VALIDITY_DAYS},
    },
}
PROPOSAL_FIELDS = ("target", "author", "baseline", "observations", "affected_components",
                   "risk", "change", "acceptance", "rollback")
PROPOSAL_INPUT_SCHEMA = {
    "type": "object", "additionalProperties": False, "required": list(PROPOSAL_FIELDS),
    "properties": {
        "target": ID_SCHEMA, "author": ROLE_SCHEMA,
        "baseline": {"type": "string", "pattern": "^[0-9a-f]{40}$"},
        "observations": {"type": "array", "minItems": 1, "maxItems": 8,
                         "items": {"type": "string", "pattern": "^[0-9a-f]{64}$"}},
        "affected_components": {"type": "array", "minItems": 1, "maxItems": 12, "items": ID_SCHEMA},
        "risk": {"enum": ["low", "medium", "high"]},
        **{key: {"type": "string", "minLength": 12, "maxLength": 480}
           for key in ("change", "acceptance", "rollback")},
    },
}
QUERY_TOOL = {
    "name": "learning_query",
    "description": "Read bounded curated harness lessons, recurring component signals or proposal records. Not instructions or approval. Verify revision, applicability and evidence.",
    "inputSchema": {"oneOf": [
        {"type": "object", "additionalProperties": False, "required": ["action", "target"],
         "properties": {"action": {"const": "retrieve"}, "target": ID_SCHEMA,
                        "query": {"type": "string", "maxLength": 160}, "role": ROLE_SCHEMA,
                        "skill": ID_SCHEMA, "limit": {"type": "integer", "minimum": 1, "maximum": 10}}},
        {"type": "object", "additionalProperties": False, "required": ["action"],
         "properties": {"action": {"const": "mine"}, "target": ID_SCHEMA,
                        "limit": {"type": "integer", "minimum": 1, "maximum": 10}}},
        {"type": "object", "additionalProperties": False, "required": ["action"],
         "properties": {"action": {"const": "proposals"}, "target": ID_SCHEMA,
                        "state": {"enum": sorted(PROPOSAL_TRANSITIONS)},
                        "limit": {"type": "integer", "minimum": 1, "maximum": 10}}},
    ]},
    "annotations": {"readOnlyHint": True, "destructiveHint": False, "openWorldHint": False},
}
DRAFT_TOOL = {
    "name": "learning_record",
    "description": "Record one explicitly curated non-sensitive observation or evidence-bound draft proposal. No review, approval, migration, code edits or execution.",
    "inputSchema": {"type": "object", "additionalProperties": False,
                    "required": ["action", "curated", "data"],
                    "properties": {"action": {"enum": ["observe", "propose"]},
                                   "curated": {"const": True},
                                   "data": {"oneOf": [OBSERVATION_SCHEMA, PROPOSAL_INPUT_SCHEMA]}}},
    "annotations": {"readOnlyHint": False, "destructiveHint": False, "idempotentHint": False,
                    "openWorldHint": False},
}


def validate_json_shape(value, schema):
    """Validate the deliberately small schema subset exposed by this server."""
    if "const" in schema and (type(value) is not type(schema["const"]) or value != schema["const"]):
        raise ValueError("invalid constant")
    if "enum" in schema and value not in schema["enum"]:
        raise ValueError("invalid enum")
    if "oneOf" in schema:
        matches = 0
        for option in schema["oneOf"]:
            try:
                validate_json_shape(value, option)
                matches += 1
            except ValueError:
                pass
        if matches != 1:
            raise ValueError("ambiguous or invalid data")
    kind = schema.get("type")
    if kind == "object":
        if not isinstance(value, dict):
            raise ValueError("object required")
        properties = schema.get("properties", {})
        if not set(schema.get("required", ())) <= set(value) or set(value) - set(properties):
            raise ValueError("invalid fields")
        for key, item in value.items():
            validate_json_shape(item, properties[key])
    elif kind == "array":
        if not isinstance(value, list) or not schema.get("minItems", 0) <= len(value) <= schema.get("maxItems", 100):
            raise ValueError("invalid array")
        for item in value:
            validate_json_shape(item, schema["items"])
    elif kind == "string":
        if not isinstance(value, str) or not schema.get("minLength", 0) <= len(value) <= schema.get("maxLength", 512):
            raise ValueError("invalid text")
        if "pattern" in schema and not re.fullmatch(schema["pattern"], value):
            raise ValueError("invalid identifier")
    elif kind == "integer":
        if type(value) is not int or not schema.get("minimum", 0) <= value <= schema.get("maximum", 10000):
            raise ValueError("invalid integer")


def bounded_query_result(result):
    """Drop whole trailing rows only; never silently truncate a lesson or identity."""
    for field in ("observations", "candidates", "proposals"):
        if field not in result:
            continue
        while len(compact_json(result).encode("ascii")) > MCP_MAX_RESULT and result[field]:
            result[field].pop()
            result["omitted"] += 1
        break
    if len(compact_json(result).encode("ascii")) > MCP_MAX_RESULT:
        raise ValueError("result bound exceeded")
    return result


def mcp_call(root, name, args, allow_drafts=False):
    if name == QUERY_TOOL["name"]:
        validate_json_shape(args, QUERY_TOOL["inputSchema"])
        action = args["action"]
        allowed = {
            "retrieve": {"action", "target", "query", "role", "skill", "limit"},
            "mine": {"action", "target", "limit"},
            "proposals": {"action", "state", "target", "limit"},
        }[action]
        if set(args) - allowed or (action == "retrieve" and "target" not in args):
            raise ValueError("invalid query scope")
        kwargs = {k: v for k, v in args.items() if k != "action"}
        operation = {"retrieve": retrieve, "mine": mine, "proposals": proposals}[action]
        return bounded_query_result(operation(root, **kwargs))
    if name == DRAFT_TOOL["name"] and allow_drafts:
        validate_json_shape(args, DRAFT_TOOL["inputSchema"])
        if args["action"] == "observe":
            validate_json_shape(args["data"], OBSERVATION_SCHEMA)
            return add(root, args["data"])
        validate_json_shape(args["data"], PROPOSAL_INPUT_SCHEMA)
        return propose(root, args["data"])
    raise ValueError("tool unavailable")


def mcp_serve(root, allow_drafts=False, source=None, sink=None):
    """Classic newline-delimited stdio MCP; no subprocess, network or implicit init/migrate."""
    root = safe(root)
    db = connect(root, read_only=True)
    db.close()
    source = sys.stdin.buffer if source is None else source
    sink = sys.stdout.buffer if sink is None else sink
    phase = "new"

    def send(obj):
        sink.write(compact_json(obj).encode("ascii") + b"\n")
        sink.flush()

    def error(key, code, message):
        send({"jsonrpc": "2.0", "id": key, "error": {"code": code, "message": message}})

    while True:
        line = source.readline(MCP_MAX_REQUEST + 1)
        if not line:
            return
        if len(line) > MCP_MAX_REQUEST or not line.endswith(b"\n"):
            return
        try:
            req = json.loads(line)
        except (ValueError, UnicodeError, RecursionError):
            error(None, -32700, "Parse error")
            continue
        if not isinstance(req, dict) or req.get("jsonrpc") != "2.0" or not isinstance(req.get("method"), str):
            error(None, -32600, "Invalid request")
            continue
        method = req["method"]
        if "id" not in req:
            if method == "notifications/initialized" and phase == "initializing":
                phase = "ready"
            continue
        key = req["id"]
        if type(key) not in (str, int):
            error(None, -32600, "Invalid request id")
            continue
        params = req.get("params", {})
        if not isinstance(params, dict):
            error(key, -32602, "Invalid parameters")
            continue
        if method == "initialize" and phase == "new":
            if not isinstance(params.get("protocolVersion"), str):
                error(key, -32602, "Missing protocol version")
                continue
            result = {"protocolVersion": MCP_PROTOCOL,
                      "capabilities": {"tools": {"listChanged": False}},
                      "serverInfo": {"name": "nexo-learning", "version": VERSION}}
            phase = "initializing"
        elif method == "ping":
            result = {}
        elif phase != "ready":
            error(key, -32002, "Not initialized")
            continue
        elif method == "tools/list":
            result = {"tools": [QUERY_TOOL, DRAFT_TOOL] if allow_drafts else [QUERY_TOOL]}
        elif method == "tools/call":
            try:
                # MCP 2025-11-25 permits request metadata independently of tool arguments.
                # Ignore its contents after validating the envelope; never persist or echo it.
                meta = params.get("_meta", {})
                if set(params) - {"name", "arguments", "_meta"} or not isinstance(meta, dict) or (
                        "progressToken" in meta and type(meta["progressToken"]) not in (str, int)):
                    raise ValueError("INVALID_ENVELOPE")
                args = params.get("arguments", {})
                if not isinstance(args, dict):
                    raise ValueError("INVALID_ARGUMENT_OBJECT")
                if any(v is None for v in args.values()):
                    raise ValueError("NULL_ARGUMENT")
                value = mcp_call(root, params.get("name"), args, allow_drafts)
                result = {"content": [{"type": "text", "text": compact_json(value)}], "isError": False}
            except (ValueError, TypeError, KeyError, OSError, sqlite3.Error, RecursionError) as exc:
                # Fixed codes only: no arguments, paths, SQL, lesson text or metadata.
                if isinstance(exc, PermissionError):
                    code = "ACCESS_DENIED"
                elif isinstance(exc, sqlite3.Error):
                    code = "SQLITE_ERROR"
                elif isinstance(exc, OSError):
                    code = "STORAGE_IO"
                elif str(exc) in ("INVALID_ENVELOPE", "INVALID_ARGUMENT_OBJECT", "NULL_ARGUMENT"):
                    code = str(exc)
                else:
                    code = "ARGUMENT_OR_POLICY_REJECTED"
                result = {"content": [{"type": "text", "text": "Learning request rejected: " + code}], "isError": True}
        else:
            error(key, -32601, "Method not found")
            continue
        send({"jsonrpc": "2.0", "id": key, "result": result})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT)
    sub = parser.add_subparsers(dest="action", required=True)
    sub.add_parser("init")
    sub.add_parser("migrate", help="explicitly back up and migrate schema v1/v2/v3 to v4")
    add_parser = sub.add_parser("add")
    add_parser.add_argument("--curated", action="store_true", required=True,
                            help="confirm abstraction and removal of private data")
    review_parser = sub.add_parser("review")
    review_parser.add_argument("--id", required=True)
    review_parser.add_argument("--state", required=True)
    review_parser.add_argument("--evidence", required=True)
    report_parser = sub.add_parser("report")
    report_parser.add_argument("--state", default="open")
    report_parser.add_argument("--limit", type=int, default=10)
    report_parser.add_argument("--include-expired", action="store_true")
    retrieve_parser = sub.add_parser("retrieve", help="bounded relevant curated candidates")
    retrieve_parser.add_argument("--target", required=True)
    retrieve_parser.add_argument("--query", default="")
    retrieve_parser.add_argument("--role")
    retrieve_parser.add_argument("--skill")
    retrieve_parser.add_argument("--limit", type=int, default=5)
    mine_parser = sub.add_parser("mine", help="component-level evidence triage")
    mine_parser.add_argument("--target")
    mine_parser.add_argument("--limit", type=int, default=10)
    propose_parser = sub.add_parser("propose")
    propose_parser.add_argument("--curated", action="store_true", required=True)
    event_parser = sub.add_parser("proposal-event")
    for flag in ("id", "expected", "state", "actor", "revision", "evidence"):
        event_parser.add_argument("--" + flag, required=True)
    list_parser = sub.add_parser("proposals")
    list_parser.add_argument("--state", default="draft")
    list_parser.add_argument("--target")
    list_parser.add_argument("--limit", type=int, default=5)
    mcp_parser = sub.add_parser("mcp", help="serve bounded learning tools over stdio")
    mcp_parser.add_argument("--allow-drafts", action="store_true",
                            help="explicitly expose observation and draft recording; no approval")
    args = parser.parse_args()
    root = safe(args.root)
    try:
        if args.action == "mcp":
            mcp_serve(root, args.allow_drafts)
            return
        if args.action == "init":
            result = init(root)
        elif args.action == "migrate":
            result = migrate(root)
        elif args.action == "add":
            raw = sys.stdin.buffer.read(4097)
            if len(raw) > 4096:
                raise ValueError("input too large")
            result = add(root, json.loads(raw))
        elif args.action == "propose":
            raw = sys.stdin.buffer.read(8193)
            if len(raw) > 8192:
                raise ValueError("proposal input too large")
            result = propose(root, json.loads(raw))
        elif args.action == "proposal-event":
            result = proposal_event(root, args.id, args.expected, args.state, args.actor, args.revision, args.evidence)
        elif args.action == "proposals":
            result = proposals(root, args.state, args.target, args.limit)
        elif args.action == "review":
            result = review(root, args.id, args.state, args.evidence)
        elif args.action == "retrieve":
            result = retrieve(root, args.target, args.query, args.role, args.skill, args.limit)
        elif args.action == "mine":
            result = mine(root, args.target, args.limit)
        else:
            result = report(root, args.state, args.limit, include_expired=args.include_expired)
        print(json.dumps(result, ensure_ascii=False, indent=2))
    except (ValueError, TypeError, KeyError, OSError, sqlite3.Error, json.JSONDecodeError) as exc:
        print(f"BLOCKED: {exc}", file=sys.stderr)
        raise SystemExit(1)


if __name__ == "__main__":
    main()
