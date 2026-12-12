#!/usr/bin/env python3
"""One-shot local review session. No code mutation or automatic approval."""
import argparse
import hashlib
from html import escape
from http.server import BaseHTTPRequestHandler, HTTPServer
import importlib.util
import json
import os
from pathlib import Path
import secrets
import subprocess
import threading
import time
from urllib.parse import parse_qs

VERSION = "0.1.1"
MAX_DIFF = 200_000
MAX_FORM = 2048
SPEC = importlib.util.spec_from_file_location("nexo_learning", Path(__file__).with_name("learning-ledger.py"))
ledger = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(ledger)


def git_read(root, *args, limit=MAX_DIFF):
    env = {k: v for k, v in os.environ.items() if not k.upper().startswith("GIT_")}
    env.update(GIT_NO_LAZY_FETCH="1", GIT_TERMINAL_PROMPT="0", GIT_NO_REPLACE_OBJECTS="1",
               GIT_OPTIONAL_LOCKS="0", GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull)
    with subprocess.Popen(["git", "--no-pager", "-C", str(root), *args], stdout=subprocess.PIPE,
                          stderr=subprocess.DEVNULL, stdin=subprocess.DEVNULL, env=env) as p:
        result = []
        reader = threading.Thread(target=lambda: result.append(p.stdout.read(limit + 1)), daemon=True)
        reader.start()
        reader.join(15)
        if reader.is_alive() or not result or len(result[0]) > limit:
            p.kill()
            p.wait()
            reader.join()
            raise ValueError("Git output exceeded bound or timeout")
        try:
            if p.wait(timeout=5):
                raise ValueError("Git could not read the requested local revision")
        except subprocess.TimeoutExpired:
            p.kill()
            p.wait()
            raise
        return result[0]


def prepare_review(source, root, key):
    source = ledger.safe(source)
    actual = git_read(source, "rev-parse", "--show-toplevel", limit=4096).decode("utf-8").strip()
    if ledger.safe(actual) != source:
        raise ValueError("canonical Git root required")
    subject = ledger.get_review(root, key)
    baseline = ledger.hex_id(subject["baseline"], 40)
    revision = ledger.hex_id(subject["revision"], 40)
    for ref in set((baseline, revision)):
        actual = git_read(source, "rev-parse", "--verify", ref + "^{commit}", limit=256).decode("ascii").strip()
        if actual != ref:
            raise ValueError("revision unavailable")
    diff = b""
    blocked = False
    if subject["stage"] == "candidate":
        flags = ("diff", "--no-ext-diff", "--no-textconv", "--no-color", "--no-renames", "--no-relative")
        diff = git_read(source, *flags, "--full-index", "--submodule=short", baseline, revision, "--")
        stats = git_read(source, *flags, "--numstat", "-z", baseline, revision, "--")
        raw = git_read(source, *flags, "--raw", baseline, revision, "--")
        blocked = (not diff or any(x.startswith(b"-\t-\t") for x in stats.split(b"\0"))
                   or any(b"160000" in line.split(b"\t", 1)[0].split() for line in raw.splitlines()))
    return {"subject": subject, "diff": diff.decode("utf-8", errors="strict"),
            "diff_sha256": hashlib.sha256(diff).hexdigest() if subject["stage"] == "candidate" else None,
            "approval_blocked": blocked}


