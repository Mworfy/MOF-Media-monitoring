"""YouTube Data API v3: recent videos for each query + their public comments.

Privacy: commenter names/IDs are NOT stored — only comment text and like counts.
"""
from datetime import datetime, timedelta, timezone

from analysis import make_id
from . import NotConfigured, env, get_json, iso, parse_iso

NAME = "youtube"
LABEL = "YouTube (videos + comments)"
API = "https://www.googleapis.com/youtube/v3"


def is_configured(_env=None) -> bool:
    return bool(env("YOUTUBE_API_KEY"))


def collect(cfg: dict, _env=None) -> list[dict]:
    key = env("YOUTUBE_API_KEY")
    if not key:
        raise NotConfigured("YOUTUBE_API_KEY missing")
    ycfg = cfg.get("youtube") or {}
    since = iso(datetime.now(timezone.utc) - timedelta(hours=int(ycfg.get("lookback_hours", 48))))
    per_q = int(ycfg.get("max_videos_per_query", 10))
    max_comments = int(ycfg.get("max_comments_per_video", 100))

    video_ids: dict[str, str] = {}  # id -> matched query
    for q in ycfg.get("queries", []):
        data = get_json(f"{API}/search", {
            "key": key, "part": "id", "q": q, "type": "video", "order": "date",
            "publishedAfter": since, "regionCode": "EG", "relevanceLanguage": "ar",
            "maxResults": per_q,
        })
        for it in data.get("items", []):
            video_ids.setdefault(it["id"]["videoId"], q)
    for ch in ycfg.get("channels", []) or []:
        data = get_json(f"{API}/search", {
            "key": key, "part": "id", "channelId": ch, "type": "video", "order": "date",
            "publishedAfter": since, "maxResults": per_q,
        })
        for it in data.get("items", []):
            video_ids.setdefault(it["id"]["videoId"], ch)

    items = []
    ids = list(video_ids)
    for i in range(0, len(ids), 50):
        data = get_json(f"{API}/videos", {
            "key": key, "part": "snippet,statistics", "id": ",".join(ids[i:i + 50]),
        })
        for v in data.get("items", []):
            sn, st = v["snippet"], v.get("statistics", {})
            url = f"https://www.youtube.com/watch?v={v['id']}"
            items.append({
                "id": make_id("youtube", v["id"]),
                "platform": "youtube", "kind": "video",
                "source_name": sn.get("channelTitle"),
                "url": url, "title": sn.get("title"),
                "text": (sn.get("description") or "")[:1500],
                "published_at": parse_iso(sn.get("publishedAt")),
                "likes": _int(st.get("likeCount")), "comments": _int(st.get("commentCount")),
                "views": _int(st.get("viewCount")),
            })
            if _int(st.get("commentCount")):
                items.extend(_comments(key, v["id"], url, sn.get("title", ""), max_comments))
    return items


def _comments(key: str, video_id: str, video_url: str, video_title: str, limit: int) -> list[dict]:
    out, token = [], None
    while len(out) < limit:
        params = {"key": key, "part": "snippet", "videoId": video_id, "maxResults": min(100, limit),
                  "order": "relevance", "textFormat": "plainText"}
        if token:
            params["pageToken"] = token
        try:
            data = get_json(f"{API}/commentThreads", params)
        except RuntimeError:  # comments disabled
            break
        for th in data.get("items", []):
            c = th["snippet"]["topLevelComment"]["snippet"]
            out.append({
                "id": make_id("youtube", th["id"]),
                "platform": "youtube", "kind": "comment",
                "source_name": None,  # do not store commenter identity
                "url": f"{video_url}&lc={th['id']}", "parent_url": video_url,
                "title": None, "text": c.get("textDisplay"),
                "published_at": parse_iso(c.get("publishedAt")),
                "likes": _int(c.get("likeCount")),
                "comments": _int(th["snippet"].get("totalReplyCount")),
                "_context": video_title,
            })
        token = data.get("nextPageToken")
        if not token:
            break
    return out[:limit]


def _int(v):
    try:
        return int(v)
    except (TypeError, ValueError):
        return None
