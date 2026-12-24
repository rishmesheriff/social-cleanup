import base64
import json
import time
import unittest
from unittest.mock import patch
from archive import read_archive, make_row
from engine import Workspace

def wait(w):
    for _ in range(200):
        if w.state=="report":return
        time.sleep(.02)
    raise AssertionError("Worker timeout")

class Tests(unittest.TestCase):
    def demo(self):
        w=Workspace()
        w.start({"demo":True,"accounts":[{"network":n,"account":"@sample"} for n in ("instagram","youtube","x")],"scope":{"kinds":["comment","post","like"],"reasons":["harassment","threat","identity"]}})
        wait(w)
        return w
    def test_demo_and_approval(self):
        w=self.demo()
        self.assertEqual(len(w.rows),120)
        self.assertEqual(sum(r["state"]=="flagged" for r in w.rows),3)
        self.assertEqual(sum(r["state"]=="context" for r in w.rows),2)
        self.assertEqual(w.receipt,[])
        chosen=[r["id"] for r in w.rows if r["state"]=="flagged" and r["network"]!="youtube"]
        a=w.approve(w.run,chosen)
        w.execute(a["handle"]);wait(w)
        self.assertEqual({r["status"] for r in w.receipt},{"verified","unverified"})
        with self.assertRaises(ValueError):w.execute(a["handle"])
    def test_import_and_manual_task(self):
        data={"items":[{"type":"comment","text":"Everyone go spam their inbox.","date":"2025-01-20","url":"https://www.instagram.com/p/example/","id":"1"},{"type":"comment","text":"private","private":True},{"type":"comment","text":"wrong profile","account":"other"}]}
        file={"name":"activity.json","data":base64.b64encode(json.dumps(data).encode()).decode()}
        rows,_=read_archive(file,"instagram","@sample")
        self.assertEqual(len(rows),1)
        self.assertFalse(rows[0]["live"])
        w=Workspace();w.start({"accounts":[{"network":"instagram","account":"@sample","mode":"archive","files":[file]}],"scope":{"kinds":["comment"],"reasons":["harassment"]}});wait(w)
        a=w.approve(w.run,[w.rows[0]["id"]]);w.execute(a["handle"]);wait(w)
        self.assertEqual(w.receipt[0]["status"],"manual")
        self.assertIn("instagram-social-cleanup",w.manual_tasks()["instagram"])
    def test_stale_and_duplicate_approval(self):
        w=self.demo()
        ident=w.rows[0]["id"]
        with self.assertRaises(ValueError):w.approve("wrong",[ident])
        with self.assertRaises(ValueError):w.approve(w.run,[ident,ident])
        old=w.approve(w.run,[ident])
        w.approve(w.run,[w.rows[1]["id"]])
        with self.assertRaises(ValueError):w.execute(old["handle"])
    def test_identity_guard(self):
        from connectors import execute
        row=make_row("x","@user","post","test","2025-01-01",source_id="123",source="connected",live=True,principal="owner")
        with patch("connectors.identity",return_value=("other","@other")),patch("connectors.request") as request:
            state,_=execute(row,"token")
            self.assertEqual(state,"skipped")
            request.assert_not_called()

if __name__=="__main__":unittest.main()
