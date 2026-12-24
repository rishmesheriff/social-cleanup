"""Read selected archive files without extracting or altering the originals."""
import base64
import csv
import hashlib
import io
import json
import re
import zipfile
from datetime import datetime, timezone
from pathlib import PurePosixPath
from urllib.parse import urlsplit
from catalog import CATEGORIES, account_key

MAX_BYTES = 40 * 1024 * 1024
MAX_ROWS = 20000
PRIVATE = re.compile(r"(^|[/_-])(direct[-_ ]?messages?|messages?|inbox|chats?|drafts?|private)([/_.-]|$)", re.I)
HOSTS = {"instagram":("instagram.com",),"x":("x.com","twitter.com"),"youtube":("youtube.com","youtu.be"),
         "reddit":("reddit.com","redd.it"),"tiktok":("tiktok.com",),"facebook":("facebook.com",),
         "linkedin":("linkedin.com",),"threads":("threads.com","threads.net")}

def safe_link(value, network):
    try:
        p = urlsplit(str(value))
        host = p.hostname or ""
        if p.scheme == "https" and not p.username and not p.password and any(host == h or host.endswith("." + h) for h in HOSTS[network]):
            return str(value)
    except ValueError:
        pass
    return ""

def date_value(value):
    if not value:
        return ""
    try:
        if isinstance(value,(int,float)) or str(value).isdigit():
            return datetime.fromtimestamp(float(value),timezone.utc).isoformat()
        value = str(value)
        try:
            return datetime.fromisoformat(value.replace("Z","+00:00")).isoformat()
        except ValueError:
            return datetime.strptime(value,"%a %b %d %H:%M:%S %z %Y").isoformat()
    except (ValueError,OverflowError,OSError):
        return ""

def make_row(network, account, kind, content, timestamp="", url="", source_id="", context="", source="archive"):
    if kind not in CATEGORIES:
        return None
    content = str(content or "")[:12000]
    context = str(context or "")[:12000]
    url = safe_link(url, network)
    date = date_value(timestamp)
    source_id = str(source_id or "")[:200]
    evidence = source_id or [content, date, url, context if not url else ""]
    key = hashlib.sha256(json.dumps([network, account_key(network, account), kind, evidence], ensure_ascii=False).encode()).hexdigest()[:28]
    version = hashlib.sha256(json.dumps([content,context,date,source_id],ensure_ascii=False).encode()).hexdigest()
    return dict(id=key,network=network,account=account,kind=kind,text=content,date=date,url=url,
                source_id=source_id,context=context,source=source,version=version)

def json_data(raw):
    s = raw.decode("utf-8-sig")
    if s.lstrip().startswith("window.YTD."):
        s = s.split("=",1)[1].strip().rstrip(";")
    return json.loads(s)

def standard_rows(data, network, account):
    if isinstance(data,dict):
        data = data.get("items", data.get("activities", []))
    if not isinstance(data,list):
        return []
    rows=[]
    for d in data:
        if not isinstance(d,dict) or str(d.get("network",network)).lower()!=network:
            continue
        if d.get("account") and account_key(network,d["account"])!=account_key(network,account):
            continue
        k=str(d.get("type",d.get("kind",""))).lower()
        k={"reply":"comment","tweet":"post","reel":"video","short":"video","retweet":"repost"}.get(k,k)
        if d.get("private") or d.get("visibility") in ("direct","private","draft"):
            continue
        content=d.get("text",d.get("content",d.get("comment",d.get("title",""))))
        if k in CATEGORIES and isinstance(content,str):
            row=make_row(network,account,k,content,d.get("date",d.get("timestamp","")),
                         d.get("url",""),d.get("source_id",d.get("id","")),d.get("context",""))
            assessment=d.get("assessment")
            if isinstance(assessment,dict) and assessment.get("status") in ("flagged","context","keep"):
                row["assessment"]={"status":assessment["status"],"category":str(assessment.get("category",""))[:80],"reason":str(assessment.get("reason",""))[:1500]}
            rows.append(row)
    return rows