def review_html(view, action):
    subject = view["subject"]
    payload = subject["payload"]
    fields = {"Propuesta": subject["id"], "Etapa": subject["stage"], "Estado registrado": subject["state"],
              "Base": subject["baseline"], "Revisión": subject["revision"], "Huella": subject["review_digest"],
              "Huella del diff": view["diff_sha256"] or "No aplica (plan)", "Objetivo": payload["target"],
              "Componentes afectados": ", ".join(payload["affected_components"]), "Riesgo": payload["risk"],
              "Cambio": payload["change"], "Aceptación": payload["acceptance"], "Recuperación": payload["rollback"]}
    detail = "".join("<dt>" + escape(k) + "</dt><dd>" + escape(str(v)) + "</dd>" for k, v in fields.items())
    evidence = escape(json.dumps(subject["evidence"], ensure_ascii=False, indent=2))
    events = escape(json.dumps(subject["events"], ensure_ascii=False, indent=2))
    diff = escape(view["diff"]) if subject["stage"] == "candidate" else "Revisión de plan; no se aprueba código."
    block = "<p>Diff vacío, binario o submódulo: aprobación bloqueada.</p>" if view["approval_blocked"] else ""
    disabled = " disabled" if view["approval_blocked"] else ""
    return ("""<!doctype html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Nexo Control Center · Revisión</title><style>
:root{color-scheme:dark;font:16px/1.55 system-ui,sans-serif;color:#e5edf7;background:#0b1424}*{box-sizing:border-box}main{max-width:980px;margin:auto;padding:24px}section{background:#14243b;border:1px solid #39536d;border-radius:14px;padding:18px;margin:14px 0}h1,h2{margin-top:0}dt{font-weight:600;color:#a8d9ef}dd{margin:0 0 10px;overflow-wrap:anywhere;white-space:pre-wrap}pre{white-space:pre-wrap;overflow-wrap:anywhere;background:#0b1424;padding:12px;border-radius:8px;max-height:420px;overflow:auto}label{display:block;margin:10px 0}input,button{font:inherit;color:inherit}input[type=text]{background:#0b1424;border:1px solid #7593b0;border-radius:6px;padding:8px;width:100%;max-width:360px}button{background:#235779;border:1px solid #80d3f9;border-radius:8px;padding:10px 18px;cursor:pointer}:focus-visible{outline:3px solid #80d3f9;outline-offset:3px}summary{cursor:pointer}
</style></head><body><main><h1>Revisión local de mejora</h1><p>Decisión declarada de operador local, no identidad autenticada. No modifica código, estados de agentes, permisos ni GitHub.</p><section><h2>Objeto de revisión</h2><dl>"""
            + detail + "</dl></section><section><h2>Evidencia</h2><details open><summary>Evidencias depuradas</summary><pre>"
            + evidence + "</pre></details><details><summary>Eventos de agentes (declarados)</summary><pre>"
            + events + "</pre></details></section><section><h2>Diff textual</h2><pre>" + diff
            + "</pre>" + block + "</section><section><h2>Decisión explícita</h2><form method=\"post\" action=\"" + escape(action, quote=True)
            + "\"><label>Etiqueta del operador <input type=\"text\" name=\"operator\" maxlength=\"64\" required autocomplete=\"off\"></label>"
            + "<fieldset><legend>Decisión</legend><label><input type=\"radio\" name=\"decision\" value=\"approve\" required" + disabled + "> Aprobar esta revisión</label>"
            + "<label><input type=\"radio\" name=\"decision\" value=\"reject\"> Rechazar</label>"
            + "<label><input type=\"radio\" name=\"decision\" value=\"revise\"> Solicitar revisión</label></fieldset>"
            + "<label><input type=\"checkbox\" name=\"confirm\" value=\"yes\" required> Confirmo esta decisión sobre la revisión mostrada. Entiendo que no aplica cambios.</label>"
            + "<button type=\"submit\">Registrar decisión</button></form></section></main></body></html>")


