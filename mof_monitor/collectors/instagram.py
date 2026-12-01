"""Instagram via Meta Graph API (official):
  * Hashtag search  -> recent public posts using each hashtag (max 30 unique tags / 7 days)
  * Business Discovery -> recent posts of public business/creator accounts
Requires META_ACCESS_TOKEN and IG_USER_ID (an Instagram professional account).
"""
from analysis import make_id
from . import NotConfigured, env, get_json, parse_iso

NAME = "instagram"
LABEL = "Instagram (hashtags + public accounts)"
FIELDS = "id,caption,media_type,permalink,timestamp,like_count,comments_count"


def _base() -> str:
    return f"https://graph.facebook.com/{env('META_GRAPH_VERSION', 'v23.0')}"


def is_configured(_env=None) -> bool:
    return bool(env("META_ACCESS_TOKEN") and env("IG_USER_ID"))


def collect(cfg: dict, _env=None) -> list[dict]:
    if not is_configured():
        raise NotConfigured("META_ACCESS_TOKEN / IG_USER_ID missing")
    token, ig_user = env("META_ACCESS_TOKEN"), env("IG_USER_ID")
    icfg = cfg.get("instagram") or {}
    items, errors = [], []

    for tag in icfg.get("hashtags", []) or []:
        try:
            found = get_json(f"{_base()}/ig_hashtag_search",
                             {"user_id": ig_user, "q": tag, "access_token": token})
            if not found.get("data"):
                continue
            hid = found["data"][0]["id"]
            media = get_json(f"{_base()}/{hid}/recent_media",
                             {"user_id": ig_user, "fields": FIELDS, "limit": 50, "access_token": token})
            for m in media.get("data", []):
                items.append(_media(m, f"#{tag}"))
        except Exception as exc:
            errors.append(f"#{tag}: {exc}")

    n = int(icfg.get("posts_per_account", 15))
    for username in icfg.get("accounts", []) or []:
        try:
            fields = (f"business_discovery.username({username})"
                      f"{{username,name,followers_count,media.limit({n}){{{FIELDS}}}}}")
            data = get_json(f"{_base()}/{ig_user}", {"fields": fields, "access_token": token})
            bd = data.get("business_discovery", {})
            for m in (bd.get("media") or {}).get("data", []):
                items.append(_media(m, f"@{bd.get('username', username)}"))
        except Exception as exc:
            errors.append(f"@{username}: {exc}")

    if errors and not items:
        raise RuntimeError("; ".join(errors[:3]))
    return items


def _media(m: dict, source: str) -> dict:
    return {
        "id": make_id("instagram", m["id"]),
        "platform": "instagram", "kind": "post",
        "source_name": source,  # hashtag or public business account — not the private poster
        "url": m.get("permalink"), "title": None,
        "text": m.get("caption") or "",
        "published_at": parse_iso(m.get("timestamp")),
        "likes": m.get("like_count"), "comments": m.get("comments_count"),
    }
