import importlib.util
from pathlib import Path
import tempfile
import unittest

spec=importlib.util.spec_from_file_location("learning",Path(__file__).resolve().parents[1]/"tools/learning-ledger.py")
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)

class LearningTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name).resolve()/"learning"
        m.init(self.root)
        self.obj={"role":"veritas","kind":"failure","target":"mcp-verification",
                  "lesson":"Interpret exit codes using the pinned native command contract.",
                  "evidence":"fixture:daemon-status"}
    def test_add_duplicate(self):
        a=m.add(self.root,self.obj)
        self.assertEqual(a["status"],"ADDED")
        self.assertEqual(m.add(self.root,self.obj)["status"],"DUPLICATE")
        self.assertEqual(m.report(self.root)["counts"],{"open":1})
    def test_transitions(self):
        i=m.add(self.root,self.obj)["id"]
        with self.assertRaises(ValueError):m.review(self.root,i,"resolved","test:skip")
        for state in ("validated","proposed","resolved"):
            m.review(self.root,i,state,"test:review")
        self.assertEqual(m.report(self.root,"resolved")["counts"],{"resolved":1})
        with self.assertRaises(ValueError):m.review(self.root,i,"open","test:reopen")
    def test_privacy_contract(self):
        for obj in (dict(self.obj,raw_prompt="private"),dict(self.obj,lesson="This is a path C:\\Users\\example"),dict(self.obj,evidence="https://example.com"),dict(self.obj,lesson="first line\nsecond line")):
            with self.assertRaises(ValueError):m.add(self.root,obj)
        self.assertEqual(m.report(self.root)["counts"],{})
    def test_exclusive_init(self):
        with self.assertRaises(FileExistsError):m.init(self.root)
    def test_report_limit(self):
        for i in range(3):m.add(self.root,dict(self.obj,evidence=f"fixture:case-{i}"))
        self.assertEqual(len(m.report(self.root,limit=2)["observations"]),2)
        self.assertEqual(m.report(self.root)["counts"],{"open":3})
if __name__=="__main__":unittest.main()
