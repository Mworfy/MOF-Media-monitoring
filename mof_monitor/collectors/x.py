"""X (Twitter) via the official API v2 recent search (last 7 days).

Needs X_BEARER_TOKEN in .env — X's search endpoint requires a paid developer plan; the free tier
cannot search. Privacy: the author's handle is kept only for public accounts with a meaningful
audience (verified, or 10k+ followers) — ordinary citizens' handles are not stored.
"""
from datetime import datetime, timedelta, timezone

from analysis import make_id
from . import NotConfigured, env, get_json, parse_iso

NAME = "x"
LABEL = "X (Twitter)"
API = "https://api.x.com/2/tweets/search/recent"


def is_configured(_env=None) -> bool:
    return bool(env("X_BEARER_TOKEN"))


def collect(cfg: dict, _env=None) -> list[dict]:
    token = env("X_BEARER_TOKEN")
    if not token:
        raise NotConfigured("X_BEARER_TOKEN missing (X search needs a paid developer plan)")
    import requests
    xcfg = cfg.get("x") or {}
    since = (datetime.now(timezone.utc) - timedelta(hours=int(xcfg.get("lookback_hours", 168)) - 1)).strftime("%Y-%m-%dT%H:%M:%SZ")
    items, errors = [], []
    for q in xcfg.get("queries", []):
        try:
            r = requests.get(API, headers={"Authorization": f"Bearer {token}"}, timeout=30, params={
                "query": q, "max_results": int(xcfg.get("max_per_query", 100)), "start_time": since,
                "tweet.fields": "created_at,public_metrics,lang,author_id",
                "expansions": "author_id", "user.fields": "username,name,verified,public_metrics"})
            data = r.json()
            if r.status_code >= 400:
                raise RuntimeError(f"HTTP {r.status_code}: {data.get('title') or data.get('detail') or data}")
            users = {u["id"]: u for u in (data.get("includes") or {}).get("users", [])}
            for tw in data.get("data", []) or []:
                u = users.get(tw.get("author_id"), {})
                public = u.get("verified") or (u.get("public_metrics") or {}).get("followers_count", 0) >= 10000
                m = tw.get("public_metrics") or {}
                items.append({
                    "id": make_id("x", tw["id"]), "platform": "x", "kind": "post",
                    "source_name": (f"@{u.get('username')}" if public and u.get("username") else None),
                    "url": f"https://x.com/i/web/status/{tw['id']}", "title": None, "text": tw.get("text", ""),
                    "lang": tw.get("lang"), "published_at": parse_iso(tw.get("created_at")),
                    "likes": m.get("like_count"), "comments": m.get("reply_count"),
                    "shares": (m.get("retweet_count") or 0) + (m.get("quote_count") or 0), "views": m.get("impression_count"),
                })
        except Exception as exc:
            errors.append(f"{q[:30]}: {exc}")
    if errors and not items:
        raise RuntimeError("; ".join(errors[:2]))
    return items
