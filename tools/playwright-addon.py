#!/usr/bin/env python3
"""Optional, user-global Playwright CLI adapter. No changes to the CORE."""
import argparse
import base64
import hashlib
import http.server
import json
import os
from pathlib import Path
import re
import shutil
import stat
import subprocess
import sys
import threading
import time
import uuid
from urllib.parse import urlsplit

VERSION = "0.1.25"
ROOT_INTEGRITY = "sha512-v1qjq3/ssK2lf9z/+Cu0gHGXm2uDgAQwq5fWPCBM1SxkJqcB0FOyvbbsTrpPn4j4WJey8bLTYT4tEB8o4FbwBw=="
ALPHA = "1.66.0-alpha-2026-11-18"
REGISTRY = "https://registry.npmjs.org"
DEPS = {
    "playwright": "sha512-otQ+PFujQwUSpcLjoZ1zocwpEEF/5WhsBKaOuZeRhJ3ifjyRJJskKeosaw55WYdJzwlmfugK7OMX/tey1ExhWQ==",
    "playwright-core": "sha512-VQ60tKPjqhf/3tHJGKuQ8Qn6e28Ziorhpmh4DGBZThgQp5geZeyKmuoJF2o/OwQBs5K7LNkhxNbOclBoAicqPg==",
}
BLOBS = {"playwright-cli.js": "28fa1f8bcf8b39b8e5e4bbd48783998b6f894d30",
         "skillCheck.js": "df986df9ac94852398800516f178888d050a3abf",
         "LICENSE": "cefe596afef12e19a8e5e923f1a04c7da3188760"}
SESSION = re.compile(r"[a-z0-9][a-z0-9-]{0,47}\Z")
COMMANDS = {"open", "goto", "close", "snapshot", "find", "click", "fill", "press",
            "resize", "tab-new", "tab-list", "tab-select", "tab-close", "screenshot",
            "reload", "eval", "console", "requests", "check", "uncheck", "select"}
SKILL_NAME = "nexo-playwright-local"
DEFAULT_ROOT = Path(os.environ.get("CODEX_HOME", str(Path.home() / ".codex"))) / "nexo-harness" / "addons" / "playwright-cli"


def safe(path):
    path = Path(os.path.abspath(path))
    for part in (path, *path.parents):
        try:
            st = part.lstat()
        except FileNotFoundError:
            continue
        if stat.S_ISLNK(st.st_mode) or getattr(st, "st_file_attributes", 0) & 0x400:
            raise ValueError(f"link/reparse point not allowed: {part.name}")
    return path


def skill_path():
    return safe(Path.home() / ".agents" / "skills" / SKILL_NAME)


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def put(path, data):
    with path.open("x", encoding="utf-8", newline="\n") as out:
        json.dump(data, out, indent=2)
        out.write("\n")


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def managed_skill_content(root):
    launcher = (root / "nexo-playwright.py").as_posix()
    return ("---\nname: " + SKILL_NAME + "\ndescription: \"Use the optional managed Playwright CLI adapter for local browser UI checks.\"\n---\n\n"
            "# NexoHarness local browser adapter\n"
            "Use only for an authorized local UI check; prefer existing project tests for regression. "
            "Choose one unique session per task. Temporary disk profile is owned by the session; no reuse, attach, external navigation, auto-install or global cleanup. "
            "The origin allowlist is a guardrail, not a network sandbox. Keep outputs focused; no screenshots or traces containing private data. "
            "Close the same session and verify evidence. Do not treat snapshots as complete accessibility certification.\n\n"
            "For a visual review that needs a render, check exposed native browser/CDP tools first; if unavailable or insufficient, verify this managed CLI and launcher, then use an isolated session. Do not abandon browser automation solely because the native route is absent. Installed or discovered is not proof of invocation or visual acceptance.\n\n"
            "Launcher (PowerShell):\n\n"
            + 'python "' + launcher + '" run --session unique-task open http://127.0.0.1:PORT/\n'
            + 'python "' + launcher + '" run --session unique-task snapshot --depth=3\n'
            + 'python "' + launcher + '" run --session unique-task close\n\n'
            "Replace PORT and session name with the authorized values. Other allowed commands: goto, resize, click, fill, press, "
            "tab-new, tab-list, tab-select, tab-close, reload, screenshot, eval (page only). "
            "Use the same session; do not retry an uncertain effect without reconciliation. Existing NexoHarness skills remain authoritative.\n")


