#!/usr/bin/env python3
"""Research agent: finds outlier Shorts in the AI tools niche.

An outlier is a Short with many more views than its channel normally gets.
Score = the Short's views / the median views of that channel's last 30 uploads.

Usage: python3 research.py [out.json] [days=30]
Needs a YouTube Data API key. In the cloud environment the network proxy adds
it to every request to www.googleapis.com. Locally, set YT_API_KEY.
Quota: about 700 of the free 10,000 daily units per run.
"""
import json, os, re, statistics, sys, unicodedata, datetime as dt
import requests

API = "https://www.googleapis.com/youtube/v3/"
KEY = os.environ.get("YT_API_KEY", "proxy-injected")
HERE = os.path.dirname(os.path.abspath(__file__))
QUERIES_FILE = os.path.join(HERE, "..", "data", "search-queries.txt")
WATCHLIST = os.path.join(HERE, "..", "data", "watchlist.json")
COMPETITORS = os.path.join(HERE, "..", "data", "competitors.json")

def get(endpoint, **params):
    r = requests.get(API + endpoint, params=params,
                     headers={"X-Goog-Api-Key": KEY}, timeout=30)
    if r.status_code != 200:
        sys.exit(f"YouTube API error {r.status_code} on {endpoint}: {r.text[:300]}")
    return r.json()

def seconds(iso):
    m = re.match(r"PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", iso or "")
    if not m: return 0
    h, mi, s = (int(x or 0) for x in m.groups())
    return h * 3600 + mi * 60 + s

def videos(ids):
    out = []
    for i in range(0, len(ids), 50):
        out += get("videos", part="snippet,statistics,contentDetails",
                   id=",".join(ids[i:i + 50]))["items"]
    return out

def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "research.json"
    days = int(sys.argv[2]) if len(sys.argv) > 2 else 30
    since = (dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=days)).strftime("%Y-%m-%dT%H:%M:%SZ")
    queries = [q.strip() for q in open(QUERIES_FILE) if q.strip() and not q.startswith("#")]

    # 1. Search: recent short videos per query, most viewed first (100 units each).
    found = {}
    for q in queries:
        res = get("search", part="snippet", q=q, type="video", videoDuration="short",
                  publishedAfter=since, order="viewCount", maxResults=25,
                  relevanceLanguage="en")
        for it in res["items"]:
            found[it["id"]["videoId"]] = q

    # 1b. The 10 competitor channels: their last 30 uploads (1 unit each), like the reference reel.
    if os.path.exists(COMPETITORS):
        for c in json.load(open(COMPETITORS))["channels"]:
            try:
                items = get("playlistItems", part="contentDetails", maxResults=30,
                            playlistId="UU" + c["channel_id"][2:])["items"]
            except SystemExit:
                continue
            for x in items:
                if x["contentDetails"].get("videoPublishedAt", "") >= since:
                    found.setdefault(x["contentDetails"]["videoId"], "competitor: " + c["name"])

    # 2. Stats for every hit (1 unit per 50 videos). Keep Shorts only (60 s or less).
    shorts = [v for v in videos(list(found)) if seconds(v["contentDetails"]["duration"]) <= 60]

    # 3. Each channel's normal: median views of its last 30 uploads (2 units per channel).
    channels = {v["snippet"]["channelId"] for v in shorts}
    normal, info = {}, {}
    for i in range(0, len(channels), 50):
        batch = list(channels)[i:i + 50]
        for c in get("channels", part="contentDetails,statistics,snippet", id=",".join(batch))["items"]:
            info[c["id"]] = {"name": c["snippet"]["title"],
                             "subs": int(c["statistics"].get("subscriberCount", 0)),
                             "uploads": c["contentDetails"]["relatedPlaylists"]["uploads"]}
    for cid, c in info.items():
        try:
            items = get("playlistItems", part="contentDetails", playlistId=c["uploads"], maxResults=30)["items"]
        except SystemExit:
            continue
        ids = [x["contentDetails"]["videoId"] for x in items]
        views = [int(v["statistics"].get("viewCount", 0)) for v in videos(ids)]
        if len(views) >= 5:
            normal[cid] = max(statistics.median(views), 1)

    # 4. Score and rank. Skip channels too small to compare (normal under 500 views)
    # and titles that are mostly not English, since our channel is English.
    rows, skipped = [], 0
    for v in shorts:
        cid = v["snippet"]["channelId"]
        if cid not in normal: continue
        title = v["snippet"]["title"]
        letters = [ch for ch in title if unicodedata.category(ch)[0] in "LM"]
        english = sum(ch.isascii() for ch in letters) / max(len(letters), 1) > 0.9
        hindi_words = re.search(r"\b(kaise|banaye|karo|mein|wali|kare|tumhara|hai)\b", title, re.I)
        if normal[cid] < 500 or not english or hindi_words:
            skipped += 1
            continue
        views = int(v["statistics"].get("viewCount", 0))
        rows.append({
            "score": round(views / normal[cid], 1),
            "views": views,
            "channel_normal": int(normal[cid]),
            "title": v["snippet"]["title"],
            "channel": info[cid]["name"],
            "subs": info[cid]["subs"],
            "published": v["snippet"]["publishedAt"][:10],
            "url": f"https://www.youtube.com/shorts/{v['id']}",
            "video_id": v["id"],
            "query": found[v["id"]],
        })
    rows.sort(key=lambda r: r["score"], reverse=True)

    # 5. Remember channels that produced outliers (the watchlist grows each run).
    wl = json.load(open(WATCHLIST)) if os.path.exists(WATCHLIST) else {}
    for r in rows:
        if r["score"] >= 3:
            wl.setdefault(r["channel"], 0)
            wl[r["channel"]] += 1
    json.dump(dict(sorted(wl.items(), key=lambda x: -x[1])), open(WATCHLIST, "w"), indent=1)

    json.dump({"date": dt.date.today().isoformat(), "days": days, "outliers": rows},
              open(out, "w"), indent=1, ensure_ascii=False)
    print(f"{len(rows)} Shorts scored ({skipped} skipped: tiny channel or not English). Top 10:")
    for r in rows[:10]:
        print(f"{r['score']:>6}x  {r['views']:>9,}  {r['channel'][:22]:<22}  {r['title'][:60]}")

if __name__ == "__main__":
    main()
