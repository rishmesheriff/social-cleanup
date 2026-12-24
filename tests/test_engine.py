import base64
import json
import time
import unittest
from archive import read_archive
from engine import Workspace, task_prompt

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
        w.confirm(a["handle"])
        self.assertEqual({r["status"] for r in w.receipt},{"verified","unverified"})
        with self.assertRaises(ValueError):w.confirm(a["handle"])
    def test_import_and_skill_receipt(self):
        data={"items":[{"type":"comment","text":"Everyone go spam their inbox.","date":"2025-01-20","url":"https://www.instagram.com/p/example/","id":"1"},{"type":"comment","text":"private","private":True},{"type":"comment","text":"wrong profile","account":"other"}]}
        file={"name":"activity.json","data":base64.b64encode(json.dumps(data).encode()).decode()}
        rows,_=read_archive(file,"instagram","@sample")
        self.assertEqual(len(rows),1)
        w=Workspace();w.start({"accounts":[{"network":"instagram","account":"@sample","files":[file]}],"scope":{"kinds":["comment"],"reasons":["harassment"]}});wait(w)
        a=w.approve(w.run,[w.rows[0]["id"]]);w.confirm(a["handle"])
        self.assertEqual(w.receipt[0]["status"],"pending")
        task=w.pending_tasks()[0]
        self.assertIn("instagram-social-cleanup",task["task"])
        receipt=dict(format="social-cleanup-receipt-v1",task_id=task["id"],network="instagram",account="@sample",
                     results=[{"id":"unapproved","status":"verified","detail":"Test evidence"}])
        with self.assertRaises(ValueError):w.import_receipt(receipt)
        self.assertEqual(w.receipt[0]["status"],"pending")
        receipt["results"][0]["id"]=w.rows[0]["id"]
        w.import_receipt(receipt)
        self.assertEqual(w.receipt[0]["source"],"skill receipt")
        self.assertEqual(w.receipt[0]["status"],"verified")
        self.assertFalse(w.pending_tasks())
        with self.assertRaises(ValueError):w.import_receipt(receipt)
    def test_stale_and_duplicate_approval(self):
        w=self.demo()
        ident=w.rows[0]["id"]
        with self.assertRaises(ValueError):w.approve("wrong",[ident])
        with self.assertRaises(ValueError):w.approve(w.run,[ident,ident])
        old=w.approve(w.run,[ident])
        w.approve(w.run,[w.rows[1]["id"]])
        with self.assertRaises(ValueError):w.confirm(old["handle"])
    def test_screen_only_tasks_for_every_platform(self):
        for network in ("instagram","x","youtube"):
            task=task_prompt(network,"@demo",{"kinds":["comment"]})
            self.assertIn("visible menus, buttons and pages",task)
            self.assertIn("Do not use APIs",task)
            self.assertIn("social-cleanup-scan-v1",task)
            self.assertIn(network+"-social-cleanup",task)

    def test_screen_report_rejects_wrong_account(self):
        data={"format":"social-cleanup-scan-v1","network":"x","account":"@wrong","items":[{"type":"comment","text":"sample"}]}
        file={"name":"x-scan.json","data":base64.b64encode(json.dumps(data).encode()).decode()}
        rows,notes=read_archive(file,"x","@correct")
        self.assertEqual(rows,[])
        self.assertIn("for this account",notes[0])

if __name__=="__main__":unittest.main()
