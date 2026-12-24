import base64
import json
import time
import unittest
from archive import read_archive, safe_link
from engine import Workspace, prepare_scan_task, task_prompt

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
        with self.assertRaises(ValueError):w.import_receipt(receipt)
        w.change_task(task["id"],"begin")
        with self.assertRaises(ValueError):w.change_task(task["id"],"cancel")
        w.import_receipt(receipt)
        self.assertEqual(w.receipt[0]["source"],"skill receipt")
        self.assertEqual(w.receipt[0]["status"],"verified")
        self.assertFalse(w.pending_tasks())
        with self.assertRaises(ValueError):w.import_receipt(receipt)
    def test_festival_and_address_detection(self):
        from catalog import review
        self.assertEqual(review("2025 Texas Street Food Festival", ["privacy"])[0],"keep")
        self.assertEqual(review("Visit 123 Texas Street", ["privacy"])[0],"flagged")

    def test_screen_flow(self):
        w=Workspace()
        accounts=[dict(network="facebook",account="first",kinds=["like"]),
                  dict(network="threads",account="second",kinds=["comment"])]
        scope=dict(kinds=["post"],reasons=["harassment"])
        result=w.begin_screen_scan(dict(accounts=accounts,scope=scope))
        self.assertEqual(result["snapshot"]["state"],"collecting")
        self.assertEqual([a["kinds"] for a in result["accounts"]],[["like"],["comment"]])
        report=dict(format="social-cleanup-scan-v1",scan_id=w.run,network="facebook",account="first",
                    coverage=["Visible likes only"],items=[dict(type="like",text="sample",source_id="1"),
                                                         dict(type="post",text="out of scope")])
        with self.assertRaises(ValueError):w.return_screen_scan("old","facebook",report)
        with self.assertRaises(ValueError):w.return_screen_scan(w.run,"threads",report)
        with self.assertRaises(ValueError):w.return_screen_scan(w.run,"facebook",{**report,"account":"other"})
        with self.assertRaises(ValueError):w.return_screen_scan(w.run,"facebook",dict(report,scan_id="old"))
        w.return_screen_scan(w.run,"facebook",report)
        with self.assertRaises(ValueError):w.return_screen_scan(w.run,"facebook",report)
        self.assertEqual(len(w.rows),1)
        self.assertEqual(w.active_scan_task()["accounts"][0]["network"],"threads")
        with self.assertRaises(ValueError):w.approve(w.run,[w.rows[0]["id"]])
        comments=[dict(type="comment",text="Thanks",context=parent) for parent in ("One","Two","One")]
        w.return_screen_scan(w.run,"threads",dict(report,network="threads",account="second",items=comments))
        self.assertEqual(w.state,"report")
        self.assertEqual(len(w.rows),3)
        self.assertEqual(w.receipt,[])
        self.assertFalse(w.pending_tasks())
        approved=w.approve(w.run,[w.rows[0]["id"]])
        w.confirm(approved["handle"])
        task=w.pending_tasks()[0]
        with self.assertRaises(ValueError):w.begin_screen_scan(dict(accounts=accounts,scope=scope))
        restored=w.change_task(task["id"],"cancel")
        self.assertEqual(restored["items"],[w.rows[0]["id"]])
        self.assertFalse(w.pending_tasks())
        with self.assertRaises(ValueError):w.change_task(task["id"],"begin")
        w.approve(w.run,restored["items"])

    def test_stop_screen_scan_and_reject_late_result(self):
        w=Workspace()
        w.begin_screen_scan(dict(accounts=[dict(network="facebook",account="first"),
                                           dict(network="threads",account="second")],
                                 scope=dict(kinds=["like"],reasons=["harassment"])))
        report=dict(format="social-cleanup-scan-v1",scan_id=w.run,network="facebook",account="first",
                    coverage=["Likes unavailable"],items=[])
        w.return_screen_scan(w.run,"facebook",report)
        w.stop_scan(w.run)
        self.assertEqual(w.state,"report")
        self.assertEqual([c["status"] for c in w.coverage],["Returned","Stopped"])
        with self.assertRaises(ValueError):w.return_screen_scan(w.run,"threads",report)

    def test_stale_and_duplicate_approval(self):
        w=self.demo()
        ident=w.rows[0]["id"]
        with self.assertRaises(ValueError):w.approve("wrong",[ident])
        with self.assertRaises(ValueError):w.approve(w.run,[ident,ident])
        old=w.approve(w.run,[ident])
        w.approve(w.run,[w.rows[1]["id"]])
        with self.assertRaises(ValueError):w.confirm(old["handle"])
    def test_screen_only_tasks_for_every_platform(self):
        for network in ("instagram","x","youtube","reddit","tiktok","facebook","linkedin","threads"):
            task=task_prompt(network,"@demo",{"kinds":["post"]})
            self.assertIn("visible menus, buttons and pages",task)
            self.assertIn("Do not use APIs",task)
            self.assertIn("social-cleanup-scan-v1",task)
            self.assertIn(network+"-social-cleanup",task)

    def test_new_platform_scope_and_exact_tasks(self):
        w=Workspace()
        cases=[
            ("reddit","u/sample","/user/sample","comment","like","https://www.reddit.com/r/example/comments/abc/example/def/"),
            ("tiktok","@sample","sample","repost","comment","https://www.tiktok.com/@creator/video/123"),
            ("facebook","@sample","sample","post","save","https://www.facebook.com/sample/posts/123"),
            ("linkedin","in/sample/","sample","comment","save","https://www.linkedin.com/feed/update/urn:li:activity:456/?commentUrn=urn:li:comment:123"),
            ("threads","@sample","sample","comment","save","https://www.threads.com/@sample/post/123"),
        ]
        accounts=[]
        for n,account,reported,kind,excluded,link in cases:
            data={"format":"social-cleanup-scan-v1","network":n,"account":reported,"items":[
                {"type":k,"id":k+"123","account":reported,"text":"Example text","url":link} for k in (kind,excluded)
            ]}
            file={"name":n+"-scan.json","data":base64.b64encode(json.dumps(data).encode()).decode()}
            accounts.append({"network":n,"account":account,"files":[file]})
        scope={"kinds":["comment","like","post","repost","save"],"reasons":["harassment"]}
        with self.assertRaisesRegex(ValueError,"Reddit"):
            task_prompt("reddit","u/sample",{"kinds":["like"]})
        with self.assertRaisesRegex(ValueError,"TikTok"):
            task_prompt("tiktok","@sample",{"kinds":["comment"]})
        w.start({"accounts":accounts,"scope":scope});wait(w)
        self.assertEqual({(row["network"],row["kind"]) for row in w.rows},{(n,k) for n,_,_,k,_,_ in cases})
        self.assertTrue(all("outside" in " ".join(c["notes"]) for c in w.coverage))
        actions={row["network"]:row["action"] for row in w.rows}
        self.assertEqual(actions["facebook"],"Move post to Trash")
        self.assertEqual(actions["linkedin"],"Delete comment")
        self.assertEqual(actions["threads"],"Delete reply")
        self.assertEqual(safe_link("https://reddit.com.example.test/a","reddit"),"")
        self.assertEqual(safe_link("https://creator@tiktok.com/video/123","tiktok"),"")
        self.assertEqual(safe_link("https://threads.net/@sample/post/123","threads"),"https://threads.net/@sample/post/123")
        self.assertEqual(safe_link("https://linkedin.com.example.test/post/123","linkedin"),"")
        ids=[row["id"] for row in w.rows]
        w.confirm(w.approve(w.run,ids)["handle"])
        self.assertEqual([row["status"] for row in w.receipt],["pending"]*len(cases))
        tasks={task["network"]:task["task"] for task in w.pending_tasks()}
        for row in w.rows:
            self.assertIn(row["url"],tasks[row["network"]])
            for other in w.rows:
                if other["network"]!=row["network"]:
                    self.assertNotIn(other["url"],tasks[row["network"]])
            self.assertIn(row["action"],tasks[row["network"]])

    def test_likes_and_reposts_run_as_read_only_and_remain_separate(self):
        accounts=[
            {"network":"facebook","account":"sample.fb"},
            {"network":"linkedin","account":"sample-li"},
            {"network":"threads","account":"@sample.thread"},
        ]
        scope={"kinds":["like","repost"],"reasons":["harassment"]}
        result=prepare_scan_task({"accounts":accounts,"scope":scope})
        self.assertEqual([a["kinds"] for a in result["accounts"]],[["like","repost"]]*3)
        self.assertIn("verify the signed-in profile on every selected platform",result["task"])
        self.assertIn("say Start scan after selecting",result["task"])
        self.assertIn("Stop at the report",result["task"])
        for account in accounts:
            self.assertIn(account["account"],result["task"])
            self.assertIn(account["network"]+"-scan.json",result["task"])
            report={"format":"social-cleanup-scan-v1",**account,"items":[
                {"source_id":"same-source","type":kind,"text":"Sample item"}
                for kind in ("post","comment","like","repost")
            ]}
            account["files"]=[{"name":"activity.json","data":base64.b64encode(json.dumps(report).encode()).decode()}]
        w=Workspace()
        w.start({"accounts":accounts,"scope":scope});wait(w)
        self.assertEqual(len(w.rows),6)
        self.assertEqual({a["kind"] for a in w.rows},{"like","repost"})
        self.assertEqual(w.receipt,[])
        approved=[row for row in w.rows if row["kind"]=="repost"]
        self.assertEqual({r["action"] for r in approved},{"Move shared post to Trash","Remove repost","Undo repost"})
        w.confirm(w.approve(w.run,[row["id"] for row in approved])["handle"])
        self.assertEqual(len(w.receipt),3)
        for task in w.pending_tasks():
            selected=next(row for row in approved if row["network"]==task["network"])
            unselected=next(row for row in w.rows if row["network"]==task["network"] and row["kind"]=="like")
            self.assertIn(selected["id"],task["task"])
            self.assertNotIn(unselected["id"],task["task"])

    def test_screen_report_rejects_wrong_account(self):
        data={"format":"social-cleanup-scan-v1","network":"x","account":"@wrong","items":[{"type":"comment","text":"sample"}]}
        file={"name":"x-scan.json","data":base64.b64encode(json.dumps(data).encode()).decode()}
        rows,notes=read_archive(file,"x","@correct")
        self.assertEqual(rows,[])
        self.assertIn("for this account",notes[0])

if __name__=="__main__":unittest.main()