def extract_file(name,raw,network,account):
    path=PurePosixPath(name.lower())
    if PRIVATE.search(str(path)):
        return [],"Excluded private or draft category."
    suffix=path.suffix
    if suffix==".csv":
        data=list(csv.DictReader(io.StringIO(raw.decode("utf-8-sig"))))
        return standard_rows(data,network,account),"Normalized CSV"
    if suffix not in (".json",".js"):
        return [],"Unsupported file format"
    data=json_data(raw)
    rows=standard_rows(data,network,account)
    if isinstance(data,dict) and data.get("format")=="social-cleanup-scan-v1":
        if data.get("network")!=network or account_key(network,data.get("account"))!=account_key(network,account):
            raise ValueError("The scan report belongs to a different account or platform.")
        coverage=data.get("coverage",[])
        if not isinstance(coverage,list):
            coverage=[]
        notes="; ".join(str(note)[:300] for note in coverage[:10] if isinstance(note,str))
        return rows,"Screen scan · "+(notes or "coverage details unavailable")
    if rows:
        return rows,"Normalized activity"
    if network=="x" and isinstance(data,list):
        for entry in data:
            if not isinstance(entry,dict):
                continue
            if isinstance(entry.get("tweet"),dict) and re.match(r"tweets?(?:-part\d+)?\.(?:js|json)$",path.name):
                item=entry["tweet"]
                ident=str(item.get("id_str",item.get("id","")))
                body=item.get("full_text",item.get("text",""))
                if item.get("retweeted_status") or body.startswith("RT @"):
                    kind="repost"
                else:
                    kind="comment" if item.get("in_reply_to_status_id_str") else "post"
                rows.append(make_row(network,account,kind,body,item.get("created_at"),f"https://x.com/i/web/status/{ident}" if ident else "",ident))
            if isinstance(entry.get("like"),dict) and path.name.startswith("like"):
                item=entry["like"]
                ident=str(item.get("tweetId",""))
                rows.append(make_row(network,account,"like",item.get("fullText",""),item.get("created_at",""),item.get("expandedUrl",f"https://x.com/i/web/status/{ident}"),ident))
        return rows,"X archive"
    if network=="instagram":
        # Instagram's JSON activity files use a list of string_list_data or string_map_data.
        kind = "comment" if "comment" in path.name else "like" if "like" in path.name else "post" if "posts" in path.name else ""
        if kind:
            candidates=[]
            if isinstance(data,list):
                candidates=data
            elif isinstance(data,dict):
                for key,val in data.items():
                    if isinstance(val,list) and any(word in key.lower() for word in ("comment","like","media","post")):
                        candidates.extend(val)
            for d in candidates:
                if not isinstance(d,dict):
                    continue
                fields=d.get("string_map_data",{})
                entries=d.get("string_list_data",[])
                if isinstance(fields,dict) and fields:
                    comment=fields.get("Comment",{});time=fields.get("Time",{})
                    if isinstance(comment,dict):
                        rows.append(make_row(network,account,kind,comment.get("value",""),time.get("timestamp",comment.get("timestamp","")),comment.get("href","")))
                elif isinstance(entries,list) and entries:
                    for v in entries:
                        if isinstance(v,dict):
                            # A like archive often only contains the author or URL.
                            rows.append(make_row(network,account,kind,v.get("value","") if kind!="like" else "",v.get("timestamp",""),v.get("href",""),context=d.get("title","")))
                elif kind=="post" and isinstance(d.get("media"),list):
                    for media in d["media"]:
                        if isinstance(media,dict):
                            rows.append(make_row(network,account,kind,media.get("title",""),media.get("creation_timestamp",""),media.get("uri","")))
            return rows,"Instagram archive"
    return [],"Unsupported schema — use a normalized activity file or the skill scan task."

def read_archive(upload,network,account):
    raw=base64.b64decode(upload["data"],validate=True)
    if len(raw)>MAX_BYTES:
        raise ValueError("Archive exceeds 40 MB. Choose smaller activity JSON files.")
    name=str(upload.get("name","activity.json"))
    files=[]
    if name.lower().endswith(".zip"):
        with zipfile.ZipFile(io.BytesIO(raw)) as z:
            infos=[i for i in z.infolist() if not i.is_dir()]
            if len(infos)>2000:
                raise ValueError("ZIP contains too many files. Choose an activity folder or smaller files.")
            total=0
            for i in infos:
                p=PurePosixPath(i.filename.replace("\\","/"))
                if p.is_absolute() or ".." in p.parts or PRIVATE.search(str(p)):
                    continue
                if p.suffix.lower() not in (".json",".js",".csv"):
                    continue
                if i.file_size>MAX_BYTES or total+i.file_size>MAX_BYTES:
                    raise ValueError("ZIP activity files exceed 40 MB uncompressed.")
                total+=i.file_size
                files.append((str(p),z.read(i)))
    else:
        files=[(name,raw)]
    found=[]; notes=[]
    for filename,b in files:
        try:
            rows,note=extract_file(filename,b,network,account)
            found.extend(r for r in rows if r)
            if rows or len(notes)<8:
                notes.append(f"{PurePosixPath(filename).name}: {len(rows)} entries · {note}")
        except (ValueError,UnicodeError,AttributeError,TypeError) as exc:
            notes.append(f"{PurePosixPath(filename).name}: could not read this activity format"
                         + (" for this account" if "different account" in str(exc) else ""))
        if len(found)>MAX_ROWS:
            raise ValueError("More than 20,000 entries. Split the input into smaller files.")
    return found,notes or ["No supported activity files found."]
