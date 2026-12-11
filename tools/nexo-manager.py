#!/usr/bin/env python3
"""Single local management entry point. No downloads or automatic activation."""
import argparse
import importlib.util
from pathlib import Path
import subprocess
import sys

VERSION = "0.1.0"
HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
spec = importlib.util.spec_from_file_location("nexo_install", HERE / "install-codex-global.py")
install = importlib.util.module_from_spec(spec)
spec.loader.exec_module(install)
CORE = ("preview", "install", "status", "update-preview", "update", "remove", "resume", "rollback")
MANAGERS = {"mcp": "manage-own-mcp.py", "hooks": "manage-observability-hook.py",
            "recovery": "manage-recovery.py", "capture": "observability-collector.py"}


def runtime_root(home, codex):
    root = install.checked(codex / "nexo-harness/runtime")
    state = root.parent
    if any(install.checked(state / name).exists() for name in ("operation.lock", "mcp-config.lock")):
        raise ValueError("pending operation; use trusted distribution recovery")
    owned = install.record_files(install.regular(state / "installed.json"), home, codex)
    for relative in install.RUNTIME_FILES:
        key = install.RUNTIME_PREFIX + relative
        path = install.destination(key, home, codex)
        if key not in owned or install.digest(install.regular(path)) != owned[key]:
            raise ValueError("installed runtime missing or changed; reconcile from trusted distribution")
    install.require_clean_runtime({}, owned, home, codex)
    return root


def source_root(value, codex):
    root = Path(value) if value is not None else ROOT
    if not root.is_absolute():
        raise ValueError("absolute verified distribution or checkout required")
    root = install.checked(root)
    if root == codex / "nexo-harness/runtime" or root.is_relative_to(codex):
        raise ValueError("installed runtime is not a complete update source")
    if not (root / "templates/vscode/AGENTS.md").is_file():
        raise ValueError("complete distribution or checkout required")
    for relative in ("tools/install-codex-global.py", "catalog/components.json",
                     "plugins/nexo-harness/plugin.json"):
        if not install.checked(root / relative).is_file():
            raise ValueError("required source missing")
    return root


def invoke(script, args):
    return subprocess.run([sys.executable, "-I", "-B", str(install.checked(script)), *args],
                          shell=False, cwd=script.parent.parent).returncode


def dispatch(action, args=(), source=None, apply=False, confirm=False):
    home, codex = install.roots()
    state = codex / "nexo-harness"
    if action in CORE:
        if action == "status":
            return invoke(HERE / "install-codex-global.py", ["status"])
        root = source_root(source, codex)
        script = root / "tools/install-codex-global.py"
        if action in ("install", "update"):
            preview = "preview" if action == "install" else "update-preview"
            result = invoke(script, [preview])
            if result or not apply:
                return result
            if not confirm:
                raise ValueError("confirm trusted source and closed writers before CORE changes")
        elif action in ("remove", "resume", "rollback"):
            if not apply or not confirm:
                raise ValueError("explicit apply and quiescence required")
        return invoke(script, [action] + (["--confirm-quiescent"] if action in ("resume", "rollback") else []))
    # Recovery and diagnostics may run from a trusted complete distribution even
    # when installed runtime cannot be used. No arbitrary executable from config.
    if action == "doctor" or action in MANAGERS:
        root = runtime_root(home, codex) if ROOT == state / "runtime" else ROOT
        script = root / "tools" / ("doctor-plus.py" if action == "doctor" else MANAGERS[action])
        if action == "capture" and any(x.split("=",1)[0] in ("--r","--ro","--roo","--root") for x in args):
            raise ValueError("capture root is fixed")
        extra = ["--root", str(state / "addons/observability")] if action == "capture" else []
        return invoke(script, [*extra, *args])
    root = runtime_root(home, codex)
    if action == "panel":
        extra = ["--source", str(root)]
        for flag, component, filename in (("--ledger","learning","learning.sqlite3"),
                                           ("--observability","observability","metrics.sqlite3")):
            directory = install.checked(state / "addons" / component)
            if install.checked(directory / filename).is_file():
                extra += [flag, str(directory)]
        return invoke(root / "tools/control-live.py", extra + list(args))
    if action == "review":
        checkout = source_root(source, codex)
        return invoke(root / "tools/control-review.py", ["--source", str(checkout), "--ledger",
                      str(state / "addons/learning"), *args])
    raise ValueError("unsupported action")


