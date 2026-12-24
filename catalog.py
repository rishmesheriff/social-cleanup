"""Network descriptions and deterministic local review rules."""
from pathlib import Path
import re
import sys

ROOT = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent))
NETWORKS = [
    ("instagram", "Instagram", "IG", "#c13584", "comments, posts, likes", "https://www.instagram.com/"),
    ("youtube", "YouTube", "YT", "#dc2626", "comments, videos, likes", "https://www.youtube.com/feed/history/comment_history"),
    ("x", "X / Twitter", "X", "#101828", "posts, replies, likes, reposts", "https://x.com/"),
    ("reddit", "Reddit", "R", "#c83200", "your posts and comments", "https://www.reddit.com/"),
    ("tiktok", "TikTok", "TT", "#242336", "published posts, videos, likes, reposts", "https://www.tiktok.com/"),
    ("facebook", "Facebook", "f", "#145fc9", "posts, comments, likes, shares", "https://www.facebook.com/"),
    ("linkedin", "LinkedIn", "in", "#0a639c", "posts, comments, likes, reposts", "https://www.linkedin.com/"),
    ("threads", "Threads", "Th", "#252525", "posts, replies, likes, reposts", "https://www.threads.com/"),
]
CATALOG = {n[0]: dict(zip(("id","name","icon","color","types","url"),n)) for n in NETWORKS}
CATEGORIES = ("post", "comment", "like", "repost", "video", "save")
LIMITED_KINDS = {n: ("post","comment","like","repost") for n in ("facebook","linkedin","threads")}
LIMITED_KINDS["instagram"] = ("post","comment","like","repost","video")
LIMITED_KINDS["youtube"] = ("post","comment","video","like")
LIMITED_KINDS["x"] = ("post","comment","like","repost")
LIMITED_KINDS["reddit"] = ("post","comment")
LIMITED_KINDS["tiktok"] = ("post","video","like","repost")
UPSTREAM_SKILLS = {"instagram","youtube","x","tiktok"}
PROFILE_HINTS = {
    "reddit":"Scan your own profile’s Posts and Comments tabs.",
    "tiktok":"Published posts and videos, likes, and reposts. A missing browser control is reported as a coverage gap.",
    "facebook":"Use your personal profile’s Activity Log and timeline. The Reposts & shares option includes shares you posted.",
    "linkedin":"Use your personal profile’s Activity section. The Likes option covers the Like reaction.",
    "threads":"Use your profile tabs for posts, replies, and reposts. Look in the web menu for liked posts.",
}
for network, platform in CATALOG.items():
    platform["kinds"] = LIMITED_KINDS.get(network, CATEGORIES)
    platform["hint"] = PROFILE_HINTS.get(network,"")
    platform["skill_url"] = (
        f"https://github.com/rishmesheriff/{network}-social-cleanup"
        if network in UPSTREAM_SKILLS else
        f"https://github.com/rishmesheriff/social-cleanup/blob/main/skills/{network}-social-cleanup/SKILL.md"
    )
REASONS = ("harassment", "threat", "identity", "privacy", "keywords")
ACTIONS = {"post":"Delete post","comment":"Delete comment","video":"Delete video","like":"Remove like","repost":"Undo repost","save":"Remove save"}
ACTION_OVERRIDES = {("facebook","post"):"Move post to Trash",("facebook","repost"):"Move shared post to Trash",
                    ("linkedin","repost"):"Remove repost",("threads","comment"):"Delete reply"}
PATTERNS = {
    "harassment": (r"\b(?:go spam|everyone spam|go harass|quit posting|you(?:'re| are) (?:disgusting|worthless|a loser|a pathetic idiot)|mocking (?:a stranger's|someone's) accent)\b", "Possible targeted insult or encouragement of harassment."),
    "threat": (r"\b(?:i(?:'ll| will) kill you|i(?:'ll| will) hurt you|you deserve to die|go kill yourself|find and hurt)\b", "Potential threat or encouragement of harm."),
    "identity": (r"\b(?:all (?:immigrants|muslims|jews|women|gay people|disabled people) (?:are vermin|are insects|should die|are inferior))\b", "Possible degrading generalization about an identity group."),
    "privacy": (r"\b(?:\d{1,5}\s+\w+(?:\s+\w+){0,3}\s+(?:street(?!\s+food\s+festival\b)|road|avenue|lane)|\d{3}-\d{2}-\d{4})\b", "Possible personal information; check before sharing or deleting."),
}
CONTEXT = re.compile(r'\b(?:quoting|quoted|condemn|reporting|they said|sarcasm|nice one, genius|audio unavailable)\b',re.I)

def review(content, reasons, keywords="", unavailable=False):
    text = str(content or "")
    if unavailable or not text.strip():
        return "context", "Evidence unavailable", "The relevant text or media was unavailable. Review the original."
    for reason, (pattern, description) in PATTERNS.items():
        if reason in reasons and re.search(pattern,text,re.I):
            if CONTEXT.search(text):
                return "context", "Needs context", "Possible match in a quotation or ambiguous context. Read the original."
            return "flagged", reason.title(), description
    if CONTEXT.search(text):
        return "context", "Needs context", "The wording or media may depend on missing context."
    if "keywords" in reasons and any(k.strip().casefold() in text.casefold() for k in keywords.split(",") if k.strip()):
        return "context","Custom keyword","A selected keyword was found. Context determines whether an action makes sense."
    return "keep","No rule match","No selected local text rule matched. Media, intent, and other forms of harm may require review."

def skill_text(network):
    if network not in CATALOG:
        raise ValueError("Unknown network.")
    return (ROOT/"skills"/f"{network}-social-cleanup"/"SKILL.md").read_text(encoding="utf-8")

def action_name(network, kind):
    return ACTION_OVERRIDES.get((network,kind), ACTIONS[kind])

def account_key(network, value):
    name = str(value or "").strip()
    if network == "reddit":
        name = re.sub(r"^/?(?:u|user)/", "", name, flags=re.I)
    if network == "linkedin":
        name = re.sub(r"^/?in/", "", name, flags=re.I).rstrip("/")
    return name.lstrip("@").casefold()

