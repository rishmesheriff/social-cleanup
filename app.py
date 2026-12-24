"""Start Social Cleanup on an isolated loopback address."""
import argparse
import json
import os
from pathlib import Path
import secrets
import threading
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from catalog import ROOT, CATALOG, account_key
from engine import Workspace, prepare_scan_task, task_prompt

class Server(ThreadingHTTPServer):
    daemon_threads=True
    def __init__(self,port):
        super().__init__(("127.0.0.1",port),Handler)
        self.token=secrets.token_urlsafe(32)
        self.workspace=Workspace()
        self.address=f"http://127.0.0.1:{self.server_port}"

class Handler(BaseHTTPRequestHandler):
    def log_message(self,*args):
        pass
    def send(self,data,status=200,typ="application/json; charset=utf-8"):
        if not isinstance(data,bytes):
            data=json.dumps(data,ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type",typ)
        self.send_header("Content-Length",str(len(data)))
        self.send_header("Cache-Control","no-store")
        self.send_header("X-Content-Type-Options","nosniff")
        self.send_header("X-Frame-Options","DENY")
        self.send_header("Referrer-Policy","no-referrer")
        self.send_header("Content-Security-Policy","default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; connect-src 'self'; img-src 'self' data:; object-src 'none'; frame-ancestors 'none'; base-uri 'none'")
        self.end_headers()
        self.wfile.write(data)
    def valid_host(self):
        return self.headers.get("Host")==f"127.0.0.1:{self.server.server_port}"
    def authorized(self):
        return self.valid_host() and secrets.compare_digest(self.headers.get("X-Workspace-Key",""),self.server.token)
    def do_GET(self):
        if not self.valid_host():
            return self.send({"error":"Invalid host"},403)
        path=self.path.split("?",1)[0]
        if path=="/":
            return self.send((ROOT/"static"/"index.html").read_bytes(),typ="text/html; charset=utf-8")
        if path in ("/style.css","/app.js"):
            ext=path.rsplit(".",1)[1]
            return self.send((ROOT/"static"/path[1:]).read_bytes(),typ="text/css; charset=utf-8" if ext=="css" else "text/javascript; charset=utf-8")
        if not self.authorized():return self.send({"error":"Open the launcher URL to access the workspace."},403)
        if path=="/api/catalog":return self.send(list(CATALOG.values()))
        if path=="/api/state":return self.send(self.server.workspace.snapshot())
        if path=="/api/tasks":return self.send(self.server.workspace.pending_tasks())
        if path=="/api/active-scan":
            try:
                return self.send(self.server.workspace.active_scan_task())
            except ValueError as exc:
                return self.send({"error":str(exc)},400)
        return self.send({"error":"Not found"},404)
    def do_POST(self):
        if not self.authorized() or self.headers.get("Origin") not in (None,self.server.address):
            return self.send({"error":"Workspace access denied."},403)
        try:
            length=int(self.headers.get("Content-Length","0"))
            if not 0<length<=180*1024*1024:raise ValueError("Request is empty or too large.")
            data=json.loads(self.rfile.read(length))
            w=self.server.workspace
            if self.path=="/api/scan":result=w.start(data)
            elif self.path=="/api/run-scan-task":result=prepare_scan_task(data)
            elif self.path=="/api/start-screen-scan":result=w.begin_screen_scan(data)
            elif self.path=="/api/return-screen-scan":result=w.return_screen_scan(data["run"],data["network"],data["report"])
            elif self.path=="/api/approval":result=w.approve(data["run"],data["ids"])
            elif self.path=="/api/confirm":result=w.confirm(data["handle"])
            elif self.path=="/api/begin-cleanup":result=w.change_task(data["id"],"begin")
            elif self.path=="/api/cancel-cleanup":result=w.change_task(data["id"],"cancel")
            elif self.path=="/api/receipt":result=w.import_receipt(data)
            elif self.path=="/api/stop":
                result=w.stop_scan(data["run"])
            elif self.path=="/api/reset":
                w.reset();result=w.snapshot()
            elif self.path=="/api/skill":
                if data.get("network") not in CATALOG:raise ValueError("Unknown network.")
                if not account_key(data["network"],data.get("account")):raise ValueError("Enter the account handle first.")
                result={"task":task_prompt(data["network"],data["account"],data["scope"])}
            elif self.path=="/api/exit":
                result={"closed":True};threading.Thread(target=self.server.shutdown,daemon=True).start()
            else:return self.send({"error":"Not found"},404)
            return self.send(result)
        except (ValueError,KeyError,TypeError) as exc:
            return self.send({"error":str(exc)},400)
        except Exception:
            return self.send({"error":"The local operation failed. Check your input and try again."},500)

def main():
    parser=argparse.ArgumentParser(description="Social Cleanup local workspace")
    parser.add_argument("--port",type=int,default=0)
    parser.add_argument("--no-browser",action="store_true")
    args=parser.parse_args()
    with Server(args.port) as server:
        url=server.address+"/#"+server.token
        print("Social Cleanup v0.6.0 - local session",flush=True)
        print(url,flush=True)
        print("Keep this window open. Close using Settings > Exit application or Ctrl+C.",flush=True)
        if not args.no_browser:webbrowser.open(url)
        try:server.serve_forever()
        except KeyboardInterrupt:pass

if __name__=="__main__":
    main()
