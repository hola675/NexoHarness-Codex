import importlib.util
import io
import subprocess
import sys
import json
from pathlib import Path
import shutil
import sqlite3
import tempfile
import unittest

spec = importlib.util.spec_from_file_location("learning", Path(__file__).resolve().parents[1] / "tools/learning-ledger.py")
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

V1 = """
CREATE TABLE observations (
 id TEXT PRIMARY KEY, created INTEGER NOT NULL, role TEXT NOT NULL, kind TEXT NOT NULL,
 target TEXT NOT NULL, lesson TEXT NOT NULL, evidence TEXT NOT NULL,
 state TEXT NOT NULL DEFAULT 'open'
);
CREATE TABLE reviews (
 id INTEGER PRIMARY KEY, observation_id TEXT NOT NULL REFERENCES observations(id),
 created INTEGER NOT NULL, previous TEXT NOT NULL, next TEXT NOT NULL, evidence TEXT NOT NULL
);
PRAGMA user_version=1;
"""


class LearningTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name).resolve() / "learning"
        m.init(self.root)
        self.obj = {"role": "veritas", "kind": "failure", "target": "mcp-verification",
                    "lesson": "Interpret exit codes using the pinned native command contract.",
                    "evidence": "fixture:daemon-status"}

    def test_observation_identity_is_independent_from_evidence_and_recurrence_is_distinct(self):
        first = m.add(self.root, self.obj, now=1000)
        repeated = dict(self.obj, lesson="  INTERPRET exit codes using the pinned native command contract! ")
        same_evidence = m.add(self.root, repeated, now=2000)
        self.assertEqual(first["id"], same_evidence["id"])
        self.assertEqual(same_evidence["status"], "DUPLICATE_EVIDENCE")
        self.assertEqual(same_evidence["independent_evidence_count"], 1)
        second = m.add(self.root, dict(self.obj, evidence="test:daemon-regression", outcome="negative",
                                       affected_roles=["veritas", "forja"], skills=["focused-testing"]), now=3000)
        self.assertEqual(first["id"], second["id"])
        self.assertEqual(second["status"], "RECURRENT")
        self.assertEqual(second["independent_evidence_count"], 2)
        row = m.report(self.root, now=3000)["observations"][0]
        self.assertEqual(row["created"], 1000)
        self.assertEqual(row["expires_at"], 1000 + m.DEFAULT_VALIDITY_DAYS * 86400)
        self.assertEqual(row["affected_roles"], ["forja", "veritas"])
        self.assertEqual(row["skills"], ["focused-testing"])
        self.assertEqual(row["evidence_counts"], {"negative": 1, "positive": 0, "unknown": 1})
        self.assertEqual(row["evidence_balance"], "negative-only")

    def test_kronos_role_and_team_alias_are_normalized_and_persisted(self):
        obj = dict(self.obj, role="Team-Kronos", affected_roles=["TEAM-KRONOS", "Veritas"])
        added = m.add(self.root, obj, now=1000)
        self.assertEqual(added["status"], "ADDED")
        row = m.report(self.root, now=1000)["observations"][0]
        self.assertEqual(row["role"], "kronos")
        self.assertEqual(row["affected_roles"], ["kronos", "veritas"])

    def test_v1_migration_accepts_kronos_in_v2_role_constraint(self):
        self.make_v1()
        db = sqlite3.connect(self.root / "learning.sqlite3")
        db.execute("INSERT INTO observations VALUES(?,?,?,?,?,?,?,?)",
                   ("kronos-v1", 1000, "Team-Kronos", "decision", "seo-audit",
                    "Use documented evidence for this local SEO review.", "test:kronos", "validated"))
        db.execute("INSERT INTO observations VALUES(?,?,?,?,?,?,?,?)",
                   ("kronos-v1-alias", 1100, "kronos", "decision", "seo-audit",
                    "Use documented evidence for this local SEO review!", "test:kronos-alias", "proposed"))
        db.execute("INSERT INTO reviews(observation_id,created,previous,next,evidence) VALUES(?,?,?,?,?)",
                   ("kronos-v1", 1050, "open", "validated", "test:kronos-review"))
        db.commit()
        db.close()
        self.assertEqual(m.migrate(self.root)["status"], "MIGRATED")
        db = sqlite3.connect(self.root / "learning.sqlite3")
        try:
            self.assertEqual(db.execute("PRAGMA user_version").fetchone()[0], 4)
            self.assertEqual(db.execute("SELECT role FROM observations WHERE target='seo-audit'").fetchall(), [("kronos",)])
            self.assertEqual(db.execute("SELECT COUNT(*) FROM observations WHERE role='kronos' AND target='seo-audit'").fetchone()[0], 1)
            self.assertEqual(db.execute("SELECT role FROM legacy_v1_observations WHERE id='kronos-v1'").fetchone()[0], "Team-Kronos")
            self.assertEqual(db.execute("SELECT COUNT(*) FROM observation_evidence oe JOIN observations o ON o.id=oe.observation_id WHERE o.role='kronos' AND o.target='seo-audit'").fetchone()[0], 2)
            self.assertEqual(db.execute("SELECT COUNT(*) FROM reviews r JOIN observations o ON o.id=r.observation_id WHERE o.role='kronos' AND o.target='seo-audit'").fetchone()[0], 1)
            self.assertEqual(db.execute("SELECT COUNT(*) FROM legacy_v1_reviews WHERE observation_id='kronos-v1'").fetchone()[0], 1)
            db.execute("INSERT INTO observations(id,created,updated,role,kind,target,lesson,canonical_lesson,affected_roles,skills,expires_at) VALUES(?,?,?,?,?,?,?,?,?,?,?)",
                       ("new-kronos", 1001, 1001, "kronos", "decision", "seo-geo",
                        "Keep synthetic search examples explicitly labeled.", "keep synthetic search examples explicitly labeled", '["kronos"]', "[]", 9999999999))
            db.commit()
            self.assertEqual(db.execute("PRAGMA integrity_check").fetchone()[0], "ok")
            self.assertEqual(db.execute("PRAGMA foreign_key_check").fetchall(), [])
        finally:
            db.close()

    def test_evidence_outcomes_are_not_overwritten_by_duplicate_reference(self):
        m.add(self.root, dict(self.obj, outcome="positive"), now=1000)
        result = m.add(self.root, dict(self.obj, outcome="negative"), now=2000)
        self.assertEqual(result["status"], "DUPLICATE_EVIDENCE")
        row = m.report(self.root, now=2000)["observations"][0]
        self.assertEqual(row["evidence_counts"], {"negative": 0, "positive": 1, "unknown": 0})
        self.assertEqual(row["evidence_balance"], "positive-only")

    def test_conflicting_independent_outcomes_are_mixed(self):
        m.add(self.root, dict(self.obj, outcome="positive"), now=1000)
        m.add(self.root, dict(self.obj, evidence="test:second-run", outcome="negative"), now=2000)
        row = m.report(self.root, now=2000)["observations"][0]
        self.assertEqual(row["evidence_balance"], "mixed")
        self.assertEqual(row["evidence_counts"]["positive"], 1)
        self.assertEqual(row["evidence_counts"]["negative"], 1)

    def test_near_duplicate_is_surfaced_without_auto_merging(self):
        a = m.add(self.root, self.obj)
        b = m.add(self.root, dict(self.obj, lesson="Interpret exit codes according to the pinned native command contract.", evidence="test:near"))
        self.assertNotEqual(a["id"], b["id"])
        self.assertEqual(b["status"], "ADDED")
        self.assertEqual(len(b["possible_duplicates"]), 1)

    def test_transitions_are_evidence_backed_and_terminal(self):
        key = m.add(self.root, self.obj)["id"]
        with self.assertRaises(ValueError):
            m.review(self.root, key, "resolved", "test:skip")
        for state in ("validated", "proposed", "resolved"):
            m.review(self.root, key, state, "test:review-" + state)
        with self.assertRaises(ValueError):
            m.review(self.root, key, "open", "test:reopen")
        with self.assertRaises(ValueError):
            m.review(self.root, key, "resolved", "test:review-resolved")

    def test_expiry_is_visible_but_excluded_by_default_after_deadline(self):
        key = m.add(self.root, dict(self.obj, validity_days=1), now=1000)["id"]
        self.assertEqual(m.report(self.root, now=1000 + 86400)["observations"], [])
        expired = m.report(self.root, now=1000 + 86400, include_expired=True)["observations"][0]
        self.assertEqual(expired["id"], key)
        self.assertTrue(expired["expired"])

    def test_privacy_and_input_validation(self):
        for obj in (
            dict(self.obj, raw_prompt="private"),
            dict(self.obj, lesson="This contains C:\\Users\\example"),
            dict(self.obj, evidence="https://example.com"),
            dict(self.obj, lesson="first line\nsecond line"),
            dict(self.obj, skills=["Bad Skill"]),
            dict(self.obj, outcome="maybe"),
            dict(self.obj, validity_days=0),
        ):
            with self.assertRaises(ValueError):
                m.add(self.root, obj)
        self.assertEqual(m.report(self.root)["counts"], {})

    def test_exclusive_init_and_report_bound(self):
        with self.assertRaises(FileExistsError):
            m.init(self.root)
        with self.assertRaises(ValueError):
            m.report(self.root, limit=31)

    def test_retrieve_scope_state_expiry_and_role(self):
        a = m.add(self.root, dict(self.obj, skills=["focused-testing"], affected_roles=["forja"]), now=1000)["id"]
        m.review(self.root, a, "validated", "test:review-a", now=1001)
        m.add(self.root, dict(self.obj, target="installer"), now=1000)
        m.add(self.root, dict(self.obj, lesson="Another open exit code lesson.", evidence="test:open"), now=1000)
        old = m.add(self.root, dict(self.obj, lesson="Old exit code lesson expires today.", evidence="test:old", validity_days=1), now=0)["id"]
        m.review(self.root, old, "validated", "test:review-old", now=1)
        result = m.retrieve(self.root, "mcp-verification", "exit code", role="Team-Forja", skill="focused-testing", now=90000)
        self.assertEqual([x["id"] for x in result["observations"]], [a])
        self.assertEqual(result["observations"][0]["evidence_refs"], ["fixture:daemon-status"])
        self.assertEqual(m.retrieve(self.root, "installer", now=90000)["matches"], 0)
        self.assertEqual(m.retrieve(self.root, "mcp-verification", now=90000)["matches"], 1)
        self.assertEqual(m.retrieve(self.root, "mcp-verification", "unrelated", now=90000)["matches"], 0)

    def test_mine_deduplicates_shared_provenance_across_roles(self):
        m.add(self.root, dict(self.obj, outcome="negative"), now=1000)
        m.add(self.root, dict(self.obj, role="forja", outcome="positive"), now=1000)
        m.add(self.root, dict(self.obj, evidence="test:second", outcome="negative"), now=1000)
        other = m.add(self.root, dict(self.obj, target="installer", evidence="test:installer"), now=1000)["id"]
        m.review(self.root, other, "rejected", "test:reject", now=1001)
        m.add(self.root, dict(self.obj, target="expired", validity_days=1), now=0)
        rows = m.mine(self.root, now=90000)["candidates"]
        self.assertEqual(rows, [{"target": "mcp-verification", "observations": 2,
                                 "references_count": 2, "negative_refs": 2, "positive_refs": 1}])
        self.assertEqual(m.mine(self.root, target="installer", now=90000)["candidates"], [])

    def test_learning_query_actions_over_stdio(self):
        observation = m.add(self.root, dict(self.obj, outcome="negative",
                                           affected_roles=["forja"], skills=["focused-testing"]))["id"]
        m.review(self.root, observation, "validated", "test:validate-query")
        proposal_observation = m.add(self.root, dict(
            self.obj, target="installer", lesson="Keep installer previews reversible and bounded.",
            evidence="test:installer-observation"))["id"]
        m.review(self.root, proposal_observation, "validated", "test:validate-installer")
        proposal = m.propose(self.root, {
            "target": "installer", "author": "coordinator", "baseline": "a" * 40,
            "observations": [proposal_observation], "affected_components": ["installer"],
            "risk": "medium", "change": "Keep installer previews reversible and bounded.",
            "acceptance": "Verify the temporary preview preserves its source files.",
            "rollback": "Discard the temporary preview and retain the original files."})

        calls = [
            (3, {"action": "retrieve", "target": "mcp-verification", "query": "exit code",
                "role": "Team-Forja", "skill": "focused-testing", "limit": 5}),
            (4, {"action": "mine", "target": "mcp-verification", "limit": 5}),
            (5, {"action": "proposals", "state": "draft", "target": "installer", "limit": 5}),
            (6, {"action": "retrieve", "target": "missing-component"}),
            (7, {"action": "mine", "target": "missing-component"}),
            (8, {"action": "proposals", "state": "draft", "target": "missing-component"}),
        ]
        messages = [
            {"id": 1, "method": "initialize", "params": {"protocolVersion": m.MCP_PROTOCOL}},
            {"method": "notifications/initialized"},
            {"id": 2, "method": "tools/list"},
        ]
        messages.extend({"id": request_id, "method": "tools/call",
                         "params": {"name": "learning_query", "arguments": args}}
                        for request_id, args in calls)
        payload = b"".join((json.dumps({"jsonrpc": "2.0", **request}) + "\n").encode()
                           for request in messages)
        proc = subprocess.run([sys.executable, "-B", str(Path(m.__file__)), "--root", str(self.root), "mcp"],
                              input=payload, capture_output=True, timeout=15)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertEqual(proc.stderr, b"")
        replies = {value["id"]: value["result"] for value in map(json.loads, proc.stdout.splitlines())}
        self.assertEqual([tool["name"] for tool in replies[2]["tools"]], ["learning_query"])
        input_schema = replies[2]["tools"][0]["inputSchema"]
        variants = {option["properties"]["action"].get("const"): option
                    for option in input_schema["oneOf"]}
        self.assertEqual(variants["retrieve"]["required"], ["action", "target"])
        self.assertEqual(variants["mine"]["required"], ["action"])
        self.assertTrue(all(not replies[request_id]["isError"] for request_id, _ in calls))
        retrieve = json.loads(replies[3]["content"][0]["text"])
        self.assertEqual(retrieve["matches"], 1)
        self.assertEqual(retrieve["observations"][0]["id"], observation)
        self.assertEqual(retrieve["observations"][0]["evidence_balance"], "negative-only")
        mine = json.loads(replies[4]["content"][0]["text"])
        self.assertEqual(mine["candidates"][0]["target"], "mcp-verification")
        proposals = json.loads(replies[5]["content"][0]["text"])
        self.assertEqual(proposals["proposals"][0]["id"], proposal["id"])
        self.assertEqual(proposals["proposals"][0]["state"], "draft")
        self.assertEqual(json.loads(replies[6]["content"][0]["text"])["matches"], 0)
        self.assertEqual(json.loads(replies[7]["content"][0]["text"])["component_count"], 0)
        self.assertEqual(json.loads(replies[8]["content"][0]["text"])["proposals"], [])

    def test_read_only_queries_refuse_invalid_scope(self):
        for fn, kwargs in ((m.mine, {"limit": True}), (m.retrieve, {"target": "../secret"}),
                           (m.retrieve, {"target": "installer", "role": "unknown"})):
            with self.assertRaises(ValueError):
                fn(self.root, **kwargs)
        db = m.connect(self.root, read_only=True)
        try:
            with self.assertRaises(sqlite3.OperationalError):
                db.execute("DELETE FROM observations")
        finally:
            db.close()

    def proposal_fixture(self):
        obs = m.add(self.root, self.obj, now=1000)["id"]
        m.review(self.root, obs, "validated", "test:validate", now=1001)
        return {"target": self.obj["target"], "author": "coordinator", "baseline": "a" * 40,
                "observations": [obs], "affected_components": [self.obj["target"], "doctor"],
                "risk": "medium", "change": "Normalize the documented exit status interpretation.",
                "acceptance": "Preserve successful and failed exit status fixtures.",
                "rollback": "Revert the isolated change if regression is observed."}

    def test_proposal_lifecycle_and_idempotent_events(self):
        raw = self.proposal_fixture()
        key = m.propose(self.root, raw, now=1002)["id"]
        self.assertEqual(m.propose(self.root, raw, now=1003)["status"], "EXISTS")
        event = lambda expected, state, actor, rev, ev: m.proposal_event(self.root, key, expected, state, actor, rev, ev, now=1004)
        with self.assertRaises(ValueError):
            event("draft", "reviewed", "coordinator", "a" * 40, "test:self")
        event("draft", "reviewed", "veritas", "a" * 40, "test:review")
        event("reviewed", "implemented", "forja", "b" * 40, "commit:" + "b" * 40)
        with self.assertRaises(ValueError):
            event("implemented", "verified", "forja", "b" * 40, "test:self")
        with self.assertRaises(ValueError):
            event("implemented", "verified", "veritas", "c" * 40, "test:wrong-rev")
        event("implemented", "verified", "veritas", "b" * 40, "test:regression-check")
        self.assertEqual(event("implemented", "verified", "veritas", "b" * 40, "test:regression-check")["status"], "EXISTS")
        event("verified", "regressed", "bastion", "b" * 40, "test:later-regression")
        rows = m.proposals(self.root, state="regressed")["proposals"]
        self.assertEqual(len(rows[0]["events"]), 4)
        self.assertEqual(rows[0]["implementation_revision"], "b" * 40)

    def test_proposal_blocks_stale_or_unvalidated_evidence(self):
        raw = self.proposal_fixture()
        key = m.propose(self.root, raw, now=1002)["id"]
        m.add(self.root, dict(self.obj, evidence="test:new-negative", outcome="negative"), now=1003)
        with self.assertRaisesRegex(ValueError, "evidence changed"):
            m.proposal_event(self.root, key, "draft", "reviewed", "veritas", "a" * 40, "test:review", now=1004)
        m.proposal_event(self.root, key, "draft", "superseded", "coordinator", "a" * 40, "decision:supersede", now=1004)
        self.assertNotEqual(m.propose(self.root, raw, now=1005)["id"], key)
        with self.assertRaises(ValueError):
            m.propose(self.root, dict(raw, target="different"), now=1005)

    def test_v2_migration_preserves_existing_observations(self):
        key = m.add(self.root, self.obj)["id"]
        db = sqlite3.connect(self.root / "learning.sqlite3")
        db.executescript("DROP TABLE human_decisions; DROP TABLE proposal_events; DROP TABLE proposal_observations; DROP TABLE proposals; PRAGMA user_version=2;")
        db.close()
        with self.assertRaisesRegex(ValueError, "explicit `migrate`"):
            m.mine(self.root)
        result = m.migrate(self.root)
        self.assertEqual(result["from_schema"], 2)
        self.assertEqual(result["schema"], 4)
        self.assertEqual(m.report(self.root)["observations"][0]["id"], key)
        self.assertEqual(m.proposals(self.root)["proposals"], [])
        backup = sqlite3.connect(self.root / result["backup"])
        try:
            self.assertEqual(backup.execute("PRAGMA user_version").fetchone()[0], 2)
            self.assertEqual(backup.execute("PRAGMA integrity_check").fetchone()[0], "ok")
        finally:
            backup.close()

    def test_mcp_stdio_query_and_default_write_denial(self):
        m.add(self.root, self.obj)
        script = Path(m.__file__)
        messages = [
            {"id": 1, "method": "initialize", "params": {"protocolVersion": m.MCP_PROTOCOL}},
            {"method": "notifications/initialized"},
            {"id": 2, "method": "tools/list"},
            {"id": 3, "method": "tools/call", "params": {"name": "learning_query", "arguments": {"action": "mine"}}},
            {"id": 4, "method": "tools/call", "params": {"name": "learning_record", "arguments": {
                "action": "observe", "curated": True, "data": dict(self.obj, evidence="test:blocked")}}},
            {"id": 5, "method": "tools/call", "params": {"name": "learning_query", "arguments": {"action": "mine", "limit": True}}},
            {"id": 6, "method": "tools/call", "params": {"name": "learning_query", "arguments": {"action": "mine"}, "_meta": {"progressToken": "fixture", "opaque": "DO_NOT_ECHO"}}},
            {"id": 7, "method": "tools/call", "params": {"name": "learning_query", "arguments": {"action": "mine", "limit": None}}},
            {"id": 8, "method": "tools/call", "params": {"name": "learning_query", "arguments": {"action": "mine"}, "_meta": "DO_NOT_ECHO"}},
            {"id": 9, "method": "tools/call", "params": {"name": "learning_record", "arguments": {"action": "observe", "curated": True, "data": dict(self.obj, evidence="test:blocked")}, "_meta": {"progressToken": 1}}},
            {"id": 10, "method": "tools/call", "params": {"name": "learning_query", "arguments": {"action": "mine"}, "task": {}}},
            {"id": 11, "method": "tools/call", "params": {"name": "learning_query", "arguments": {"action": "mine", "unknown": "DO_NOT_ECHO"}}},
        ]
        payload = b"".join((json.dumps({"jsonrpc": "2.0", **q}) + "\n").encode() for q in messages)
        proc = subprocess.run([sys.executable, "-B", str(script), "--root", str(self.root), "mcp"],
                              input=payload, capture_output=True, timeout=15)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertEqual(proc.stderr, b"")
        replies = {v["id"]: v["result"] for v in map(json.loads, proc.stdout.splitlines())}
        self.assertEqual(replies[1]["protocolVersion"], m.MCP_PROTOCOL)
        self.assertEqual([t["name"] for t in replies[2]["tools"]], ["learning_query"])
        self.assertFalse(replies[3]["isError"])
        self.assertEqual(json.loads(replies[3]["content"][0]["text"])["component_count"], 1)
        self.assertTrue(replies[4]["isError"])
        self.assertTrue(replies[5]["isError"])
        self.assertEqual(replies[6], replies[3])
        for key, code in ((7, "NULL_ARGUMENT"), (8, "INVALID_ENVELOPE"),
                          (9, "ARGUMENT_OR_POLICY_REJECTED"), (10, "INVALID_ENVELOPE"),
                          (11, "ARGUMENT_OR_POLICY_REJECTED")):
            self.assertTrue(replies[key]["isError"])
            self.assertEqual(replies[key]["content"][0]["text"], "Learning request rejected: " + code)
        self.assertNotIn(b"DO_NOT_ECHO", proc.stdout)
        self.assertEqual(m.mine(self.root)["candidates"][0]["references_count"], 1)

    def test_mcp_draft_opt_in_and_no_review_or_migration(self):
        raw = self.proposal_fixture()
        # Fixture timestamp is historical, so create a current observation for the live MCP clock.
        obs = m.add(self.root, dict(self.obj, target="installer"))["id"]
        m.review(self.root, obs, "validated", "test:installer-review")
        raw = dict(raw, target="installer", affected_components=["installer"], observations=[obs])
        args = {"action": "propose", "curated": True, "data": raw}
        with self.assertRaises(ValueError):
            m.mcp_call(self.root, "learning_record", args)
        result = m.mcp_call(self.root, "learning_record", args, True)
        self.assertEqual(result["state"], "draft")
        self.assertEqual(m.mcp_call(self.root, "learning_record", args, True)["status"], "EXISTS")
        for invalid in (dict(args, curated=False), dict(args, action="approve"), dict(args, action="migrate")):
            with self.assertRaises(ValueError):
                m.mcp_call(self.root, "learning_record", invalid, True)
        query = m.mcp_call(self.root, "learning_query", {"action": "proposals", "target": "installer"})
        self.assertEqual(query["proposals"][0]["state"], "draft")
        with self.assertRaises(ValueError):
            m.mcp_call(self.root, "learning_query", {"action": "mine", "query": "ignored"})
        record = {"action": "observe", "curated": True, "data": dict(self.obj, target="doctor")}
        self.assertEqual(m.mcp_call(self.root, "learning_record", record, True)["status"], "ADDED")
        self.assertEqual(m.mcp_call(self.root, "learning_record", record, True)["status"], "DUPLICATE_EVIDENCE")

        cli_record = {"action": "observe", "curated": True,
                      "data": dict(self.obj, target="cli-opt-in", evidence="test:cli-opt-in")}
        cli_messages = [
            {"id": 1, "method": "initialize", "params": {"protocolVersion": m.MCP_PROTOCOL}},
            {"method": "notifications/initialized"},
            {"id": 2, "method": "tools/list"},
            {"id": 3, "method": "tools/call", "params": {"name": "learning_record", "arguments": cli_record}},
        ]
        cli_payload = b"".join((json.dumps({"jsonrpc": "2.0", **item}) + "\n").encode()
                               for item in cli_messages)
        proc = subprocess.run([sys.executable, "-B", str(Path(m.__file__)), "--root", str(self.root),
                               "mcp", "--allow-drafts"], input=cli_payload,
                              capture_output=True, timeout=15)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertEqual(proc.stderr, b"")
        cli_replies = {value["id"]: value["result"] for value in map(json.loads, proc.stdout.splitlines())}
        self.assertEqual([tool["name"] for tool in cli_replies[2]["tools"]],
                         ["learning_query", "learning_record"])
        self.assertFalse(cli_replies[3]["isError"])
        self.assertEqual(json.loads(cli_replies[3]["content"][0]["text"])["status"], "ADDED")
        self.assertIn("cli-opt-in", [row["target"] for row in m.report(self.root, now=10000)["observations"]])

    def test_mcp_bounds_and_requires_existing_schema(self):
        result = {"observations": [{"lesson": "漢" * 480}] * 10, "omitted": 0}
        view = m.bounded_query_result(result)
        self.assertLessEqual(len(m.compact_json(view).encode("ascii")), m.MCP_MAX_RESULT)
        self.assertEqual(len(view["observations"]) + view["omitted"], 10)
        for row in view["observations"]:
            self.assertEqual(row["lesson"], "漢" * 480)
        self.make_v1()
        with self.assertRaisesRegex(ValueError, "explicit"):
            m.mcp_serve(self.root, source=io.BytesIO(), sink=io.BytesIO())
        db = sqlite3.connect(self.root / "learning.sqlite3")
        try:
            self.assertEqual(db.execute("PRAGMA user_version").fetchone()[0], 1)
        finally:
            db.close()

    def test_human_decision_is_separate_revision_bound_and_idempotent(self):
        raw = self.proposal_fixture()
        key = m.propose(self.root, raw, now=1002)["id"]
        subject = m.get_review(self.root, key, now=1003)
        self.assertEqual(subject["stage"], "plan")
        args = (self.root, key, subject["review_digest"], "approve", "Local operator", "d"*64)
        self.assertEqual(m.human_decision(*args, now=1004)["status"], "RECORDED")
        self.assertEqual(m.human_decision(*args, now=1004)["status"], "EXISTS")
        self.assertEqual(m.proposals(self.root)["proposals"][0]["state"], "draft")
        with self.assertRaises(ValueError):
            m.human_decision(*args, diff_sha256="e"*64, now=1004)
        m.proposal_event(self.root, key, "draft", "reviewed", "veritas", "a"*40, "test:review", now=1005)
        with self.assertRaisesRegex(ValueError, "subject changed"):
            m.human_decision(*args, now=1006)
        m.proposal_event(self.root, key, "reviewed", "implemented", "forja", "b"*40, "commit:"+"b"*40, now=1006)
        candidate = m.get_review(self.root, key, now=1007)
        self.assertEqual(candidate["revision"], "b"*40)
        args = (self.root, key, candidate["review_digest"], "revise", "Local operator", "f"*64)
        with self.assertRaises(ValueError):
            m.human_decision(*args, now=1007)
        self.assertEqual(m.human_decision(*args, diff_sha256="c"*64, now=1007)["stage"], "candidate")
        self.assertEqual(m.proposals(self.root, state="implemented")["proposals"][0]["state"], "implemented")
        with self.assertRaises(ValueError):
            m.mcp_call(self.root, "learning_record", {"action": "approve", "curated": True, "data": raw}, True)

    def test_human_review_refuses_changed_evidence(self):
        key = m.propose(self.root, self.proposal_fixture(), now=1002)["id"]
        subject = m.get_review(self.root, key, now=1003)
        m.add(self.root, dict(self.obj, evidence="test:later"), now=1004)
        with self.assertRaisesRegex(ValueError, "evidence changed"):
            m.human_decision(self.root, key, subject["review_digest"], "approve", "Operator", "a"*64, now=1005)

    def test_v3_migration_preserves_proposals(self):
        key = m.propose(self.root, self.proposal_fixture(), now=1002)["id"]
        db = sqlite3.connect(self.root / "learning.sqlite3")
        try:
            db.executescript("DROP TABLE human_decisions; PRAGMA user_version=3;")
        finally:
            db.close()
        result = m.migrate(self.root)
        self.assertEqual(result["from_schema"], 3)
        self.assertEqual(result["schema"], 4)
        self.assertEqual(m.proposals(self.root)["proposals"][0]["id"], key)
        db = sqlite3.connect(self.root / result["backup"])
        try:
            self.assertEqual(db.execute("PRAGMA user_version").fetchone()[0], 3)
            self.assertEqual(db.execute("PRAGMA integrity_check").fetchone()[0], "ok")
        finally:
            db.close()

    def make_v1(self):
        shutil.rmtree(self.root)
        self.root.mkdir(mode=0o700)
        db = sqlite3.connect(self.root / "learning.sqlite3")
        db.executescript(V1)
        one = ("old-a", 1000, "veritas", "failure", "mcp-verification", self.obj["lesson"], "fixture:daemon-status", "validated")
        two = ("old-b", 2000, "veritas", "failure", "mcp-verification", "  " + self.obj["lesson"].upper() + " ", "test:daemon-second", "proposed")
        db.execute("INSERT INTO observations VALUES(?,?,?,?,?,?,?,?)", one)
        db.execute("INSERT INTO observations VALUES(?,?,?,?,?,?,?,?)", two)
        db.execute("INSERT INTO reviews(observation_id,created,previous,next,evidence) VALUES(?,?,?,?,?)",
                   ("old-a", 1500, "open", "validated", "test:review"))
        db.commit()
        db.close()

    def test_v1_requires_explicit_migration(self):
        self.make_v1()
        with self.assertRaisesRegex(ValueError, "explicit `migrate`"):
            m.report(self.root)
        db = sqlite3.connect(self.root / "learning.sqlite3")
        try:
            version = db.execute("PRAGMA user_version").fetchone()[0]
        finally:
            db.close()
        self.assertEqual(version, 1)

    def test_v1_migration_is_backed_up_transactional_and_preserves_history(self):
        self.make_v1()
        result = m.migrate(self.root)
        self.assertEqual(result["status"], "MIGRATED")
        self.assertTrue((self.root / result["backup"]).is_file())
        backup = sqlite3.connect(self.root / result["backup"])
        self.assertEqual(backup.execute("PRAGMA integrity_check").fetchone()[0], "ok")
        self.assertEqual(backup.execute("PRAGMA user_version").fetchone()[0], 1)
        self.assertEqual(backup.execute("SELECT COUNT(*) FROM observations").fetchone()[0], 2)
        backup.close()
        db = sqlite3.connect(self.root / "learning.sqlite3")
        self.assertEqual(db.execute("PRAGMA user_version").fetchone()[0], 4)
        self.assertEqual(db.execute("SELECT COUNT(*) FROM legacy_v1_observations").fetchone()[0], 2)
        self.assertEqual(db.execute("SELECT COUNT(*) FROM observations").fetchone()[0], 1)
        self.assertEqual(db.execute("SELECT COUNT(*) FROM observation_evidence").fetchone()[0], 2)
        self.assertEqual(db.execute("SELECT COUNT(*) FROM reviews").fetchone()[0], 1)
        self.assertEqual(db.execute("PRAGMA foreign_key_check").fetchall(), [])
        db.close()
        row = m.report(self.root, state="proposed", include_expired=True)["observations"][0]
        self.assertEqual(row["evidence_counts"]["unknown"], 2)
        self.assertEqual(row["evidence_balance"], "undetermined")
        self.assertEqual(m.migrate(self.root)["status"], "CURRENT")


if __name__ == "__main__":
    unittest.main()