def menu():
    actions = {"1":"status","2":"install","3":"update","4":"panel","5":"doctor",
               "6":"mcp","7":"hooks","8":"capture","9":"recovery"}
    while True:
        print("\nNexoHarness | Administracion global\n"
              "1 Estado  2 Instalar  3 Actualizar  4 Control Center  5 Doctor Plus\n"
              "6 Estado MCP  7 Estado hooks  8 Estado captura  9 Recuperacion  0 Salir")
        choice = input("Seleccione: ").strip()
        if choice == "0":
            return 0
        if choice not in actions:
            continue
        action = actions[choice]
        try:
            if action in ("install","update"):
                _, codex = install.roots()
                source = input("Raiz absoluta del paquete/checkout verificado: ").strip().strip('"') if ROOT == codex/"nexo-harness/runtime" else str(ROOT)
                root = source_root(source, codex)
                print("Fuente seleccionada:", root)
                if input("Confirma origen verificado para ejecutar preview [SI/no]: ").strip() != "SI":
                    continue
                if dispatch(action, source=root):
                    continue
                if input("Aplicar cambios con Codex y otros escritores cerrados [SI/no]: ").strip() == "SI":
                    dispatch(action, source=root, apply=True, confirm=True)
            else:
                args = ["capture-status"] if action == "capture" else (["status"] if action in MANAGERS else [])
                dispatch(action, args)
        except (OSError, ValueError, KeyError, TypeError):
            print("BLOQUEADO: revise origen, integridad y operaciones pendientes.")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="action", required=True)
    sub.add_parser("menu")
    for action in CORE:
        cmd = sub.add_parser(action)
        cmd.add_argument("--source", type=Path)
        cmd.add_argument("--apply", action="store_true")
        cmd.add_argument("--confirm-quiescent", action="store_true")
    for action in (*MANAGERS, "panel", "doctor", "review"):
        cmd = sub.add_parser(action)
        # The known target script retains its own strict argument parser.
        cmd.add_argument("arguments", nargs=argparse.REMAINDER)
    # Parse known dispatch actions directly so native manager flags are preserved.
    argv = sys.argv[1:]
    try:
        if argv and argv[0] in (*MANAGERS, "panel", "doctor", "review") and len(argv)>1 and argv[1]!="--help":
            if argv[0] == "panel":
                # Only period selection is exposed; source and data roots are fixed.
                q = argparse.ArgumentParser()
                q.add_argument("--days",type=int,choices=range(1,31),default=7)
                v=q.parse_args(argv[1:])
                return dispatch("panel",["--days",str(v.days)])
            if argv[0] == "review":
                q=argparse.ArgumentParser()
                q.add_argument("--proposal",required=True)
                q.add_argument("--source",type=Path,required=True,help="verified canonical Git checkout")
                v=q.parse_args(argv[1:])
                return dispatch("review",["--proposal",v.proposal],source=v.source)
            return dispatch(argv[0], argv[1:])
        a=p.parse_args()
        if a.action=="menu":
            return menu()
        if a.action in CORE:
            return dispatch(a.action,source=a.source,apply=a.apply,confirm=a.confirm_quiescent)
        if a.action == "review":
            raise ValueError("proposal ID required")
        return dispatch(a.action, ["capture-status"] if a.action=="capture" else
                        (["status"] if a.action in MANAGERS else []))
    except (OSError,ValueError,KeyError,TypeError,EOFError):
        print("BLOCKED: verify source, installed runtime, private data and operation state.",file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        return 130


if __name__ == "__main__":
    raise SystemExit(main())
