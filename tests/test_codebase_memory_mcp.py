"""Windows CI only: direct MCP stdio against isolated synthetic repositories."""
import argparse
import importlib.util
import json
import os
from pathlib import Path
import queue
import subprocess
import threading
import time

spec=importlib.util.spec_from_file_location("addon",Path(__file__).resolve().parents[1]/"tools/codebase-memory-addon.py")
addon=importlib.util.module_from_spec(spec)
spec.loader.exec_module(addon)

def require(condition,message):
    if not condition:
        raise AssertionError(message)

def git(repo,*args):
    subprocess.run(["git","-c","core.hooksPath="+str(repo/"no-hooks"),"-c","user.name=Nexo CI",
                    "-c","user.email=nexo-ci@example.invalid","-C",str(repo),*args],
                   check=True,capture_output=True,timeout=20)

def repo(parent,name,body):
    p=parent/name
    p.mkdir()
    (p/"logic.py").write_text(body,encoding="utf-8")
    (p/".gitignore").write_text("ignored.py\n",encoding="utf-8")
    (p/"ignored.py").write_text("def nexo_excluded_probe():\n    return 99\n",encoding="utf-8")
    git(p,"init","--quiet")
    git(p,"add","logic.py",".gitignore")
    git(p,"commit","--quiet","-m","synthetic fixture")
    return p

class MCP:
    def __init__(self,exe,root,scope):
        env={k:v for k,v in os.environ.items() if not k.upper().startswith("CBM_")}
        env.update(addon.environment(root,str(scope)))
        self.log=(root/"mcp-smoke.stderr").open("xb")
        self.proc=subprocess.Popen([str(exe)],cwd=scope,env=env,stdin=subprocess.PIPE,
                                   stdout=subprocess.PIPE,stderr=self.log)
        self.q=queue.Queue()
        self.seq=0
        self.reader=threading.Thread(target=self.read,daemon=True)
        self.reader.start()
    def read(self):
        try:
            while True:
                line=self.proc.stdout.readline(2*1024*1024+1)
                if not line:
                    self.q.put(None)
                    return
                if len(line)>2*1024*1024:
                    raise ValueError("oversized MCP response")
                self.q.put(json.loads(line))
        except Exception as e:
            self.q.put(e)
    def send(self,msg):
        self.proc.stdin.write((json.dumps(msg)+"\n").encode())
        self.proc.stdin.flush()
    def request(self,method,params):
        self.seq+=1
        self.send({"jsonrpc":"2.0","id":self.seq,"method":method,"params":params})
        deadline=time.monotonic()+210
        while True:
            remaining=deadline-time.monotonic()
            if remaining<=0:raise TimeoutError(method)
            try:m=self.q.get(timeout=remaining)
            except queue.Empty:raise TimeoutError(method)
            if m is None or isinstance(m,Exception):raise RuntimeError(f"MCP read failed: {m}")
            if m.get("id")!=self.seq:continue
            require("error" not in m,f"{method}: {m.get('error')}")
            return m["result"]
    def tool(self,name,args):
        started=time.monotonic()
        result=self.request("tools/call",{"name":name,"arguments":args})
        require(not result.get("isError"),f"{name} failed: {str(result)[:1800]}")
        obj=result.get("structuredContent")
        if not isinstance(obj,dict):
            obj=json.loads(result["content"][0]["text"])
        require("error" not in obj,f"{name}: {str(obj)[:1800]}")
        print(f"{name}: {time.monotonic()-started:.3f}s; {len(json.dumps(obj).encode())} JSON bytes",flush=True)
        return obj
    def close(self):
        self.proc.stdin.close()
        try:
            rc=self.proc.wait(timeout=30)
        except subprocess.TimeoutExpired:
            self.proc.kill()
            self.proc.wait(timeout=10)
            raise AssertionError("MCP frontend did not close after stdin EOF")
        finally:
            self.reader.join(timeout=3)
            self.proc.stdout.close()
            self.log.close()
        require(rc==0,f"MCP frontend exit {rc}")

def grouped_rows(graph):
    # v0.13.0 JSON is a prefix-factored table, not a flat results list.
    require(isinstance(graph,dict),"expected grouped response object")
    cols=graph.get("cols")
    groups=graph.get("groups")
    require(isinstance(cols,list) and "name" in cols and len(set(cols))==len(cols)
            and isinstance(groups,list),"unexpected grouped schema: "+str(graph)[:1200])
    for group in groups:
        prefix=group.get("qn_prefix")
        require(isinstance(prefix,str) and isinstance(group.get("rows"),list),"invalid group")
        for row in group["rows"]:
            require(isinstance(row,list) and len(row)==len(cols),"invalid row width")
            item=dict(zip(cols,row))
            require(isinstance(item["name"],str),"invalid name")
            item["qn"]=(prefix+"." if prefix else "")+item["name"]
            item["file"]=group.get("file")
            yield item

def symbol(graph,name):
    rows=list(grouped_rows(graph))
    require(graph.get("returned")==len(rows),"response row count mismatch")
    require(graph.get("has_more") is False and graph.get("truncated") is False,
            "cannot certify absence with incomplete search")
    return any(row["name"]==name and row["label"]=="Function" for row in rows)