def skill_update_preview(root):
    root = safe(root)
    receipt = root / "discovery.json"
    skill = skill_path()
    if not receipt.is_file():
        raise ValueError("no managed global discovery receipt")
    record = read(receipt)
    if (record.get("skill") != SKILL_NAME or not skill.is_dir()
            or {x.name for x in skill.iterdir()} != {"SKILL.md"}):
        raise ValueError("discovery ownership or skill shape drift")
    current = sha(skill / "SKILL.md")
    if current != record.get("sha256"):
        raise ValueError("managed skill drift; no update")
    desired = hashlib.sha256(managed_skill_content(root).encode("utf-8")).hexdigest()
    return {"status": "PREVIEW", "skill": SKILL_NAME, "currentSha256": current,
            "targetSha256": desired, "updateRequired": current != desired,
            "owned": True, "rollback": "previous skill bytes will be retained by update receipt"}


def update_skill(root):
    preview = skill_update_preview(root)
    if not preview["updateRequired"]:
        return {"status": "CURRENT", "skill": SKILL_NAME, "sha256": preview["currentSha256"]}
    root = safe(root)
    receipt = root / "discovery.json"
    skill = skill_path()
    content = managed_skill_content(root).encode("utf-8")
    backup = root / "discovery-update-backup.json"
    if backup.exists():
        raise ValueError("interrupted skill update; reconcile backup before retry")
    old = (skill / "SKILL.md").read_bytes()
    put(backup, {"skill": SKILL_NAME, "previous": old.decode("utf-8"),
                 "previousSha256": preview["currentSha256"], "targetSha256": preview["targetSha256"]})
    temporary = skill / "SKILL.md.update-pending"
    with temporary.open("xb") as stream:
        stream.write(content)
    if sha(skill / "SKILL.md") != preview["currentSha256"]:
        temporary.unlink()
        raise ValueError("skill changed during update; backup retained for recovery")
    os.replace(temporary, skill / "SKILL.md")
    if sha(skill / "SKILL.md") != preview["targetSha256"]:
        raise ValueError("updated skill hash mismatch; backup retained for recovery")
    put(receipt.with_suffix(".json.update-pending"), {"skill": SKILL_NAME, "sha256": preview["targetSha256"]})
    os.replace(receipt.with_suffix(".json.update-pending"), receipt)
    return {"status": "UPDATED", "skill": SKILL_NAME, "sha256": preview["targetSha256"],
            "backup": backup.name}


def _recovery_stage(paths, allowed, desired, label):
    existing = []
    for path in paths:
        if path.exists():
            data = path.read_bytes()
            if data not in allowed:
                raise ValueError(f"{label} staging drift; backup retained")
            existing.append((path, data))
    chosen = next((path for path, data in existing if data == desired), None)
    if chosen is None:
        chosen = existing[0][0] if existing else paths[0]
    for path, _ in existing:
        if path != chosen:
            path.unlink()
    if chosen.exists() and chosen.read_bytes() != desired:
        chosen.unlink()
    if not chosen.exists():
        with chosen.open("xb") as stream:
            stream.write(desired)
    if chosen.read_bytes() != desired:
        raise ValueError(f"{label} staging fingerprint mismatch; backup retained")
    return chosen


