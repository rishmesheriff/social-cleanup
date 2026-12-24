"""User-authorized official API access. Tokens are held only in the local process."""
from urllib.request import Request, urlopen, build_opener, HTTPRedirectHandler
from urllib.parse import urlencode, quote
from urllib.error import HTTPError, URLError
import json
import re
from archive import make_row

class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs):
        return None

class APIError(Exception):
    def __init__(self,status):
        super().__init__(f"Provider returned HTTP {status}. Check the token, permissions, quota or account access.")
        self.status=status

ENDPOINTS={"x":"https://api.x.com/2","youtube":"https://www.googleapis.com/youtube/v3"}
def request(network,token,path,params=None,method="GET"):
    if network not in ENDPOINTS or not path.startswith("/"):
        raise ValueError("Unsupported endpoint.")
    url=ENDPOINTS[network]+path+("?" + urlencode(params) if params else "")
    req=Request(url,headers={"Authorization":"Bearer "+token,"Accept":"application/json"},method=method)
    try:
        with build_opener(NoRedirect).open(req,timeout=25) as res:
            raw=res.read(8*1024*1024)
            return json.loads(raw) if raw else {}
    except HTTPError as exc:
        raise APIError(exc.code) from None
    except (URLError,TimeoutError,OSError):
        raise APIError("connection error") from None

def identity(network,token):
    if network=="x":
        d=request(network,token,"/users/me").get("data",{})
        return str(d.get("id","")), "@"+d.get("username","")
    d=request(network,token,"/channels",{"part":"id,snippet","mine":"true"}).get("items",[])
    if len(d)!=1:
        raise ValueError("The YouTube token must resolve to exactly one channel.")
    return str(d[0]["id"]),d[0]["snippet"].get("customUrl") or d[0]["snippet"]["title"]

def x_row(d,account,principal,like=False):
    ident=str(d["id"])
    refs=d.get("referenced_tweets",[])
    kind="like" if like else "repost" if any(r.get("type")=="retweeted" for r in refs) else "comment" if any(r.get("type")=="replied_to" for r in refs) else "post"
    return make_row("x",account,kind,d.get("text",""),"" if like else d.get("created_at"),
                    f"https://x.com/i/web/status/{ident}",ident,source="connected",live=kind!="repost",
                    principal=principal,extra={"author":str(d.get("author_id",""))})

def x_scan(token,principal,account,kinds):
    rows=[];notes=[];fields="id,text,created_at,author_id,referenced_tweets"
    for category,path in [("authored",f"/users/{quote(principal)}/tweets"),("likes",f"/users/{quote(principal)}/liked_tweets")]:
        if category=="authored" and not set(kinds)&{"post","comment","repost"} or category=="likes" and "like" not in kinds:
            continue
        cursor=None;count=0
        try:
            for _ in range(10):
                params={"max_results":100,"tweet.fields":fields}
                if cursor:params["pagination_token"]=cursor
                d=request("x",token,path,params)
                page=[x_row(v,account,principal,category=="likes") for v in d.get("data",[])]
                rows.extend(page);count+=len(page)
                cursor=d.get("meta",{}).get("next_token")
                if not cursor:break
            notes.append(f"{category}: {count} retrieved; "+("page limit reached; older entries may exist" if cursor else "end of returned API pages; platform history limits may apply"))
        except APIError as e:
            notes.append(f"{category}: {count} retrieved before error. {e}")
    return rows,notes

def yt_comment(d,account,principal,video):
    s=d["snippet"]
    if s.get("authorChannelId",{}).get("value")!=principal:
        return None
    ident=d["id"]
    return make_row("youtube",account,"comment",s.get("textOriginal",s.get("textDisplay","")),s.get("publishedAt"),f"https://www.youtube.com/watch?v={video}&lc={ident}",ident,source="connected",live=True,principal=principal,extra={"video":video})