class ReviewHandler(BaseHTTPRequestHandler):
    def setup(self):
        super().setup()
        self.connection.settimeout(5)

    def log_message(self, *args):
        pass

    def respond(self, status, content):
        body = content.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        # Same-origin form POSTs must retain Origin; the exact check remains in ReviewHandler.
        self.send_header("Referrer-Policy", "same-origin")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("X-Frame-Options", "DENY")
        self.send_header("Content-Security-Policy", "default-src 'none'; style-src 'unsafe-inline'; form-action 'self'; frame-ancestors 'none'; base-uri 'none'")
        self.end_headers()
        self.wfile.write(body)

    def scoped(self):
        return (self.client_address[0] == "127.0.0.1"
                and self.headers.get_all("Host") == [self.server.host]
                and secrets.compare_digest(self.path.encode("utf-8"), self.server.review_path.encode("ascii"))
                and time.monotonic() < self.server.deadline)

    def do_GET(self):
        if not self.scoped():
            self.respond(403, "Sesión no autorizada.")
            return
        if self.server.outcome is not None:
            self.respond(409, "Sesión ya utilizada.")
            return
        self.respond(200, review_html(self.server.view, self.server.review_path))

    def do_POST(self):
        if not self.scoped() or self.headers.get_all("Origin") != ["http://" + self.server.host]:
            self.respond(403, "Sesión u origen no autorizado.")
            return
        if self.server.outcome is not None:
            self.respond(409, "Sesión ya utilizada.")
            return
        try:
            lengths = self.headers.get_all("Content-Length") or []
            if (self.headers.get("Transfer-Encoding") is not None or len(lengths) != 1
                    or not lengths[0].isdigit() or len(lengths[0]) > 5 or not 1 <= int(lengths[0]) <= MAX_FORM
                    or self.headers.get_content_type() != "application/x-www-form-urlencoded"):
                raise ValueError("invalid form")
            length = int(lengths[0])
            raw = self.rfile.read(length)
            if len(raw) != length:
                raise ValueError("incomplete form")
            form = parse_qs(raw.decode("ascii"), strict_parsing=True, max_num_fields=3,
                            encoding="utf-8", errors="strict")
            if set(form) != {"operator", "decision", "confirm"} or any(len(v) != 1 for v in form.values()) or form["confirm"] != ["yes"]:
                raise ValueError("invalid confirmation")
            decision = form["decision"][0]
            current = prepare_review(self.server.source, self.server.ledger_root, self.server.view["subject"]["id"])
            if (current["subject"]["review_digest"] != self.server.view["subject"]["review_digest"]
                    or current["diff_sha256"] != self.server.view["diff_sha256"]):
                raise ValueError("review changed")
            if time.monotonic() >= self.server.deadline or (decision == "approve" and current["approval_blocked"]):
                raise ValueError("approval blocked or session expired")
            result = ledger.human_decision(self.server.ledger_root, current["subject"]["id"],
                                           current["subject"]["review_digest"], decision, form["operator"][0],
                                           self.server.request_id, current["diff_sha256"])
        except (ValueError, OSError, UnicodeError, ledger.sqlite3.Error, subprocess.SubprocessError):
            self.respond(409, "Decisión no registrada. Revise campos, evidencia y revisión actual.")
            return
        self.server.outcome = result
        self.respond(200, "<!doctype html><html lang=\"es\"><meta charset=\"utf-8\"><title>Decisión registrada</title><h1>Decisión registrada</h1><p>No se aplicó ningún cambio. Puede cerrar esta ventana.</p></html>")


def make_server(source, root, key):
    view = prepare_review(source, root, key)
    server = HTTPServer(("127.0.0.1", 0), ReviewHandler)
    server.host = "127.0.0.1:" + str(server.server_port)
    server.review_path = "/review/" + secrets.token_urlsafe(32)
    server.request_id = secrets.token_hex(32)
    server.source = ledger.safe(source)
    server.ledger_root = ledger.safe(root)
    server.view = view
    server.outcome = None
    server.timeout = 1
    server.deadline = time.monotonic() + 600
    return server


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", required=True, type=Path)
    parser.add_argument("--ledger", required=True, type=Path)
    parser.add_argument("--proposal", required=True)
    args = parser.parse_args()
    try:
        with make_server(args.source, args.ledger, args.proposal) as server:
            print("Abra localmente (no comparta esta URL): http://" + server.host + server.review_path, flush=True)
            while server.outcome is None and time.monotonic() < server.deadline:
                server.handle_request()
            print(json.dumps(server.outcome, ensure_ascii=False) if server.outcome is not None else "CLOSED_WITHOUT_DECISION")
    except KeyboardInterrupt:
        print("CLOSED; consult the ledger before retrying any uncertain decision")
    except (ValueError, OSError, UnicodeError, ledger.sqlite3.Error, subprocess.SubprocessError) as exc:
        print("BLOCKED: " + str(exc))
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