def recover_skill_update(root, rollback=False):
    root = safe(root)
    backup = root / "discovery-update-backup.json"
    if not backup.is_file():
        raise ValueError("no interrupted skill update backup")
    record = read(backup)
    skill = skill_path()
    target = record.get("targetSha256")
    previous = record.get("previous")
    if not isinstance(previous, str) or hashlib.sha256(previous.encode("utf-8")).hexdigest() != record.get("previousSha256"):
        raise ValueError("skill backup fingerprint invalid")
    current = sha(skill / "SKILL.md")
    receipt = root / "discovery.json"
    expected = record["previousSha256"] if rollback else target
    if current not in (record["previousSha256"], target):
        raise ValueError("skill drift during recovery; no write")
    previous_bytes = previous.encode("utf-8")
    target_bytes = managed_skill_content(root).encode("utf-8")
    if hashlib.sha256(target_bytes).hexdigest() != target:
        raise ValueError("recovery target fingerprint invalid; backup retained")
    skill_stages = [skill / "SKILL.md.update-pending", skill / "SKILL.md.recovery-pending"]
    if rollback:
        if current != record["previousSha256"]:
            temp = _recovery_stage(skill_stages, {previous_bytes, target_bytes}, previous_bytes, "skill")
            os.replace(temp, skill / "SKILL.md")
        receipt_data = {"skill": SKILL_NAME, "sha256": record["previousSha256"]}
    else:
        if current != target:
            temp = _recovery_stage(skill_stages, {previous_bytes, target_bytes}, target_bytes, "skill")
            os.replace(temp, skill / "SKILL.md")
        if sha(skill / "SKILL.md") != target:
            raise ValueError("recovery target write failed; backup retained")
        receipt_data = {"skill": SKILL_NAME, "sha256": target}
    for stage in skill_stages:
        if stage.exists():
            if stage.read_bytes() not in {previous_bytes, target_bytes}:
                raise ValueError("skill staging drift; backup retained")
            stage.unlink()
    receipt = root / "discovery.json"
    previous_receipt = json.dumps({"skill": SKILL_NAME, "sha256": record["previousSha256"]}, indent=2).encode() + b"\n"
    target_receipt = json.dumps({"skill": SKILL_NAME, "sha256": target}, indent=2).encode() + b"\n"
    desired_receipt = json.dumps(receipt_data, indent=2).encode() + b"\n"
    tmp_receipt = _recovery_stage(
        [root / "discovery.json.update-pending", root / "discovery-recovery-pending.json"],
        {previous_receipt, target_receipt}, desired_receipt, "receipt")
    os.replace(tmp_receipt, receipt)
    if read(receipt).get("sha256") != expected:
        raise ValueError("recovery receipt verification failed; backup retained")
    backup.unlink()
    return {"status": "ROLLED_BACK" if rollback else "RESUMED", "sha256": expected}


def blob(path):
    data = path.read_bytes()
    return hashlib.sha1(f"blob {len(data)}\0".encode() + data).hexdigest()


def node_info():
    node = shutil.which("node")
    if not node:
        raise ValueError("Node.js is not available")
    node = Path(node).resolve()
    env = clean_env()
    v = subprocess.check_output([str(node), "--version"], env=env, text=True, timeout=15).strip()
    if not re.fullmatch(r"v\d+\.\d+\.\d+", v) or int(v[1:].split(".")[0]) < 20:
        raise ValueError("Node.js >=20 is required")
    npm = shutil.which("npm")
    choices = [node.parent / "node_modules/npm/bin/npm-cli.js"]
    if npm:
        n = Path(npm)
        choices += [n.parent / "node_modules/npm/bin/npm-cli.js", n.resolve()]
    npm_cli = next((p for p in choices if p.is_file() and p.suffix == ".js"), None)
    if not npm_cli:
        raise ValueError("Cannot locate npm-cli.js; no shell or installer fallback")
    return str(node), str(npm_cli), v


def browser_path():
    for env in ("ProgramFiles", "ProgramFiles(x86)", "LOCALAPPDATA"):
        if os.environ.get(env):
            for rel in ("Google/Chrome/Application/chrome.exe", "Microsoft/Edge/Application/msedge.exe"):
                p = Path(os.environ[env]) / rel
                if p.is_file():
                    return str(p)
    for name in ("google-chrome", "chromium", "microsoft-edge"):
        p = shutil.which(name)
        if p:
            return p
    raise ValueError("Existing Chrome/Edge/Chromium not found; no browser auto-download")


def clean_env():
    return {k: v for k, v in os.environ.items()
            if not k.upper().startswith(("PLAYWRIGHT_", "PWTEST_"))
            and k.upper() not in ("NODE_OPTIONS", "NODE_PATH")}


