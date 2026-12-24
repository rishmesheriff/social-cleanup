"""Optional browser smoke test: pip install playwright; playwright install chromium."""
from pathlib import Path
import json
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from app import Server
from threading import Thread
from playwright.sync_api import sync_playwright
server=Server(0)
thread=Thread(target=server.serve_forever,daemon=True);thread.start()
try:
    with sync_playwright() as p:
        browser=p.chromium.launch(headless=True,channel="msedge")
        page=browser.new_page(viewport={"width":1440,"height":1000},accept_downloads=True)
        page.set_default_timeout(6000)
        errors=[]
        page.on("pageerror",lambda e:errors.append(str(e)))
        page.goto(server.address+"/#"+server.token)
        page.get_by_role("button",name="Try demo").wait_for()
        page.get_by_text("Sign in before scanning a real account",exact=True).wait_for()
        assert page.get_by_role("button",name="Start scan",exact=True).is_disabled()
        page.screenshot(path="setup-check.png")
        page.get_by_role("button",name="Try demo").click()
        page.get_by_role("heading",name="Review findings").wait_for()
        assert "180 reviewed across 8 accounts" in page.locator(".page-head").inner_text()
        assert page.locator("div.result-row input[data-row]:checked").count()==0
        with page.expect_download() as exported:
            page.get_by_role("button",name="Save report").first.click()
        assert exported.value.suggested_filename=="social-cleanup-report.html"
        page.get_by_role("checkbox",name="Select Delete comment Everyone go spam their inbox.").check()
        page.get_by_role("checkbox",name="Select Remove like Mocking a stranger's accent").check()
        page.screenshot(path="inbox-check.png")
        page.get_by_role("button",name="Timeline").click()
        assert "2 selected" in page.locator(".selection-footer").inner_text()
        page.screenshot(path="timeline-check.png")
        page.get_by_role("button",name="Review 2 actions").click()
        page.get_by_role("heading",name="Review 2 actions").wait_for()
        page.get_by_role("button",name="Confirm 2 selected actions").click()
        page.get_by_role("heading",name="Action results").wait_for()
        assert page.locator(".receipt-row").count()==2
        assert not errors,errors
        page.screenshot(path="receipt-check.png")
        page.reload()
        page.get_by_role("heading",name="Review findings").wait_for()
        page.get_by_role("button",name="New scan").click()
        cases=[
            ("reddit","Reddit","u/sample","comment","https://www.reddit.com/r/example/comments/abc/title/def/"),
            ("tiktok","TikTok","@sample","repost","https://www.tiktok.com/@creator/video/123"),
            ("facebook","Facebook","river.sample","repost","https://www.facebook.com/river.sample/posts/345"),
            ("linkedin","LinkedIn","sample-professional","like","https://www.linkedin.com/feed/update/urn:li:activity:456/"),
            ("threads","Threads","@sample.thread","repost","https://www.threads.com/@example/post/456"),
        ]
        page.get_by_role("checkbox",name="Reposts & shares",exact=True).check()
        for network,name,account,kind,link in cases:
            page.locator(f'input[data-account="{network}"]').check()
            card=page.locator("article.account").filter(has=page.locator(f'input[data-account="{network}"]'))
            card.get_by_role("textbox",name="Account handle or channel name").fill(account)
            card.locator("summary").click()
            card.get_by_role("button",name="Open scan task").click()
            page.get_by_text(f"Before you run this task, sign into {name} as {account}",exact=True).wait_for()
            instructions=page.get_by_role("textbox",name="Cleanup skill instructions").input_value()
            assert "Do not use APIs" in instructions and network+"-social-cleanup" in instructions
            page.get_by_role("button",name="Done",exact=True).click()
            scan={"format":"social-cleanup-scan-v1","network":network,"account":account,"coverage":["Selected activity checked"],
                  "items":[{"type":kind,"source_id":"123","text":"Everyone go spam their inbox.","date":"2025-01-20","url":link}]}
            page.locator(f'input[data-upload="{network}"]').set_input_files({"name":network+"-scan.json","mimeType":"application/json","buffer":json.dumps(scan).encode()})
            page.get_by_text(network+"-scan.json",exact=True).wait_for()
        page.locator('input[data-account-kind="facebook"][value="like"]').uncheck()
        while page.locator("details[open] summary").count():
            page.locator("details[open] summary").first.click()
        page.get_by_role("button",name="Start scan",exact=True).scroll_into_view_if_needed()
        page.screenshot(path="scope-check.png",full_page=True)
        page.get_by_role("button",name="Start scan",exact=True).click()
        page.get_by_role("heading",name="Scan instructions",exact=True).wait_for()
        page.screenshot(path="scan-task-check.png")
        page.get_by_text("Sign into every selected account",exact=True).wait_for()
        scan_task=page.get_by_role("textbox",name="Cleanup skill instructions").input_value()
        run=json.loads(scan_task.split("## Output JSON example\n\n")[1].split("\n\n## ")[0])["scan_id"]
        facebook_task=scan_task.split("## Task data\n\n")[3].split("\n\n## ")[0]
        assert json.loads(facebook_task)["scope"]["kinds"]==["post","comment","repost"]
        assert "say Start scan" in scan_task and "Stop at the report" in scan_task
        for network,name,account,kind,link in cases:
            assert account in scan_task and network+"-scan.json" in scan_task
        page.get_by_role("button",name="Done",exact=True).click()
        page.get_by_role("heading",name="Read-only scan").wait_for()
        for network,name,account,kind,link in cases:
            report={"format":"social-cleanup-scan-v1","scan_id":run,"network":network,"account":account,
                    "coverage":["Visible sample reviewed"],
                    "items":[{"type":kind,"text":"Everyone go spam their inbox.","date":"2025-01-20","url":link}]}
            card=page.locator(".screen-progress").filter(has_text=name)
            if network=="reddit":
                card.get_by_role("button",name="Paste scan results").click()
                page.get_by_label("Scan JSON").fill(json.dumps(report))
                page.get_by_role("button",name="Add scan results").click()
                page.reload()
                page.get_by_role("heading",name="Read-only scan").wait_for()
                page.screenshot(path="progress-check.png")
                page.get_by_role("button",name="Open scan instructions").click()
                assert "u/sample" not in page.get_by_label("Cleanup skill instructions").input_value().split("## Task data")[0]
                page.get_by_role("button",name="Done",exact=True).click()
            else:
                card.locator("input[data-live-scan]").set_input_files({"name":"scan.json","mimeType":"application/json","buffer":json.dumps(report).encode()})
            if network!="threads":
                card.get_by_text("1 reviewed",exact=True).wait_for()

        page.get_by_role("heading",name="Review findings").wait_for()
        for _,name,_,kind,_ in cases:
            row=page.locator(".result-row").filter(has=page.get_by_role("button",name=f"{name} {kind}",exact=True))
            row.get_by_role("checkbox").check()
        page.get_by_role("button",name="Review 5 actions").click()
        page.get_by_text("Facebook keeps posts in Trash for up to 30 days.",exact=False).wait_for()
        page.get_by_role("button",name="Prepare approved tasks").click()
        page.locator("#pending-tasks .progress-row").first.wait_for()
        page.screenshot(path="pending-check.png")
        page.locator("#pending-tasks .progress-row").filter(has_text="Threads").get_by_role("button",name="Edit selection").click()
        page.get_by_role("button",name="Review 1 action",exact=True).wait_for()
        assert page.locator(".result-row input[data-row]:checked").count()==1
        page.get_by_role("button",name="Review 1 action",exact=True).click()
        page.get_by_role("button",name="Prepare approved tasks").click()
        for network,name,account,kind,link in cases:
            task=page.locator("#pending-tasks .progress-row").filter(has_text=name)
            task.get_by_role("button",name="Open cleanup task").click()
            page.get_by_text(f"Before you run this task, sign into {name} as {account}",exact=True).wait_for()
            instructions=page.get_by_role("textbox",name="Cleanup skill instructions").input_value()
            example=instructions.split("## Output JSON example\n\n")[1].split("\n\n## ")[0]
            receipt=json.loads(example)
            assert link in instructions
            receipt["results"][0].update(status="verified",detail="Fixture: exact item confirmed on screen.")
            page.get_by_role("button",name="Start approved cleanup").click()
            task.get_by_role("button",name="View task details").wait_for()
            if network=="reddit":
                page.get_by_role("button",name="Paste receipt").click()
                page.get_by_label("Receipt JSON").fill(json.dumps(receipt))
                page.get_by_role("button",name="Add receipt").click()
            else:
                page.locator("input[data-receipt]").set_input_files({"name":network+"-receipt.json","mimeType":"application/json","buffer":json.dumps(receipt).encode()})
            page.locator(".receipt-row").filter(has_text=account).get_by_text("verified · from skill",exact=True).wait_for()
        assert not errors,errors
        browser.close()
finally:
    server.shutdown();server.server_close()