def youtube_scan(token,principal,account,kinds,videos):
    rows=[];notes=[]
    if "comment" in kinds:
        if not videos:
            notes.append("Comments: no video IDs supplied. Import a skill scan for your wider comment history.")
        for video in videos[:25]:
            cursor=None;count=0
            try:
                for _ in range(10):
                    p={"part":"snippet,replies","videoId":video,"maxResults":100,"textFormat":"plainText"}
                    if cursor:p["pageToken"]=cursor
                    d=request("youtube",token,"/commentThreads",p)
                    for thread in d.get("items",[]):
                        top=thread["snippet"]["topLevelComment"]
                        candidate=yt_comment(top,account,principal,video)
                        if candidate:rows.append(candidate);count+=1
                        if thread["snippet"].get("totalReplyCount",0):
                            reply_cursor=None
                            for _ in range(10):
                                rp={"part":"snippet","parentId":top["id"],"maxResults":100,"textFormat":"plainText"}
                                if reply_cursor:rp["pageToken"]=reply_cursor
                                rd=request("youtube",token,"/comments",rp)
                                for reply in rd.get("items",[]):
                                    candidate=yt_comment(reply,account,principal,video)
                                    if candidate:rows.append(candidate);count+=1
                                reply_cursor=rd.get("nextPageToken")
                                if not reply_cursor:break
                            if reply_cursor:notes.append(f"{video}: reply page limit reached.")
                    cursor=d.get("nextPageToken")
                    if not cursor:break
                notes.append(f"{video}: {count} authored comments/replies; "+("page limit reached" if cursor else "end of accessible pages"))
            except APIError as e:notes.append(f"{video}: partial comments. {e}")
    if "like" in kinds:
        cursor=None;count=0
        try:
            for _ in range(10):
                p={"part":"snippet","myRating":"like","maxResults":50}
                if cursor:p["pageToken"]=cursor
                d=request("youtube",token,"/videos",p)
                for v in d.get("items",[]):
                    s=v["snippet"]
                    rows.append(make_row("youtube",account,"like",s.get("title","")+"\n"+s.get("description",""),"",f"https://www.youtube.com/watch?v={v['id']}",v["id"],source="connected",live=True,principal=principal,context="Video title and description only."))
                    count+=1
                cursor=d.get("nextPageToken")
                if not cursor:break
            notes.append(f"Liked videos: {count}; title and description only; "+("page limit reached" if cursor else "end of returned pages"))
        except APIError as e:notes.append(f"Liked videos: partial. {e}")
    if set(kinds)&{"post","video","repost"}:
        notes.append("Uploads, community posts and other activity: use the published skill's scan task or a normalized archive.")
    return rows,notes

def connect_scan(network,token,expected,kinds,videos):
    principal,account=identity(network,token)
    if not principal or expected.lstrip("@").casefold()!=account.lstrip("@").casefold():
        raise ValueError(f"Connected identity is {account}. Enter the matching account handle or channel name.")
    rows,notes=(x_scan(token,principal,account,kinds) if network=="x" else youtube_scan(token,principal,account,kinds,videos))
    return rows,notes,principal,account

def execute(row,token):
    n=row["network"];ident=row["source_id"];kind=row["kind"];actor=row["principal"]
    if not row["live"] or not re.fullmatch(r"[\w.-]{1,200}",ident):
        return "skipped","This entry has no verified connected action."
    try:
        current,_=identity(n,token)
        if current!=actor:
            return "skipped","Connected identity changed."
        if n=="x":
            d=request(n,token,f"/tweets/{quote(ident)}",{"tweet.fields":"id,text,created_at,author_id,referenced_tweets"}).get("data")
            if not d:return "skipped","Current post is unavailable."
            check=x_row(d,row["account"],actor,kind=="like")
            if check["version"]!=row["version"] or check["kind"]!=kind:
                return "skipped","Post changed since the scan."
            if kind=="like":
                result=request(n,token,f"/users/{quote(actor)}/likes/{quote(ident)}",method="DELETE")
                return ("verified","Provider confirmed the like is inactive.") if result.get("data",{}).get("liked") is False else ("unverified","Provider did not confirm the like state.")
            if kind not in ("post","comment") or str(d.get("author_id"))!=actor:
                return "skipped","Current author or action does not match the selection."
            result=request(n,token,f"/tweets/{quote(ident)}",method="DELETE")
            return ("verified","Provider confirmed deletion of the selected post.") if result.get("data",{}).get("deleted") is True else ("unverified","Deletion was not explicitly confirmed.")
        if n=="youtube":
            if kind=="like":
                d=request(n,token,"/videos",{"part":"snippet","id":ident}).get("items",[])
                if not d:return "skipped","Video is inaccessible."
                s=d[0]["snippet"]
                if s.get("title","")+"\n"+s.get("description","")!=row["text"]:
                    return "skipped","Video metadata changed since the scan."
                status=request(n,token,"/videos/getRating",{"id":ident}).get("items",[])
                if not status or status[0].get("rating")!="like":return "skipped","The selected like is no longer active."
                request(n,token,"/videos/rate",{"id":ident,"rating":"none"},method="POST")
                check=request(n,token,"/videos/getRating",{"id":ident}).get("items",[])
                return ("verified","Provider confirms no rating.") if check and check[0].get("rating")=="none" else ("unverified","Rating could not be verified.")
            if kind=="comment":
                d=request(n,token,"/comments",{"part":"snippet","id":ident,"textFormat":"plainText"}).get("items",[])
                check=yt_comment(d[0],row["account"],actor,row["extra"]["video"]) if d else None
                if not check or check["version"]!=row["version"]:
                    return "skipped","Comment changed or no longer belongs to this channel."
                request(n,token,"/comments",{"id":ident},method="DELETE")
                return "verified","YouTube accepted deletion of the exact authored comment."
        return "skipped","The selected operation is unavailable."
    except APIError as e:
        return "unverified",f"{e} An action may have been sent; inspect the original before trying again."