def npm_env(root):
    e = clean_env()
    e.update({"NO_UPDATE_NOTIFIER": "1", "PLAYWRIGHT_SKIP_BROWSER_DOWNLOAD": "1",
              "npm_config_cache": str(root / "npm-cache"), "npm_config_audit": "false",
              "npm_config_fund": "false", "npm_config_update_notifier": "false"})
    return e


def npm_call(root, args, timeout=180):
    node, npm, _ = node_info()
    result = subprocess.run([node, npm, *args, "--registry=" + REGISTRY,
                             "--strict-ssl=true", "--global=false", "--ignore-scripts", "--no-audit", "--no-fund"],
                            cwd=root, env=npm_env(root), capture_output=True, text=True,
                            encoding="utf-8", errors="replace", timeout=timeout)
    if result.returncode:
        # Do not echo registry credentials or full npm logs.
        raise ValueError(f"npm {args[0]} failed ({result.returncode}); inspect isolated npm cache logs locally")
    return result.stdout


def valid_sri(value):
    if not isinstance(value, str) or not value.startswith("sha512-"):
        return False
    try:
        return len(base64.b64decode(value[7:], validate=True)) == 64
    except ValueError:
        return False


def validate_lock(lock, dist):
    entries = lock.get("packages", {})
    expected = {"", "node_modules/@playwright/cli", *("node_modules/" + x for x in DEPS)}
    if lock.get("lockfileVersion") != 3 or set(entries) != expected:
        raise ValueError("unexpected consumer lock tree")
    if entries[""].get("dependencies") != {"@playwright/cli": VERSION}:
        raise ValueError("root dependency drift")
    cli = entries["node_modules/@playwright/cli"]
    root_url = REGISTRY + "/@playwright/cli/-/cli-" + VERSION + ".tgz"
    if (cli.get("version") != VERSION or cli.get("resolved") != root_url
            or dist.get("tarball") != root_url or dist.get("integrity") != ROOT_INTEGRITY
            or not valid_sri(dist.get("integrity"))
            or cli.get("integrity") != dist["integrity"]
            or cli.get("dependencies") != dict.fromkeys(DEPS, ALPHA)):
        raise ValueError("CLI registry metadata, dependency or lock mismatch")
    for name, integrity in DEPS.items():
        p = entries["node_modules/" + name]
        if (p.get("version") != ALPHA or p.get("integrity") != integrity
                or p.get("resolved") != f"{REGISTRY}/{name}/-/{name}-{ALPHA}.tgz"):
            raise ValueError(f"pinned dependency mismatch: {name}")
        expected_deps = {"playwright-core": ALPHA} if name == "playwright" else {}
        if p.get("dependencies", {}) != expected_deps:
            raise ValueError(f"unexpected dependency tree: {name}")


def verify_source(root):
    pkg = root / "node_modules/@playwright/cli"
    for name, digest in BLOBS.items():
        if blob(safe(pkg / name)) != digest:
            raise ValueError(f"upstream source mismatch: {name}")
    manifest = read(pkg / "package.json")
    if (manifest.get("name") != "@playwright/cli" or manifest.get("version") != VERSION
            or manifest.get("license") != "Apache-2.0"
            or manifest.get("dependencies") != dict.fromkeys(DEPS, ALPHA)
            or manifest.get("bin") != {"playwright-cli": "playwright-cli.js"}
            or any(k in manifest.get("scripts", {}) for k in ("preinstall", "install", "postinstall", "prepare"))):
        raise ValueError("CLI manifest differs from reviewed source")
    for name in DEPS:
        pkg = root / "node_modules" / name
        d = read(safe(pkg / "package.json"))
        if d.get("name") != name or d.get("version") != ALPHA:
            raise ValueError(f"installed dependency version mismatch: {name}")


def inventory(root):
    result = {}
    for p in sorted((root / "node_modules").rglob("*")):
        safe(p)
        if p.is_file():
            result[p.relative_to(root).as_posix()] = sha(p)
    for name in ("package.json", "package-lock.json", "nexo-playwright.py"):
        result[name] = sha(safe(root / name))
    return result


