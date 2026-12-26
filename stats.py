#!/usr/bin/env python3
"""Daily Instagram stats + A/B vote count for the newest reels. Prints to the Actions run summary."""
import os, re, requests
G = "https://graph.facebook.com/v21.0"; T = os.environ["META_TOKEN"]; IG = os.environ["IG_USER_ID"]
def get(path, **p):
    p["access_token"] = T; r = requests.get(f"{G}/{path}", params=p); r.raise_for_status(); return r.json()
lines = ["| Post | Views | Reach | Avg watch | Shares | Saves | Likes | Comments | Votes A/B |", "|---|---|---|---|---|---|---|---|---|"]
for m in get(f"{IG}/media", fields="id,caption,timestamp,like_count,comments_count", limit=5)["data"]:
    ins = {}
    try:
        for i in get(f"{m['id']}/insights", metric="views,reach,shares,saved,ig_reels_avg_watch_time")["data"]:
            ins[i["name"]] = i["values"][0]["value"]
    except Exception: pass
    a = b = 0
    for c in get(f"{m['id']}/comments", fields="text", limit=100).get("data", []):
        t = c.get("text", "").strip().upper()
        if re.fullmatch(r"A\W*", t): a += 1
        elif re.fullmatch(r"B\W*", t): b += 1
    title = (m.get("caption") or "").split("\n")[0][:40]
    lines.append(f"| {m['timestamp'][:10]} {title} | {ins.get('views','-')} | {ins.get('reach','-')} | "
                 f"{round(ins.get('ig_reels_avg_watch_time',0)/1000,1)}s | {ins.get('shares','-')} | {ins.get('saved','-')} | "
                 f"{m.get('like_count')} | {m.get('comments_count')} | {a}/{b} |")
f = get(IG, fields="followers_count")["followers_count"]
txt = f"### Followers: {f}\n\n" + "\n".join(lines) + "\n"
print(txt); open(os.environ.get("GITHUB_STEP_SUMMARY", "/dev/null"), "a").write(txt)
