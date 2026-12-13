#!/usr/bin/env python3
"""Temporary loopback-only read-only dashboard; no daemon or model invocation."""
import argparse
from http.server import BaseHTTPRequestHandler, HTTPServer
import importlib.util
from pathlib import Path
import secrets
import sqlite3
import time

VERSION = "0.1.1"
IDLE_SECONDS = 120
MAX_SECONDS = 3600
MAX_RESPONSE = 2 * 1024 * 1024
SPEC = importlib.util.spec_from_file_location("nexo_center", Path(__file__).with_name("control-center.py"))
center = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(center)


def render_live(graph, template, auto=False):
    page = center.render_html(graph, template)
    controls = ('<section class="panel" style="margin-bottom:14px"><h2>Sesión local temporal</h2><div class="session-controls">'
                '<p>Instantánea de solo lectura. No representa agentes activos.</p>'
                '<p>Refresco automático cada 15 segundos con pestaña visible; conserva la vista y filtros cuando el almacenamiento de sesión está disponible.</p>'
                '<p><a style="color:#71d5fa" href="?auto=0">Actualización manual</a> · '
                '<a style="color:#71d5fa" href="?auto=1">Activar refresco automático</a></p>'
                '<form method="post" action="?auto=0"><button type="submit" name="close" value="yes">Cerrar sesión local</button></form>'
                '<p>Modo: ' + ("automático" if auto else "manual") + '</p></div></section>')
    if (page.count('<div id="stats" class="stats"></div>') != 1
            or page.count('<div id="summary-view">') != 1
            or page.count("form-action 'none'") != 1):
        raise ValueError("unexpected dashboard template")
    page = page.replace("form-action 'none'", "form-action 'self'")
    # Keep session controls available on every section, outside the summary.
    page = page.replace('<div id="summary-view">', controls + '<div id="summary-view">')
    if auto:
        page = page.replace("</body>", """<script>
"use strict";
let refreshTimer;
function scheduleRefresh(){clearTimeout(refreshTimer);if(!document.hidden)refreshTimer=setTimeout(()=>{if(!document.hidden)location.reload()},15000)}
document.addEventListener("visibilitychange",scheduleRefresh);scheduleRefresh();
</script></body>""")
    return page


class LiveHandler(BaseHTTPRequestHandler):
    def setup(self):
        super().setup()
        self.connection.settimeout(5)

    def log_message(self, *args):
        pass

    def allowed(self):
        server = self.server
        try:
            route = self.path.encode("ascii")
        except UnicodeError:
            return False
        return (not server.closed and self.client_address[0] == "127.0.0.1"
                and self.headers.get_all("Host") == [server.host]
                and any(secrets.compare_digest(route, (server.panel_path + suffix).encode("ascii"))
                        for suffix in ("", "?auto=0", "?auto=1"))
                and time.monotonic() < server.deadline and time.monotonic() < server.idle_deadline)

    def respond(self, status, content):
        body = content.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type","text/html; charset=utf-8")
        self.send_header("Content-Length",str(len(body)))
        self.send_header("Cache-Control","no-store")
        # Same-origin form POST must retain Origin. No referrer is sent to external origins.
        self.send_header("Referrer-Policy","same-origin")
        self.send_header("X-Content-Type-Options","nosniff")
        self.send_header("X-Frame-Options","DENY")
        self.send_header("Content-Security-Policy","default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; form-action 'self'; frame-ancestors 'none'; base-uri 'none'")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if not self.allowed():
            self.respond(403,"Sesión no autorizada o vencida.")
            return
        try:
            server = self.server
            graph = center.build_snapshot(server.source, server.ledger, server.observability, server.days)
            template = center.read_source(server.source, "tools/control-center.html", {})
            page = render_live(graph, template, self.path.endswith("?auto=1"))
            if len(page.encode("utf-8")) > MAX_RESPONSE:
                raise ValueError("response bound exceeded")
            server.idle_deadline = min(server.deadline, time.monotonic() + IDLE_SECONDS)
        except (ValueError,OSError,sqlite3.Error,TypeError,KeyError,RecursionError,SyntaxError):
            self.respond(503,"Instantánea no disponible. Revise las fuentes autorizadas y vuelva a consultar.")
            return
        self.respond(200,page)

    def do_POST(self):
        if not self.allowed() or self.headers.get_all("Origin") != ["http://"+self.server.host]:
            self.respond(403,"Sesión u origen no autorizado.")
            return
        if self.headers.get("Transfer-Encoding") is not None or self.headers.get_all("Content-Length") != ["9"]:
            self.respond(400,"Solicitud inválida.")
            return
        if self.rfile.read(9) != b"close=yes":
            self.respond(400,"Solicitud inválida.")
            return
        try:
            self.respond(200,"<!doctype html><html lang='es'><meta charset='utf-8'><title>Sesión cerrada</title><h1>Sesión cerrada</h1><p>No se modificaron los datos.</p></html>")
            # Complete the authorized response before the serve loop exits and
            # closes the listening socket, so the browser can render it.
            self.wfile.flush()
        finally:
            self.server.closed=True


def make_server(source, ledger=None, observability=None, days=7):
    source = center.safe(source)
    if type(days) is not int or not 1 <= days <= 30:
        raise ValueError("invalid days")
    # Validate selected sources once before opening a listener.
    center.build_graph(source, ledger)
    server = HTTPServer(("127.0.0.1",0), LiveHandler)
    server.source = source
    server.ledger = center.safe(ledger) if ledger is not None else None
    server.observability = center.safe(observability) if observability is not None else None
    server.days = days
    server.host = "127.0.0.1:"+str(server.server_port)
    server.panel_path = "/panel/"+secrets.token_urlsafe(32)
    server.closed = False
    server.timeout = 1
    server.deadline = time.monotonic()+MAX_SECONDS
    server.idle_deadline = time.monotonic()+IDLE_SECONDS
    return server


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--source",required=True,type=Path)
    ap.add_argument("--ledger",type=Path)
    ap.add_argument("--observability",type=Path)
    ap.add_argument("--days",type=int,choices=range(1,31),default=7)
    args=ap.parse_args()
    try:
        with make_server(args.source,args.ledger,args.observability,args.days) as server:
            print("Abra localmente (no comparta): http://"+server.host+server.panel_path,flush=True)
            while not server.closed and time.monotonic()<min(server.deadline,server.idle_deadline):
                server.handle_request()
        print("SESSION_CLOSED")
    except KeyboardInterrupt:
        print("SESSION_CLOSED")
    except (ValueError,OSError,sqlite3.Error,TypeError,KeyError,SyntaxError):
        print("BLOCKED: verify authorized source and local data directories")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