def verify(root, full=False):
    m = read(safe(root / "installed.json"))
    if m.get("version") != VERSION:
        raise ValueError("unexpected installation version")
    validate_lock(read(root / "package-lock.json"), m["registry"])
    verify_source(root)
    if full and inventory(root) != m.get("files"):
        raise ValueError("managed package drift; stop and reconcile")
    for name in ("package.json", "package-lock.json", "nexo-playwright.py"):
        if sha(root / name) != m["files"][name]:
            raise ValueError("managed metadata or launcher drift")
    return m


def install(root):
    node, _, version = node_info()
    browser_path()
    safe(root.parent)
    root.parent.mkdir(parents=True, exist_ok=True)
    root.mkdir(exist_ok=False)  # exclusive; never overwrite or adopt
    put(root / "install-pending.json", {"version": VERSION, "state": "acquiring"})
    put(root / "package.json", {"name": "nexo-playwright-addon", "version": "1.0.0",
                                "private": True, "dependencies": {"@playwright/cli": VERSION}})
    dist = json.loads(npm_call(root, ["view", "@playwright/cli@" + VERSION, "dist", "--json"]))
    if not isinstance(dist, dict) or dist.get("integrity") != ROOT_INTEGRITY:
        raise ValueError("registry did not return valid SHA-512 metadata")
    npm_call(root, ["install", "--package-lock-only", "--omit=dev", "--bin-links=false"])
    lock = read(root / "package-lock.json")
    validate_lock(lock, dist)
    lock_sha = sha(root / "package-lock.json")
    npm_call(root, ["ci", "--omit=dev", "--bin-links=false"])
    if sha(root / "package-lock.json") != lock_sha:
        raise ValueError("npm ci changed reviewed lock")
    verify_source(root)
    shutil.copyfile(Path(__file__).resolve(), root / "nexo-playwright.py")
    m = {"version": VERSION, "node": version, "registry": {"integrity": dist["integrity"],
         "tarball": dist["tarball"]}, "files": inventory(root)}
    put(root / "installed.json", m)
    (root / "install-pending.json").unlink()
    return {"status": "INSTALLED", "version": VERSION, "files": len(m["files"]),
            "registryIntegrity": dist["integrity"], "runtime": "NOT_RUN",
            "launcher": str(root / "nexo-playwright.py")}


def origin(url):
    p = urlsplit(url)
    if (p.scheme not in ("http", "https") or p.hostname not in ("127.0.0.1", "localhost", "::1")
            or p.username or p.password or not p.port or p.fragment):
        raise ValueError("only explicit loopback HTTP(S) URL with port is allowed")
    host = "[::1]" if p.hostname == "::1" else p.hostname
    return f"{p.scheme}://{host}:{p.port}"


def config(root, directory, url):
    return {"browser": {"browserName": "chromium", "isolated": False,
                        "userDataDir": str(directory / "profile"),
                        "launchOptions": {"executablePath": browser_path(), "headless": True,
                                          "chromiumSandbox": True},
                        "contextOptions": {"viewport": {"width": 1280, "height": 720},
                                           "serviceWorkers": "block", "acceptDownloads": False,
                                           "permissions": [], "ignoreHTTPSErrors": False}},
            "network": {"allowedOrigins": [origin(url)]}, "outputDir": str(directory / "output"),
            "outputMode": "stdout", "allowUnrestrictedFileAccess": False, "codegen": "none",
            "console": {"level": "warning"}, "timeouts": {"action": 5000, "navigation": 15000}}


def check_args(args):
    if not args or args[0] not in COMMANDS:
        raise ValueError("command is not in the controlled adapter allowlist")
    for a in args[1:]:
        if a.startswith("-") and not (args[0] == "snapshot" and re.fullmatch(r"--depth=[1-5]", a)):
            raise ValueError("option not allowed; config/session/profile overrides disabled")
    if args[0] in ("open", "goto") and len(args) != 2:
        raise ValueError("open/goto require one loopback URL")
    if args[0] == "tab-new" and len(args) > 2:
        raise ValueError("tab-new accepts at most one loopback URL")
    if args[0] in ("close", "screenshot", "tab-list", "reload", "console", "requests") and len(args) != 1:
        raise ValueError("unexpected arguments")
    if args[0] == "eval" and len(args) != 2:
        raise ValueError("eval accepts one page expression, not Node run-code")


