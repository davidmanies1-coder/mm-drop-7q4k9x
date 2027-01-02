#!/usr/bin/env python3
"""Daily auto-poster for Mohamed's Million.
Looks for queue/<YYYY-MM-DD>.mp4 + .json (date in Pacific time), posts it to
Instagram (Reel), Facebook Page (Reel) and YouTube (Short), then the workflow deletes the file.
Keys come ONLY from environment variables (GitHub Secrets). Nothing secret is stored in the repo.

queue/<date>.json example:
{"caption": "Instagram/Facebook caption...", "yt_title": "Title #shorts",
 "yt_description": "...", "comment": "A = ... / B = ...  Comment A or B!",
 "trial": false}
"""
import os, sys, json, time, datetime, zoneinfo, requests

G = "https://graph.facebook.com/v21.0"
TOKEN = os.environ.get("META_TOKEN", "")
IG_ID = os.environ.get("IG_USER_ID", "")
PAGE_ID = os.environ.get("FB_PAGE_ID", "")
REPO = os.environ["GITHUB_REPOSITORY"]
BRANCH = os.environ.get("GITHUB_REF_NAME", "main")

def today():
    return datetime.datetime.now(zoneinfo.ZoneInfo("America/Los_Angeles")).date().isoformat()

def chk(r):
    if r.status_code >= 400:
        raise RuntimeError(f"{r.status_code} {r.text[:400]}")
    return r.json()

def instagram(url, meta):
    p = {"media_type": "REELS", "video_url": url, "caption": meta.get("caption", ""), "access_token": TOKEN}
    if meta.get("trial"):
        p["trial_params"] = json.dumps({"graduation_strategy": "SS_PERFORMANCE"})
    cid = chk(requests.post(f"{G}/{IG_ID}/media", data=p))["id"]
    for _ in range(60):                       # wait up to 10 min for Instagram to process
        s = chk(requests.get(f"{G}/{cid}", params={"fields": "status_code", "access_token": TOKEN}))["status_code"]
        if s == "FINISHED": break
        if s == "ERROR": raise RuntimeError("Instagram could not process the video")
        time.sleep(10)
    mid = chk(requests.post(f"{G}/{IG_ID}/media_publish", data={"creation_id": cid, "access_token": TOKEN}))["id"]
    if meta.get("comment"):
        chk(requests.post(f"{G}/{mid}/comments", data={"message": meta["comment"], "access_token": TOKEN}))
    return mid

def facebook(url, meta):
    st = chk(requests.post(f"{G}/{PAGE_ID}/video_reels", data={"upload_phase": "start", "access_token": TOKEN}))
    vid = st["video_id"]
    chk(requests.post(f"https://rupload.facebook.com/video-upload/v21.0/{vid}",
                      headers={"Authorization": f"OAuth {TOKEN}", "file_url": url}))
    chk(requests.post(f"{G}/{PAGE_ID}/video_reels", data={"upload_phase": "finish", "video_id": vid,
        "video_state": "PUBLISHED", "description": meta.get("caption", ""), "access_token": TOKEN}))
    return vid

def youtube(path, meta):
    tok = chk(requests.post("https://oauth2.googleapis.com/token", data={
        "client_id": os.environ["YT_CLIENT_ID"], "client_secret": os.environ["YT_CLIENT_SECRET"],
        "refresh_token": os.environ["YT_REFRESH_TOKEN"], "grant_type": "refresh_token"}))["access_token"]
    body = {"snippet": {"title": meta.get("yt_title", "Mohamed's Million #shorts")[:100],
                        "description": meta.get("yt_description", meta.get("caption", "")), "categoryId": "24"},
            "status": {"privacyStatus": "public", "selfDeclaredMadeForKids": False}}
    r = requests.post("https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status",
                      headers={"Authorization": f"Bearer {tok}", "Content-Type": "application/json",
                               "X-Upload-Content-Type": "video/mp4"}, json=body)
    if r.status_code >= 400: raise RuntimeError(r.text[:400])
    with open(path, "rb") as f:
        return chk(requests.put(r.headers["Location"], headers={"Authorization": f"Bearer {tok}",
                                "Content-Type": "video/mp4"}, data=f))["id"]

def main():
    d = sys.argv[1] if len(sys.argv) > 1 else today()
    mp4, js = f"queue/{d}.mp4", f"queue/{d}.json"
    if not os.path.exists(mp4):
        print(f"Nothing queued for {d}."); return
    meta = json.load(open(js)) if os.path.exists(js) else {}
    url = f"https://raw.githubusercontent.com/{REPO}/{BRANCH}/{mp4}"
    out, failed = {}, False
    for name, fn, arg, need in [("instagram", instagram, url, TOKEN and IG_ID),
                                ("facebook", facebook, url, TOKEN and PAGE_ID),
                                ("youtube", youtube, mp4, os.environ.get("YT_REFRESH_TOKEN"))]:
        if not need: print(f"{name}: skipped (no key set)"); continue
        try: out[name] = fn(arg, meta); print(f"{name}: posted {out[name]}")
        except Exception as e: failed = True; print(f"{name}: FAILED {e}")
    with open(os.environ.get("GITHUB_STEP_SUMMARY", "/dev/null"), "a") as s:
        s.write(f"### Posted {d}\n```\n{json.dumps(out, indent=1)}\n```\n")
    if failed: sys.exit(1)

if __name__ == "__main__":
    main()