def parser_fixture():
    observed={"cols":["name","label","lines","in","out"],
              "groups":[{"qn_prefix":"nexo-alpha.logic","file":"logic.py",
                         "rows":[["nexo_entry","Function","4-5",0,1]]}],
              "returned":1,"has_more":False,"truncated":False}
    require(symbol(observed,"nexo_entry"),"observed grouped response regression")
    require(not symbol(observed,"nexo_leaf"),"false-positive symbol")
    require(list(grouped_rows(observed))[0]["qn"]=="nexo-alpha.logic.nexo_entry","qualified name reconstruction")
    print("GROUPED_RESPONSE_FIXTURE_PASS",flush=True)

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--root",type=Path,required=True)
    ap.add_argument("--scope",type=Path,required=True)
    a=ap.parse_args()
    require(os.environ.get("GITHUB_ACTIONS")=="true","CI-only fixture")
    parser_fixture()
    require(addon.daemon_stopped(1,"daemon: not running\n\nhint: sample\n"),"stopped status contract")
    require(not addon.daemon_stopped(1,"daemon: not responding (endpoint held by pid 123)"),"muted endpoint false pass")
    require(not addon.daemon_stopped(1,"error: daemon: not running"),"generic error false pass")
    require(not addon.daemon_stopped(0,"daemon: active (session-managed)"),"active daemon false pass")
    print("DAEMON_STATUS_FIXTURE_PASS",flush=True)
    root=addon.safe(a.root)
    scope=addon.safe(a.scope)
    require(scope.is_dir() and not any(scope.iterdir()),"exclusive empty fixture scope required")
    p=repo(scope,"alpha","def nexo_leaf(value):\n    return value+1\n\ndef nexo_entry(value):\n    return nexo_leaf(value)\n")
    q=repo(scope,"beta","def nexo_beta(value):\n    return value*2\n")
    exe=addon.verified(root)
    client=MCP(exe,root,scope)
    primary=None
    try:
        hello=client.request("initialize",{"protocolVersion":"2025-11-25","capabilities":{},
                    "clientInfo":{"name":"nexo-synthetic-ci","version":"0.1.0"}})
        require(hello["serverInfo"]["name"]=="codebase-memory-mcp","unexpected server")
        client.send({"jsonrpc":"2.0","method":"notifications/initialized"})
        tools=client.request("tools/list",{})
        names={t["name"] for t in tools["tools"]}
        require(set(addon.TOOLS)<=names,"configured MCP tools not all exposed: "+str(set(addon.TOOLS)-names))
        print("MCP_INITIALIZE_TOOLS_PASS",flush=True)
        def index(path,name):
            z=client.tool("index_repository",{"repo_path":str(path),"name":name,"mode":"fast",
                                              "persistence":False,"doc_candidates":False,"async":False})
            require(z.get("status")=="indexed","index not accepted: "+str(z)[:2000])
            return z
        index(p,"nexo-alpha")
        index(q,"nexo-beta")
        projects=client.tool("list_projects",{"format":"json","detail":"identity","limit":10})
        require({x["name"] for x in projects["projects"]}=={"nexo-alpha","nexo-beta"},"unexpected project identities")
        def search(project,name):
            return client.tool("search_graph",{"project":project,"name_pattern":"^"+name+"$",
                                               "label":"Function","format":"json","limit":10})
        hit=search("nexo-alpha","nexo_entry")
        require(symbol(hit,"nexo_entry"),"entry symbol missing: "+str(hit)[:2000])
        require(symbol(search("nexo-beta","nexo_beta"),"nexo_beta"),"beta symbol missing")
        require(not symbol(search("nexo-alpha","nexo_beta"),"nexo_beta"),"cross-project leak")
        require(not symbol(search("nexo-alpha","nexo_excluded_probe"),"nexo_excluded_probe"),"ignored file indexed")
        trace=client.tool("trace_path",{"project":"nexo-alpha","function_name":"nexo_entry",
                                      "direction":"outbound","depth":1,"limit":10,"format":"json"})
        require(any(x["qn"]=="nexo-alpha.logic.nexo_leaf" and x["hop"]==1
                    for x in grouped_rows(trace["callees"])),"expected direct callee missing: "+str(trace)[:2000])
        status=client.tool("index_status",{"project":"nexo-alpha","format":"json"})
        require(status.get("nodes",0)>0 and status.get("edges",0)>0,"empty index")
        require(status.get("watch",{}).get("watched") is False,"watcher unexpectedly active or unknown")
        # A scope violation must not create a third index. Use an empty directory
        # outside the permitted scope, never a real repository.
        outside=scope.parent/(scope.name+"-outside")
        outside.mkdir()
        rejected=client.request("tools/call",{"name":"index_repository","arguments":{
                    "repo_path":str(outside),"name":"nexo-outside","mode":"fast","persistence":False}})
        require(rejected.get("isError") is True and "outside the allowed root" in json.dumps(rejected),
                "outside scope rejection not established: "+str(rejected)[:1200])
        (p/"logic.py").write_text("def nexo_leaf(value):\n    return value+1\n\ndef nexo_changed(value):\n    return nexo_leaf(value)\n",encoding="utf-8")
        git(p,"add","logic.py")
        git(p,"commit","--quiet","-m","synthetic update")
        index(p,"nexo-alpha")
        require(symbol(search("nexo-alpha","nexo_changed"),"nexo_changed"),"refresh missing new symbol")
        require(not symbol(search("nexo-alpha","nexo_entry"),"nexo_entry"),"stale symbol retained")
        require(not (p/".codebase-memory").exists() and not (q/".codebase-memory").exists(),
                "unexpected repository graph artifact")
        print("MCP_GRAPH_PASS",flush=True)
    except BaseException as e:
        primary=e
        raise
    finally:
        try:client.close()
        except Exception:
            if primary is None:raise
            print("MCP cleanup also failed",flush=True)
    print("MCP_FRONTEND_CLOSE_PASS",flush=True)
    # Check only own pinned daemon environment, never terminate another process.
    print(addon.run(root,str(scope),exe,"daemon","status",diagnostic=True),flush=True)
    print("DAEMON_SHUTDOWN_PASS",flush=True)
    print("SMOKE_PASS",flush=True)

if __name__=="__main__":main()