def bounded_text(path, limit=16000, tail=False):
    with path.open("rb") as f:
        if tail:
            f.seek(max(0, path.stat().st_size - limit))
        data = f.read(limit + 1)
    truncated = len(data) > limit or (tail and path.stat().st_size > limit)
    return data[:limit].decode("utf-8", errors="replace") + ("\n[output truncated]" if truncated else "")


def command_result(cmd, directory, env, action, synthetic_diagnostic=False):
    # A persistent child must not keep Python's communicate() pipe reader alive.
    # Regular files also retain bounded diagnostics on timeout.
    stem = "command-" + uuid.uuid4().hex[:12]
    stdout = directory / (stem + ".out")
    stderr = directory / (stem + ".err")
    try:
        with stdout.open("xb") as out, stderr.open("xb") as err:
            result = subprocess.run(cmd, cwd=directory, env=env, stdin=subprocess.DEVNULL,
                                    stdout=out, stderr=err, timeout=60)
    except subprocess.TimeoutExpired as exc:
        detail = f"{action} timed out after 60 seconds; session state uncertain"
        if synthetic_diagnostic:
            detail += "\n" + bounded_text(stdout, 2000, tail=True) + "\n" + bounded_text(stderr, 2000, tail=True)
            # Only inspect the synthetic session's dedicated daemon cache.
            cache = Path(env["LOCALAPPDATA"]) / "ms-playwright" / "daemon"
            for p in list(cache.rglob("*.err"))[:3]:
                if p.is_file():
                    detail += "\nDaemon diagnostic:\n" + bounded_text(safe(p), 2000, tail=True)
        raise ValueError(detail) from exc
    out = bounded_text(stdout)
    err = bounded_text(stderr, 3500, tail=True)
    if result.returncode or "### Error" in out:
        detail = f"{action} failed (exit {result.returncode}); session state may be uncertain"
        if synthetic_diagnostic:
            detail += "\nSynthetic fixture diagnostic:\n" + (err + "\n" + out)[-3500:]
        raise ValueError(detail)
    # Successful command outputs are returned once, not retained as redundant logs.
    for p in (stdout, stderr):
        try:
            p.unlink()
        except PermissionError:
            pass  # An inherited handle may still be open. Do not force deletion.
    return out


def close_profile(directory, name, output):
    # "Not open" is not confirmation: the daemon could have failed before registering.
    if not re.search(r"(?im)^\s*Browser ['\"]nexo-" + re.escape(name) + r"['\"] closed[.!]?\s*$", output):
        raise ValueError("close not positively acknowledged; retain owned profile for reconciliation")
    ack = directory / "close-ack.json"
    if not ack.exists():
        put(ack, {"session": name, "acknowledged": True})
    profile = safe(directory / "profile")
    # Windows may release files shortly after a successful close. No retry of browser effects.
    for attempt in range(6):
        try:
            if profile.exists():
                for path in profile.rglob("*"):
                    safe(path)
                shutil.rmtree(profile)
            break
        except PermissionError:
            if attempt == 5:
                raise ValueError("close acknowledged but owned profile remains locked; retain for reconciliation")
            time.sleep(0.5)
    if profile.exists():
        raise ValueError("owned profile was not removed after close")
    (directory / "closed").touch(exist_ok=False)


