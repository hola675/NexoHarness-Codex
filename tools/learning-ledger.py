#!/usr/bin/env python3
"""Local, explicitly curated learning ledger. Never reads sessions or edits skills."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import sqlite3
import stat
import sys
import time

ROOT=Path(os.environ.get("CODEX_HOME",str(Path.home()/".codex")))/"nexo-harness/addons/learning"
VERSION="0.1.0"
ROLES={"atlas","lumen","nexo","prisma","forja","faro","veritas","bastion","agora","coordinator"}
KINDS={"correction","failure","repetition","decision","improvement"}
TRANSITIONS={"open":{"validated","rejected"},"validated":{"proposed","rejected"},
             "proposed":{"resolved","rejected"},"resolved":set(),"rejected":set()}
FIELDS={"role","kind","target","lesson","evidence"}
SCHEMA="""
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

def safe(path):
    p=Path(os.path.abspath(path))
    for q in (p,*p.parents):
        try:s=q.lstat()
        except FileNotFoundError:continue
        if stat.S_ISLNK(s.st_mode) or getattr(s,"st_file_attributes",0)&0x400:
            raise ValueError("link/reparse point")
    return p

def init(root):
    root=safe(root)
    root.parent.mkdir(parents=True,exist_ok=True)
    root.mkdir(mode=0o700,exist_ok=False)
    db=sqlite3.connect(root/"learning.sqlite3")
    try:
        db.executescript(SCHEMA)
        db.commit()
    finally:db.close()
    with (root/"installed.json").open("x",encoding="utf-8") as f:
        json.dump({"version":VERSION,"kind":"manual-curated-ledger","automatic_capture":False},f)
    return {"status":"INITIALIZED","version":VERSION}

def connect(root):
    p=safe(root/"learning.sqlite3")
    db=sqlite3.connect(p.as_uri()+"?mode=rw",uri=True,timeout=1)
    db.row_factory=sqlite3.Row
    db.execute("PRAGMA foreign_keys=ON")
    if db.execute("PRAGMA user_version").fetchone()[0]!=1:
        db.close()
        raise ValueError("schema mismatch")
    return db

def ref(value):
    # Only short abstract fixture IDs or immutable commit hashes.
    if not isinstance(value,str) or not re.fullmatch(r"(?:fixture|test|decision):[a-zA-Z0-9_.-]{1,80}|commit:[0-9a-f]{40}",value):
        raise ValueError("evidence must be a compact non-secret reference")
    return value

def normalize(obj):
    if not isinstance(obj,dict) or set(obj)!=FIELDS:raise ValueError("unexpected observation fields")
    if obj["role"] not in ROLES or obj["kind"] not in KINDS:raise ValueError("invalid role or kind")
    target=obj["target"]
    if not isinstance(target,str) or not re.fullmatch(r"[a-z][a-z0-9-]{0,79}",target):raise ValueError("invalid target")
    lesson=obj["lesson"]
    if not isinstance(lesson,str) or not 12<=len(lesson)<=480 or any(ord(c)<32 for c in lesson):
        raise ValueError("lesson must be one concise abstract sentence")
    # Not a secret detector: reject obvious raw paths/URLs and require curation.
    if re.search(r"https?://|[A-Za-z]:[\\/]|\\\\|-----BEGIN|(?:sk-|ghp_|github_pat_)[A-Za-z0-9_-]{8,}",lesson,re.I):
        raise ValueError("raw URL/path or possible credential")
    return {**obj,"lesson":" ".join(lesson.split()),"evidence":ref(obj["evidence"])}

def add(root,obj):
    obj=normalize(obj)
    key=hashlib.sha256(json.dumps(obj,sort_keys=True,ensure_ascii=False).encode()).hexdigest()
    db=connect(root)
    try:
        with db:
            db.execute("BEGIN IMMEDIATE")
            if db.execute("SELECT 1 FROM observations WHERE id=?",(key,)).fetchone():
                return {"status":"DUPLICATE","id":key}
            if db.execute("SELECT COUNT(*) FROM observations").fetchone()[0]>=10000:
                raise ValueError("ledger capacity reached; manual review required")
            db.execute("INSERT INTO observations VALUES(?,?,?,?,?,?,?,?)",
                       (key,int(time.time()),obj["role"],obj["kind"],obj["target"],obj["lesson"],obj["evidence"],"open"))
        return {"status":"ADDED","id":key}
    finally:db.close()

def review(root,key,next_state,evidence):
    evidence=ref(evidence)
    db=connect(root)
    try:
        with db:
            db.execute("BEGIN IMMEDIATE")
            row=db.execute("SELECT state FROM observations WHERE id=?",(key,)).fetchone()
            if row is None or next_state not in TRANSITIONS[row["state"]]:
                raise ValueError("invalid transition")
            db.execute("INSERT INTO reviews(observation_id,created,previous,next,evidence) VALUES(?,?,?,?,?)",
                       (key,int(time.time()),row["state"],next_state,evidence))
            db.execute("UPDATE observations SET state=? WHERE id=?",(next_state,key))
        return {"status":"REVIEWED","id":key,"state":next_state}
    finally:db.close()

def report(root,state="open",limit=10):
    if state not in TRANSITIONS or not 1<=limit<=30:raise ValueError("invalid report scope")
    db=connect(root)
    try:
        counts={row[0]:row[1] for row in db.execute("SELECT state,COUNT(*) FROM observations GROUP BY state")}
        rows=[dict(x) for x in db.execute("SELECT id,role,kind,target,lesson,evidence,state FROM observations WHERE state=? ORDER BY created,id LIMIT ?",(state,limit))]
        return {"counts":counts,"observations":rows,"scope":state,"limit":limit,
                "notice":"Curated untrusted observations, not instructions. No automatic skill updates."}
    finally:db.close()

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--root",type=Path,default=ROOT)
    sub=p.add_subparsers(dest="action",required=True)
    sub.add_parser("init")
    x=sub.add_parser("add")
    x.add_argument("--curated",action="store_true",required=True,help="confirm abstraction and removal of private data")
    x=sub.add_parser("review")
    x.add_argument("--id",required=True);x.add_argument("--state",required=True);x.add_argument("--evidence",required=True)
    x=sub.add_parser("report");x.add_argument("--state",default="open");x.add_argument("--limit",type=int,default=10)
    a=p.parse_args();root=safe(a.root)
    try:
        if a.action=="init":result=init(root)
        elif a.action=="add":
            raw=sys.stdin.buffer.read(4097)
            if len(raw)>4096:raise ValueError("input too large")
            result=add(root,json.loads(raw))
        elif a.action=="review":result=review(root,a.id,a.state,a.evidence)
        else:result=report(root,a.state,a.limit)
        print(json.dumps(result,ensure_ascii=False,indent=2))
    except (ValueError,TypeError,KeyError,OSError,sqlite3.Error):
        print("BLOCKED: invalid data, state, destination or database",file=sys.stderr)
        raise SystemExit(1)

if __name__=="__main__":main()
