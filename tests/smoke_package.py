"""Smoke test the built executable without a browser or live credentials."""
from pathlib import Path
import json
import subprocess
import time
import urllib.request

exe=Path("dist/SocialCleanup-Windows.exe").resolve()
process=subprocess.Popen([str(exe),"--no-browser"],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
try:
    assert "Social Cleanup" in process.stdout.readline()
    url=process.stdout.readline().strip()
    address,key=url.split("/#",1)
    assert "Keep this window" in process.stdout.readline()
    opener=urllib.request.build_opener(urllib.request.ProxyHandler({}))
    def api(path,data=None):
        req=urllib.request.Request(address+"/api/"+path,headers={"X-Workspace-Key":key,"Content-Type":"application/json"},data=None if data is None else json.dumps(data).encode())
        with opener.open(req,timeout=10) as response:
            return json.load(response)
    networks=("instagram","youtube","x","reddit","tiktok","facebook","linkedin","threads")
    assert {p["id"] for p in api("catalog")}==set(networks)
    assert opener.open(address).status==200
    prepared=api("run-scan-task",{"accounts":[{"network":n,"account":"@demo"} for n in networks[-3:]],
                                  "scope":{"kinds":["like","repost"],"reasons":["harassment"]}})
    assert [a["kinds"] for a in prepared["accounts"]]==[["like","repost"]]*3
    assert "Stop at the report" in prepared["task"] and api("state")["state"]=="idle"
    api("scan",{"demo":True,"accounts":[{"network":n,"account":"@demo"} for n in networks],"scope":{"kinds":["post","comment","like","video","repost"],"reasons":["harassment","threat","identity"]}})
    for _ in range(50):
        report=api("state")
        if report["state"]=="report":break
        time.sleep(.1)
    assert len(report["rows"])==180 and len(report["coverage"])==8
    for n in networks:
        assert n+"-social-cleanup" in api("skill",{"network":n,"account":"@demo","scope":{}})["task"]
    api("exit",{})
    assert process.wait(timeout=15)==0
    print("Packaged demo and all eight skill tasks passed.")
finally:
    if process.poll() is None:
        process.terminate()
