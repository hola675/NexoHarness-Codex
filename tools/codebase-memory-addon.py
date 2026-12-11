#!/usr/bin/env python3
"""Acquire only the pinned CBM Windows binary, no third-party installer."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import platform
import shutil
import stat
import subprocess
import sys
import urllib.request
import zipfile

VERSION="0.13.0"
URL="https://github.com/DeusData/codebase-memory-mcp/releases/download/v0.13.0/codebase-memory-mcp-windows-amd64.zip"
DIGEST="8b73424bf60e94f74ab8a87476d69f999c6285400ef9e3e42cf391e7ad5f5f1e"
SIZE=50189003
EXE_BYTES=352054272
EXE_DIGEST="cff0f3e761b3ac63200447f3673be7f087de87393c0e671978b22efb3ecc68dd"
ROOT=Path(os.environ.get("CODEX_HOME",str(Path.home()/".codex")))/"nexo-harness/addons/codebase-memory"
TOOLS=["index_repository","index_status","check_index_coverage","list_projects","search_graph","search_code","get_code_snippet","get_file_outline","get_architecture","trace_path","query_graph"]
CONFIG={"auto_index":"false","auto_watch":"false","watcher_enabled":"false","ui_enabled":"false","install_hooks":"false","index_max_files":"20000","index_max_source_mb":"256","index_max_rss_mb":"1024","index_max_duration_seconds":"180"}

def safe(p):
    p=Path(os.path.abspath(p))
    for q in (p,*p.parents):
        try:s=q.lstat()
        except FileNotFoundError:continue
        if stat.S_ISLNK(s.st_mode) or getattr(s,"st_file_attributes",0)&0x400:
            raise ValueError("reparse point")
    return p

def digest(p):
    with p.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()

def put(p,data):
    with p.open("x",encoding="utf-8") as f:json.dump(data,f,indent=2)

def acquire(root):
    if sys.platform!="win32" or platform.machine().lower() not in ("amd64","x86_64"):
        raise ValueError("only Windows x64 release selected")
    root.parent.mkdir(parents=True,exist_ok=True)
    root.mkdir(exist_ok=False)
    archive=root/"release.zip"
    with urllib.request.urlopen(URL,timeout=60) as response,archive.open("xb") as f:
        total=0
        while chunk:=response.read(1024*1024):
            total+=len(chunk)
            if total>SIZE:raise ValueError("archive exceeds pinned size")
            f.write(chunk)
    if total!=SIZE:raise ValueError(f"archive size mismatch: received {total}, expected {SIZE}")
    observed=digest(archive)
    if observed!=DIGEST:raise ValueError(f"archive digest mismatch: received {observed}, expected {DIGEST}")
    print("ARCHIVE_INTEGRITY_PASS",file=sys.stderr)
    with zipfile.ZipFile(archive) as z:
        candidates=[x for x in z.infolist() if not x.is_dir() and x.filename.replace("\\","/").split("/")[-1]=="codebase-memory-mcp.exe"]
        if len(candidates)!=1:raise ValueError(f"unexpected executable layout: {len(candidates)} matching members")
        size=candidates[0].file_size
        print(f"PINNED_EXECUTABLE_BYTES={size}",file=sys.stderr)
        if size!=EXE_BYTES:raise ValueError(f"unexpected executable layout: {size} expanded bytes differs from pinned size")
        if shutil.disk_usage(root).free < size+128*1024*1024:raise ValueError("insufficient disk space for verified binary and cache")
        # No extractall; ignore installers, UI assets and executable siblings.
        exe=root/"codebase-memory-mcp.exe"
        with z.open(candidates[0]) as source,exe.open("xb") as target:shutil.copyfileobj(source,target)
        for name in ("LICENSE","THIRD_PARTY_NOTICES.md"):
            member=z.getinfo(name)
            if member.file_size>1024*1024:raise ValueError("license notice unexpectedly large")
            with z.open(member) as source,(root/name).open("xb") as target:shutil.copyfileobj(source,target)
    if exe.stat().st_size!=EXE_BYTES or digest(exe)!=EXE_DIGEST:raise ValueError("managed artifact executable digest mismatch")
    # Native cache validation/creation owns its permissions; do not pre-create it.
    (root/"runtime").mkdir()
    put(root/"installed.json",{"version":VERSION,"archive_sha256":DIGEST,"binary_sha256":digest(exe),"binary_bytes":size,"runtime":"NOT_RUN"})
    return {"status":"ACQUIRED","version":VERSION,"archive_sha256":DIGEST,"binary_sha256":digest(exe),"binary_bytes":size}

def verified(root):
    m=json.loads(safe(root/"installed.json").read_text(encoding="utf-8"))
    exe=safe(root/"codebase-memory-mcp.exe")
    if m.get("version")!=VERSION or m.get("archive_sha256")!=DIGEST or digest(safe(root/"release.zip"))!=DIGEST or m.get("binary_sha256")!=EXE_DIGEST or exe.stat().st_size!=EXE_BYTES or digest(exe)!=EXE_DIGEST:
        raise ValueError("managed artifact drift")
    return exe

def approved_scope(s):
    p=safe(Path(s))
    if not p.is_dir() or p.parent==p or p==Path.home().resolve():
        raise ValueError("scope must be a specific approved directory, not home or drive")
    return str(p)

def environment(root,scope):
    return {"CBM_CACHE_DIR":str(safe(root/"cache")),"CBM_RUNTIME_DIR":str(safe(root/"runtime")),"CBM_ALLOWED_ROOT":scope,"CBM_WORKERS":"2","CBM_DIAGNOSTICS":"false"}

def daemon_stopped(returncode,stdout):
    # v0.13.0 main.c returns EXIT_FAILURE for an absent daemon; an
    # unresponsive endpoint has a distinct message and must not pass.
    lines=[line.strip() for line in stdout.splitlines() if line.strip()]
    return returncode==1 and bool(lines) and lines[0]=="daemon: not running" and all(line.startswith("hint: ") for line in lines[1:])

def run(root,scope,exe,*args,diagnostic=False):
    env={k:v for k,v in os.environ.items() if not k.upper().startswith("CBM_")}
    env.update(environment(root,scope))
    # Regular files avoid inherited pipe handles from a detached coordinator.
    import tempfile
    with tempfile.TemporaryFile(dir=root) as stdout, tempfile.TemporaryFile(dir=root) as stderr:
        out=subprocess.run([str(exe),*args],env=env,cwd=scope,stdin=subprocess.DEVNULL,
                           stdout=stdout,stderr=stderr,timeout=210)
        stdout.seek(0)
        result=stdout.read(16001).decode("utf-8",errors="replace")
        if out.returncode and diagnostic:
            stderr.seek(0)
            print("SYNTHETIC CI diagnostic: "+stderr.read(4000).decode("utf-8",errors="replace"),file=sys.stderr)
            print("SYNTHETIC CI stdout: "+result[:2000],file=sys.stderr)
    if len(result)>16000:raise ValueError("CBM command failed: output exceeds bounded result")
    if args==("daemon","status"):
        if daemon_stopped(out.returncode,result):return result
        raise ValueError("CBM command failed: daemon status did not confirm shutdown (exit "+str(out.returncode)+")")
    if out.returncode:raise ValueError("CBM command failed: "+" ".join(args[:3])+" (exit "+str(out.returncode)+")")
    return result

def configure(root,scope,diagnostic=False):
    exe=verified(root)
    if not (root/"runtime").is_dir():raise ValueError("managed artifact runtime directory missing")
    for k,v in CONFIG.items():
        run(root,scope,exe,"config","set",k,v,diagnostic=diagnostic)
    for k,v in CONFIG.items():
        out=run(root,scope,exe,"config","get",k,diagnostic=diagnostic)
        # Output format may vary; require value as token, not substring.
        import re
        if not re.search(r"(?<![a-zA-Z0-9])"+re.escape(v)+r"(?![a-zA-Z0-9])",out,re.I):
            raise ValueError("setting not confirmed: "+k)
    return {"status":"CONFIGURED","settings":CONFIG}

def fragment(root,scope):
    exe=verified(root)
    # Proposal only, not automatically applied to config.toml.
    return {"mcp_servers":{"nexo-codebase-memory":{"command":str(exe),"args":[],
            "env":environment(root,scope),"enabled_tools":TOOLS,
            "enabled":False,"startup_timeout_sec":30,"tool_timeout_sec":210}}}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--root",type=Path,default=ROOT)
    s=p.add_subparsers(dest="action",required=True)
    s.add_parser("acquire")
    s.add_parser("status")
    for name in ("configure","fragment"):
        t=s.add_parser(name);t.add_argument("--scope",required=True)
    p.add_argument("--synthetic-ci-diagnostic",action="store_true")
    a=p.parse_args();root=safe(a.root)
    if a.synthetic_ci_diagnostic and os.environ.get("GITHUB_ACTIONS")!="true":
        p.error("synthetic diagnostics restricted to CI")
    try:
        if a.action=="acquire":out=acquire(root)
        elif a.action=="status":out={"status":"VERIFIED","binary_sha256":digest(verified(root))}
        else:
            scope=approved_scope(a.scope)
            out=configure(root,scope,a.synthetic_ci_diagnostic) if a.action=="configure" else fragment(root,scope)
        print(json.dumps(out,indent=2))
    except ValueError as e:
        # Only our fixed diagnostic strings and public archive size/digest values.
        msg=str(e)
        prefixes=("archive ","unexpected executable layout","license notice","only Windows","reparse point","scope must","managed artifact","CBM command failed:","setting not confirmed:","insufficient disk space")
        print("BLOCKED: "+(msg if msg.startswith(prefixes) else "invalid configuration or data"),file=sys.stderr)
        raise SystemExit(1)
    except (OSError,KeyError,zipfile.BadZipFile,subprocess.SubprocessError) as e:
        print("BLOCKED: "+type(e).__name__,file=sys.stderr);raise SystemExit(1)

if __name__=="__main__":main()
