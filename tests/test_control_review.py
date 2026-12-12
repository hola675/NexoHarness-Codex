"""End-to-end review-session checks over isolated Git and SQLite fixtures."""
import http.client
import importlib.util
import sqlite3
import socket
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path
from urllib.parse import urlencode
import unittest


ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("control_review", ROOT / "tools/control-review.py")
review = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(review)


class ControlReviewIntegrationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.temp_root = Path(self.temp.name).resolve()
        self.source = self.temp_root / "source"
        self.source.mkdir()
        self.git("init", "--quiet")
        self.git("config", "user.name", "Synthetic Reviewer Test")
        self.git("config", "user.email", "review-test@example.invalid")
        (self.source / "fixture.txt").write_text("baseline\n", encoding="utf-8")
        self.git("add", "fixture.txt")
        self.git("commit", "--quiet", "-m", "synthetic baseline")
        self.baseline = self.git("rev-parse", "HEAD")
        self.ledger_root = self.temp_root / "ledger"
        review.ledger.init(self.ledger_root)
        observation = review.ledger.add(self.ledger_root, {
            "role": "veritas", "kind": "failure", "target": "review-fixture",
            "lesson": "Keep human decisions bound to the reviewed revision.",
            "evidence": "fixture:review-session"})["id"]
        review.ledger.review(self.ledger_root, observation, "validated", "fixture:verified")
        self.proposal = review.ledger.propose(self.ledger_root, {
            "target": "review-fixture", "author": "coordinator", "baseline": self.baseline,
            "observations": [observation],
            "affected_components": ["review-fixture", "control-review"],
            "risk": "low", "change": "Bind the explicit review decision to its current evidence.",
            "acceptance": "Changed evidence prevents stale approval and leaves no decision row.",
            "rollback": "Restore the temporary fixture revision and rerun its focused check."})["id"]

    def git(self, *args):
        result = subprocess.run(["git", "-C", str(self.source), *args], check=True,
                                capture_output=True, text=True, timeout=15)
        return result.stdout.strip()

    def advance_to_candidate(self):
        review.ledger.proposal_event(self.ledger_root, self.proposal, "draft", "reviewed",
                                     "veritas", self.baseline, "fixture:reviewed")
        (self.source / "fixture.txt").write_text("candidate\n", encoding="utf-8")
        self.git("add", "fixture.txt")
        self.git("commit", "--quiet", "-m", "synthetic candidate")
        candidate = self.git("rev-parse", "HEAD")
        review.ledger.proposal_event(self.ledger_root, self.proposal, "reviewed", "implemented",
                                     "forja", candidate, "commit:" + candidate)
        return candidate

    def decision_count(self):
        uri = (self.ledger_root / "learning.sqlite3").as_uri() + "?mode=ro"
        db = sqlite3.connect(uri, uri=True, timeout=2)
        try:
            return db.execute("SELECT COUNT(*) FROM human_decisions").fetchone()[0]
        finally:
            db.close()

    def post(self, server, decision="approve", *, origin="expected", host=None,
             duplicate_origin=None, duplicate_host=None, confirm="yes"):
        thread = threading.Thread(target=server.handle_request)
        thread.start()
        connection = http.client.HTTPConnection("127.0.0.1", server.server_port, timeout=5)
        try:
            fields = {"operator": "Synthetic operator", "decision": decision}
            if confirm is not None:
                fields["confirm"] = confirm
            body = urlencode(fields).encode("ascii")
            connection.putrequest("POST", server.review_path, skip_host=True, skip_accept_encoding=True)
            if host != "missing":
                connection.putheader("Host", server.host if host is None else host)
            if duplicate_host is not None:
                connection.putheader("Host", duplicate_host)
            connection.putheader("Content-Type", "application/x-www-form-urlencoded")
            connection.putheader("Content-Length", str(len(body)))
            if origin != "missing":
                connection.putheader("Origin", "http://" + server.host if origin == "expected" else origin)
            if duplicate_origin is not None:
                connection.putheader("Origin", duplicate_origin)
            connection.endheaders(body)
            response = connection.getresponse()
            body = response.read().decode("utf-8")
            return response.status, body
        finally:
            connection.close()
            thread.join(5)
            self.assertFalse(thread.is_alive(), "review request handler did not close")

    def get(self, server):
        thread = threading.Thread(target=server.handle_request)
        thread.start()
        connection = http.client.HTTPConnection("127.0.0.1", server.server_port, timeout=5)
        try:
            connection.request("GET", server.review_path)
            response = connection.getresponse()
            body = response.read().decode("utf-8")
            return response.status, body, dict(response.getheaders())
        finally:
            connection.close()
            thread.join(5)
            self.assertFalse(thread.is_alive(), "review request handler did not close")

    def test_candidate_decision_is_bound_persisted_once_and_does_not_apply_code(self):
        candidate = self.advance_to_candidate()
        with review.make_server(self.source, self.ledger_root, self.proposal) as server:
            view = server.view
            self.assertEqual(view["subject"]["stage"], "candidate")
            self.assertFalse(view["approval_blocked"])
            self.assertEqual(view["subject"]["revision"], candidate)
            status, _, headers = self.get(server)
            self.assertEqual(status, 200)
            self.assertEqual(headers.get("Referrer-Policy"), "same-origin")
            self.assertEqual(headers.get("Content-Security-Policy"),
                             "default-src 'none'; style-src 'unsafe-inline'; form-action 'self'; frame-ancestors 'none'; base-uri 'none'")
            self.assertIn(view["diff_sha256"], review.review_html(view, server.review_path))

            status, body = self.post(server)
            self.assertEqual(status, 200, body)
            self.assertIn("No se aplicó ningún cambio", body)
            self.assertEqual(server.outcome["status"], "RECORDED")
            self.assertEqual(server.outcome["identity"], "local-operator-declaration")
            self.assertFalse(server.outcome["automatic_application"])
            self.assertEqual(self.decision_count(), 1)

            self.assertEqual(self.post(server)[0], 409)
            self.assertEqual(self.get(server)[0], 409)
            self.assertEqual(self.decision_count(), 1)
            self.assertEqual(self.git("rev-parse", "HEAD"), candidate)
        self.assertEqual(review.ledger.proposals(self.ledger_root, state="implemented")["proposals"][0]["state"], "implemented")

    def test_candidate_rejection_is_recorded_without_applying_or_changing_git(self):
        candidate = self.advance_to_candidate()
        with review.make_server(self.source, self.ledger_root, self.proposal) as server:
            self.assertEqual(server.view["subject"]["stage"], "candidate")
            self.assertEqual(self.get(server)[0], 200)
            status, body = self.post(server, decision="reject")
            self.assertEqual(status, 200, body)
            self.assertEqual(server.outcome["status"], "RECORDED")
            self.assertEqual(server.outcome["automatic_application"], False)
            self.assertEqual(self.decision_count(), 1)
            uri = (self.ledger_root / "learning.sqlite3").as_uri() + "?mode=ro"
            db = sqlite3.connect(uri, uri=True, timeout=2)
            try:
                self.assertEqual(db.execute("SELECT stage,decision FROM human_decisions").fetchone(),
                                 ("candidate", "reject"))
            finally:
                db.close()
            self.assertEqual(self.post(server)[0], 409)
            self.assertEqual(self.git("rev-parse", "HEAD"), candidate)

    def test_review_request_decision_and_invalid_form_security_boundaries(self):
        with review.make_server(self.source, self.ledger_root, self.proposal) as server:
            status, _, headers = self.get(server)
            self.assertEqual(status, 200)
            self.assertEqual(headers.get("Referrer-Policy"), "same-origin")
            cases = [
                ({"origin": "missing"}, 403),
                ({"origin": "null"}, 403),
                ({"origin": "https://attacker.invalid"}, 403),
                ({"origin": "expected", "duplicate_origin": "http://attacker.invalid"}, 403),
                ({"origin": "expected", "host": "missing"}, 403),
                ({"origin": "expected", "host": "attacker.invalid"}, 403),
                ({"origin": "expected", "duplicate_host": "127.0.0.1"}, 403),
                ({"origin": "expected", "confirm": None}, 409),
                ({"origin": "expected", "confirm": "no"}, 409),
            ]
            for options, expected_status in cases:
                with self.subTest(options=options):
                    try:
                        status, _ = self.post(server, **options)
                    except (ConnectionAbortedError, ConnectionResetError, http.client.RemoteDisconnected):
                        # Some HTTP parsers reject a missing Host before the application handler
                        # can emit its 403 response. A closed connection is still a safe rejection.
                        self.assertEqual(options, {"origin": "expected", "host": "missing"})
                    else:
                        self.assertEqual(status, expected_status)
                    self.assertIsNone(server.outcome)
                    self.assertEqual(self.decision_count(), 0)
            status, body = self.post(server, decision="revise")
            self.assertEqual(status, 200, body)
            self.assertEqual(server.outcome["status"], "RECORDED")
            self.assertEqual(self.decision_count(), 1)
            self.assertEqual(self.git("rev-parse", "HEAD"), self.baseline)

    def test_cli_server_exits_and_closes_listener_after_review_decision(self):
        output_path = self.temp_root / "review-server-output.txt"
        with output_path.open("w", encoding="utf-8") as output:
            process = subprocess.Popen([sys.executable, "-B", str(ROOT / "tools/control-review.py"),
                                        "--source", str(self.source), "--ledger", str(self.ledger_root),
                                        "--proposal", self.proposal],
                                       stdout=output, stderr=subprocess.DEVNULL, text=True)
        self.addCleanup(self._stop_process, process)
        deadline = time.monotonic() + 10
        url = None
        while time.monotonic() < deadline and process.poll() is None:
            text = output_path.read_text(encoding="utf-8")
            marker = "http://127.0.0.1:"
            line = next((line for line in text.splitlines() if marker in line), None)
            if line:
                url = line.rsplit(" ", 1)[-1]
                break
            time.sleep(0.02)
        self.assertIsNotNone(url, "review server did not publish its local URL")
        from urllib.parse import urlsplit
        parsed = urlsplit(url)
        self.assertEqual(parsed.hostname, "127.0.0.1")
        connection = http.client.HTTPConnection(parsed.hostname, parsed.port, timeout=5)
        try:
            connection.request("GET", parsed.path)
            response = connection.getresponse()
            self.assertEqual(response.status, 200)
            headers = dict(response.getheaders())
            self.assertEqual(headers.get("Referrer-Policy"), "same-origin")
        finally:
            connection.close()
        thread = threading.Thread(target=lambda: self._post_cli_review(parsed))
        thread.start()
        thread.join(10)
        self.assertFalse(thread.is_alive(), "CLI review response timed out")
        self.assertEqual(process.wait(timeout=5), 0)
        self.assertIn('"status": "RECORDED"', output_path.read_text(encoding="utf-8"))
        self.assertEqual(self.decision_count(), 1)
        self.assertEqual(self.git("rev-parse", "HEAD"), self.baseline)
        with socket.socket() as listener_check:
            listener_check.settimeout(1)
            with self.assertRaises(OSError):
                listener_check.connect((parsed.hostname, parsed.port))

    @staticmethod
    def _stop_process(process):
        if process.poll() is None:
            process.terminate()
            process.wait(timeout=5)

    def _post_cli_review(self, parsed):
        connection = http.client.HTTPConnection(parsed.hostname, parsed.port, timeout=5)
        try:
            body = urlencode({"operator": "Synthetic operator", "decision": "approve", "confirm": "yes"})
            connection.request("POST", parsed.path, body=body,
                               headers={"Content-Type": "application/x-www-form-urlencoded",
                                        "Origin": "http://127.0.0.1:" + str(parsed.port)})
            response = connection.getresponse()
            self.assertEqual(response.status, 200, response.read().decode("utf-8"))
            response.read()
        finally:
            connection.close()

    def test_changed_subject_after_review_page_refuses_without_decision(self):
        with review.make_server(self.source, self.ledger_root, self.proposal) as server:
            self.assertEqual(server.view["subject"]["stage"], "plan")
            self.assertEqual(self.get(server)[0], 200)
            review.ledger.proposal_event(self.ledger_root, self.proposal, "draft", "reviewed",
                                         "veritas", self.baseline, "fixture:reviewed-after-page")
            status, body = self.post(server)
            self.assertEqual(status, 409, body)
            self.assertIsNone(server.outcome)
            self.assertEqual(self.decision_count(), 0)

    def test_expired_session_refuses_without_decision(self):
        with review.make_server(self.source, self.ledger_root, self.proposal) as server:
            server.deadline = time.monotonic() - 1
            status, body = self.post(server)
            self.assertEqual(status, 403, body)
            self.assertIsNone(server.outcome)
            self.assertEqual(self.decision_count(), 0)


if __name__ == "__main__":
    unittest.main()
