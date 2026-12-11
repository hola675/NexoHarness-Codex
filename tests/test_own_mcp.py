"""Synthetic exact-byte and global MCP management checks."""
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("nexo_mcp", ROOT/"tools/manage-own-mcp.py")
m = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(m)


class McpTests(unittest.TestCase):
    def test_exact_round_trip_and_foreign_tables(self):
        raw = b'# personal\r\nmodel = "original"\r\n[agents]\r\nmax_concurrent_threads_per_session = 4\r\n[mcp_servers.external]\r\nurl = "https://example.invalid"\r\n'
        name, learning = m.NAMES
        config = {"command":"C:/Python/python.exe","args":["-B","D:/Prueba/á.py"],"enabled":False}
        a = m.plan_change(raw,name,"register",config)
        b = m.plan_change(a,learning,"register",config)
        self.assertEqual(m.table_status(b,name),"MANAGED_DISABLED")
        c = m.plan_change(b,name,"enable",dict(config,enabled=True))
        self.assertEqual(m.table_status(c,name),"MANAGED_ENABLED")
        self.assertEqual(m.plan_change(c,name,"disable"),b)
        self.assertEqual(m.plan_change(m.plan_change(c,name,"remove"),learning,"remove"),raw)
        self.assertEqual(m.plan_change(b,name,"register",config),b)

    def test_unowned_or_drift_is_refused(self):
        name=m.NAMES[0]
        raw=b'[mcp_servers.nexo-context-output]\nenabled=false\n'
        cfg={"command":"python","args":[],"enabled":False}
        self.assertEqual(m.table_status(raw,name),"UNOWNED_CONFLICT")
        with self.assertRaises(ValueError):
            m.plan_change(raw,name,"register",cfg)
        managed=m.plan_change(b'# empty\n',name,"register",cfg)
        edited=managed.replace(b'command = "python"',b'command = "other"')
        self.assertEqual(m.table_status(edited,name),"DRIFT_OR_AMBIGUOUS")
        with self.assertRaises(ValueError):
            m.plan_change(edited,name,"remove")

    def test_private_backup_rejects_broad_acl_before_data(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d).resolve()/"recovery"
            root.mkdir(mode=0o700)
            m.require_private_acl(root)
            if os.name == "nt":
                p=subprocess.run(["icacls",str(root),"/grant","*S-1-1-0:(RX)"],
                                 capture_output=True,timeout=15)
                self.assertEqual(p.returncode,0,p.stderr)
            else:
                root.chmod(0o755)
            with self.assertRaises(ValueError):
                m.write_private_config(root/"sensitive.bak",b"synthetic secret")
            self.assertFalse((root/"sensitive.bak").exists())

    def test_replacement_preserves_active_permissions(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d).resolve()
            target=root/"config.toml"
            target.write_bytes(b"old")
            stage=m.private_config_dir(root)
            if os.name == "nt":
                p=subprocess.run(["icacls",str(target),"/grant","*S-1-1-0:(RX)"],
                                 capture_output=True,timeout=15)
                self.assertEqual(p.returncode,0,p.stderr)
                # Independent Windows oracle: serialize the DACL from the file
                # security descriptor, without loading the PowerShell Security module.
                import ctypes
                from ctypes import wintypes as w
                adv = ctypes.WinDLL("advapi32", use_last_error=True)
                kernel = ctypes.WinDLL("kernel32", use_last_error=True)
                get = adv.GetFileSecurityW
                get.argtypes = [w.LPCWSTR, w.DWORD, ctypes.c_void_p, w.DWORD,
                                ctypes.POINTER(w.DWORD)]
                get.restype = w.BOOL
                convert = adv.ConvertSecurityDescriptorToStringSecurityDescriptorW
                convert.argtypes = [ctypes.c_void_p, w.DWORD, w.DWORD,
                                    ctypes.POINTER(ctypes.c_void_p), ctypes.POINTER(w.DWORD)]
                convert.restype = w.BOOL
                free = kernel.LocalFree
                free.argtypes = [ctypes.c_void_p]
                free.restype = ctypes.c_void_p
                def acl():
                    size = w.DWORD()
                    get(str(target), 4, None, 0, ctypes.byref(size))
                    if not 0 < size.value <= 65536:
                        raise ctypes.WinError(ctypes.get_last_error())
                    sd = ctypes.create_string_buffer(size.value)
                    if not get(str(target), 4, sd, size, ctypes.byref(size)):
                        raise ctypes.WinError(ctypes.get_last_error())
                    result = ctypes.c_void_p()
                    if not convert(sd, 1, 4, ctypes.byref(result), None):
                        raise ctypes.WinError(ctypes.get_last_error())
                    try:
                        return ctypes.wstring_at(result)
                    finally:
                        free(result)
            else:
                target.chmod(0o640)
                def acl():
                    return target.stat().st_mode & 0o777
            before=acl()
            m.publish(target,b"old",b"new","a"*32,stage)
            self.assertEqual(target.read_bytes(),b"new")
            self.assertEqual(acl(),before)
            self.assertEqual(list(stage.iterdir()),[])

    def test_global_release_register_enable_disable_remove(self):
        with tempfile.TemporaryDirectory() as d:
            home=Path(d).resolve()
            codex=home/".codex"
            env=dict(os.environ,HOME=str(home),USERPROFILE=str(home),CODEX_HOME=str(codex))
            install=subprocess.run([sys.executable,"-B",str(ROOT/"tools/install-codex-global.py"),"install"],
                                   env=env,capture_output=True,timeout=60)
            self.assertEqual(install.returncode,0,install.stderr)
            config=codex/"config.toml"
            config.write_bytes(config.read_bytes()+b'\n# user edit preserved\n')
            original=config.read_bytes()
            with patch.object(m.install,"roots",return_value=(home,codex)):
                def apply(action,name=None,**kwargs):
                    p=m.run(action,name,**kwargs)
                    if p["status"]=="UNCHANGED":
                        return p
                    self.assertEqual(p["status"],"PREVIEW")
                    return m.run(action,name,True,p["config_sha256"],p["manifest_sha256"],True,True,**kwargs)
                with self.assertRaises(ValueError):
                    m.run("register",m.NAMES[0])
                p=m.run("release-config")
                self.assertTrue(p["prior_config_drift"])
                self.assertEqual(apply("release-config")["status"],"UPDATED")
                self.assertEqual(config.read_bytes(),original)
                name,learning=m.NAMES
                registered=apply("register",name)
                self.assertEqual(registered["status"],"UPDATED")
                self.assertEqual(registered["backup_scope"],"private-configuration")
                backup=codex/"nexo-harness/recovery/configuration"/registered["backup"]
                self.assertEqual(backup.read_bytes(),original)
                m.require_private_acl(backup)
                self.assertFalse((codex/"nexo-harness"/registered["backup"]).exists())
                with self.assertRaises(ValueError):
                    m.run("enable",name)
                (codex/"nexo-harness/artifacts/context-output").mkdir(parents=True)
                p=m.run("enable",name)
                with self.assertRaises(ValueError):
                    m.run("enable",name,True,"0"*64,p["manifest_sha256"],True,True)
                apply("enable",name)
                self.assertEqual(m.run("status")["servers"][name],"MANAGED_ENABLED")
                apply("disable",name)
                apply("register",learning)
                with self.assertRaises(ValueError):
                    m.run("enable",learning)
                apply("remove",learning)
                apply("remove",name)
                self.assertEqual(config.read_bytes(),original)
                lock=codex/"nexo-harness/mcp-config.lock"
                lock.write_bytes(b"pending")
                self.assertEqual(m.run("status")["status"],"INTERRUPTED_OR_BUSY")
                with self.assertRaises(ValueError):
                    m.run("register",name)
                lock.unlink()
            result=subprocess.run([sys.executable,"-B",str(ROOT/"tools/install-codex-global.py"),"remove"],
                                  env=env,capture_output=True,timeout=60)
            self.assertEqual(result.returncode,0,result.stderr)
            self.assertEqual(config.read_bytes(),original)


if __name__=="__main__":
    unittest.main()