def invoke(root, name, args, synthetic_diagnostic=False):
    if not SESSION.fullmatch(name):
        raise ValueError("invalid session name")
    check_args(args)
    verify(root, full=args[0] == "open")
    node, _, _ = node_info()
    directory = safe(root / "sessions" / name)
    state = directory / "session.json"
    if args[0] == "open":
        u = origin(args[1])
        directory.parent.mkdir(exist_ok=True)
        directory.mkdir(exist_ok=False)
        (directory / "output").mkdir()
        put(directory / "config.json", config(root, directory, args[1]))
        put(state, {"origin": u})
    else:
        if not state.is_file() or (directory / "closed").exists():
            raise ValueError("session is not open or is already closed")
        if args[0] in ("goto", "tab-new") and len(args) == 2:
            if origin(args[1]) != read(state)["origin"]:
                raise ValueError("navigation must stay on the original loopback origin")
    home = safe(directory / "runtime-home")
    home.mkdir(exist_ok=True)
    local = safe(home / "AppData" / "Local")
    roaming = safe(home / "AppData" / "Roaming")
    for p in (local, roaming):
        p.mkdir(parents=True, exist_ok=True)
    tmp = safe(directory / "tmp")
    tmp.mkdir(exist_ok=True)
    env = clean_env()
    env.update({"NO_UPDATE_NOTIFIER": "1", "PLAYWRIGHT_SKIP_BROWSER_DOWNLOAD": "1",
                "HOME": str(home), "USERPROFILE": str(home),
                "LOCALAPPDATA": str(local), "APPDATA": str(roaming),
                "XDG_CACHE_HOME": str(local),
                "TEMP": str(tmp), "TMP": str(tmp), "TMPDIR": str(tmp),
                "PLAYWRIGHT_BROWSERS_PATH": str(root / "browser-cache")})
    # Explicit config and isolated cwd; the allowed-origins setting is NOT an OS security boundary.
    cmd = [node, str(root / "node_modules/@playwright/cli/playwright-cli.js"),
           "--session=nexo-" + name]
    if args[0] == "open":
        cmd.append("--config=" + str(directory / "config.json"))
    cmd.extend(args)
    out = command_result(cmd, directory, env, args[0], synthetic_diagnostic)
    if args[0] == "close":
        close_profile(directory, name, out)
    return out


class Fixture(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        data = b'<!doctype html><meta charset=utf-8><title>Nexo fixture</title><button id="b" onclick="localStorage.setItem(\'nexo\',\'ok\')">Apply</button>'
        self.send_response(200)
        self.send_header("Content-Type", "text/html")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, *_):
        pass


def observed_marker(output, marker):
    # Require a result line, not merely the marker echoed in generated code.
    return any(line.strip() in (marker, json.dumps(marker)) for line in output.splitlines())


def smoke(root):
    verify(root, full=True)
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Fixture)
    t = threading.Thread(target=server.serve_forever, daemon=True)
    t.start()
    name = "smoke-" + uuid.uuid4().hex[:12]
    url = f"http://127.0.0.1:{server.server_port}/"
    def step(args):
        print("SMOKE STEP: " + args[0], file=sys.stderr, flush=True)
        return invoke(root, name, args, synthetic_diagnostic=True)
    primary_error = None
    try:
        step(["open", url])
        step(["resize", "390", "800"])
        out = step(["eval", "() => { if (innerWidth !== 390 || document.documentElement.scrollWidth !== 390) throw Error('viewport'); return 'NEXO_VIEWPORT_OK'; }"])
        if not observed_marker(out, "NEXO_VIEWPORT_OK"):
            raise ValueError("viewport assertion not observable")
        step(["press", "Tab"])
        out = step(["eval", "() => { if (document.activeElement.id !== 'b') throw Error('focus'); return 'NEXO_FOCUS_OK'; }"])
        if not observed_marker(out, "NEXO_FOCUS_OK"):
            raise ValueError("keyboard focus assertion not observable")
        step(["press", "Enter"])
        step(["tab-new", url])
        out = step(["eval", "() => { if (localStorage.getItem('nexo') !== 'ok') throw Error('storage'); return 'NEXO_TAB_OK'; }"])
        if not observed_marker(out, "NEXO_TAB_OK"):
            raise ValueError("multi-tab continuity assertion not observable")
        step(["reload"])
        out = step(["eval", "() => { if (localStorage.getItem('nexo') !== 'ok') throw Error('reload'); return 'NEXO_RELOAD_OK'; }"])
        if not observed_marker(out, "NEXO_RELOAD_OK"):
            raise ValueError("reload assertion not observable")
    except Exception as exc:
        primary_error = exc
        raise
    finally:
        try:
            if (root / "sessions" / name / "session.json").exists():
                step(["close"])
        except Exception as cleanup_error:
            if primary_error is None:
                raise
            print(f"Cleanup also failed: {cleanup_error}", file=sys.stderr)
        finally:
            server.shutdown()
            server.server_close()
            t.join(timeout=5)
    marker = root / "smoke-pass.json"
    if not marker.exists():
        put(marker, {"version": VERSION, "session": name, "checks": ["viewport", "keyboard", "two-tabs", "reload", "close"]})
    return {"status": "SMOKE_PASS", "session": name, "checks": ["viewport", "keyboard", "two-tabs", "reload", "close"]}


