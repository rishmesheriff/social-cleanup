"""Optional browser smoke test: pip install playwright; playwright install chromium."""
from pathlib import Path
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
        errors=[]
        page.on("pageerror",lambda e:errors.append(str(e)))
        page.goto(server.address+"/#"+server.token)
        page.get_by_role("button",name="Try demo").wait_for()
        page.screenshot(path="setup-check.png")
        page.get_by_role("button",name="Try demo").click()
        page.get_by_role("heading",name="Review findings").wait_for()
        assert "120 reviewed" in page.locator(".page-head").inner_text()
        assert page.locator("input[data-row]:checked").count()==0
        with page.expect_download() as exported:
            page.get_by_role("button",name="Save report").first.click()
        assert exported.value.suggested_filename=="social-cleanup-report.html"
        page.locator(".result-list input[data-row]").first.check()
        page.locator(".result-list input[data-row]").last.check()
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
        browser.close()
finally:
    server.shutdown();server.server_close()