def enable(root):
    verify(root, full=True)
    if root != safe(DEFAULT_ROOT) or not (root / "smoke-pass.json").is_file():
        raise ValueError("global discovery requires the default root and a successful local smoke")
    if read(root / "smoke-pass.json").get("version") != VERSION:
        raise ValueError("smoke version mismatch")
    skill = skill_path()
    content = managed_skill_content(root)
    receipt = root / "discovery.json"
    if receipt.exists():
        if skill.is_dir() and {x.name for x in skill.iterdir()} == {"SKILL.md"} and sha(skill / "SKILL.md") == read(receipt)["sha256"]:
            return {"status": "DISCOVERY_ENABLED", "skill": SKILL_NAME}
        raise ValueError("discovery receipt or skill drift")
    skill.parent.mkdir(parents=True, exist_ok=True)
    skill.mkdir(exist_ok=False)
    with (skill / "SKILL.md").open("x", encoding="utf-8", newline="\n") as f:
        f.write(content)
    put(receipt, {"skill": SKILL_NAME, "sha256": sha(skill / "SKILL.md")})
    return {"status": "DISCOVERY_ENABLED", "skill": SKILL_NAME}


def disable(root):
    receipt = root / "discovery.json"
    skill = skill_path()
    if root != safe(DEFAULT_ROOT) or not receipt.is_file():
        raise ValueError("no managed global discovery receipt")
    if not skill.is_dir() or {x.name for x in skill.iterdir()} != {"SKILL.md"} or sha(skill / "SKILL.md") != read(receipt)["sha256"]:
        raise ValueError("discovery drift; no deletion")
    (skill / "SKILL.md").unlink()
    skill.rmdir()
    receipt.unlink()
    return {"status": "DISCOVERY_DISABLED"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=DEFAULT_ROOT)
    sub = parser.add_subparsers(dest="action", required=True)
    for action in ("preview", "install", "status", "smoke", "enable", "disable"):
        sub.add_parser(action)
    sub.add_parser("skill-update-preview")
    sub.add_parser("skill-update")
    recover = sub.add_parser("skill-update-recover")
    recover.add_argument("--rollback", action="store_true")
    run = sub.add_parser("run")
    run.add_argument("--session", required=True)
    run.add_argument("command", nargs=argparse.REMAINDER)
    a = parser.parse_args()
    root = safe(a.root)
    if a.action == "preview":
        _, _, v = node_info()
        result = {"status": "PREVIEW", "node": v, "browser": Path(browser_path()).name,
                  "targetExists": root.exists(), "target": str(root), "version": VERSION,
                  "existingPlaywrightCli": bool(shutil.which("playwright-cli")),
                  "network": "none during preview"}
    elif a.action == "skill-update-preview":
        result = skill_update_preview(root)
    elif a.action == "skill-update":
        result = update_skill(root)
    elif a.action == "skill-update-recover":
        result = recover_skill_update(root, a.rollback)
    elif a.action == "install":
        result = install(root)
    elif a.action == "status":
        m = verify(root, full=True)
        result = {"status": "MANAGED", "version": VERSION, "files": len(m["files"]),
                  "runtime": "SMOKE_PASS" if (root / "smoke-pass.json").exists() else "NOT_RUN",
                  "discovery": (root / "discovery.json").exists()}
    elif a.action == "smoke":
        result = smoke(root)
    elif a.action == "enable":
        result = enable(root)
    elif a.action == "disable":
        result = disable(root)
    else:
        out = invoke(root, a.session, a.command)
        print(out[:16000], end="")
        if len(out) > 16000:
            print("\n[output truncated; use a focused snapshot]")
        return
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError, subprocess.SubprocessError) as exc:
        print(f"BLOCKED: {exc}", file=sys.stderr)
        sys.exit(1)
