"""Facebook pages via Meta Graph API (official): posts + public comments.

Works for pages your token can read: your own pages, and other public pages
only if Meta has approved "Page Public Content Access" for your app.
Privacy: commenter names/IDs are NOT stored.
"""
from analysis import make_id
from . import NotConfigured, env, get_json, parse_iso

NAME = "facebook"
LABEL = "Facebook pages (posts + comments)"


def _base() -> str:
    return f"https://graph.facebook.com/{env('META_GRAPH_VERSION', 'v23.0')}"


def is_configured(_env=None) -> bool:
    return bool(env("META_ACCESS_TOKEN") and env("FB_PAGE_IDS"))


def collect(cfg: dict, _env=None) -> list[dict]:
    if not is_configured():
        raise NotConfigured("META_ACCESS_TOKEN / FB_PAGE_IDS missing")
    token = env("META_ACCESS_TOKEN")
    fcfg = cfg.get("facebook") or {}
    n_posts = int(fcfg.get("posts_per_page", 15))
    n_comments = int(fcfg.get("comments_per_post", 100))
    items, errors = [], []

    for page_id in [p.strip() for p in env("FB_PAGE_IDS").split(",") if p.strip()]:
        try:
            page = get_json(f"{_base()}/{page_id}", {"fields": "name", "access_token": token})
            page_name = page.get("name", page_id)
            fields = (
                "id,message,created_time,permalink_url,shares,"
                "reactions.summary(total_count).limit(0),"
                f"comments.summary(total_count).filter(stream).limit({n_comments}){{id,message,created_time,like_count,permalink_url}}"
            )
            posts = get_json(f"{_base()}/{page_id}/posts",
                             {"fields": fields, "limit": n_posts, "access_token": token})
            for p in posts.get("data", []):
                url = p.get("permalink_url")
                items.append({
                    "id": make_id("facebook", p["id"]),
                    "platform": "facebook", "kind": "post",
                    "source_name": page_name, "url": url, "title": None,
                    "text": p.get("message") or "",
                    "published_at": parse_iso(p.get("created_time")),
                    "likes": (p.get("reactions") or {}).get("summary", {}).get("total_count"),
                    "comments": (p.get("comments") or {}).get("summary", {}).get("total_count"),
                    "shares": (p.get("shares") or {}).get("count"),
                })
                for c in (p.get("comments") or {}).get("data", []):
                    if not c.get("message"):
                        continue
                    items.append({
                        "id": make_id("facebook", c["id"]),
                        "platform": "facebook", "kind": "comment",
                        "source_name": None,  # do not store commenter identity
                        "url": c.get("permalink_url") or url, "parent_url": url,
                        "title": None, "text": c["message"],
                        "published_at": parse_iso(c.get("created_time")),
                        "likes": c.get("like_count"),
                        "_context": p.get("message") or "",
                    })
        except Exception as exc:
            errors.append(f"page {page_id}: {exc}")

    if errors and not items:
        raise RuntimeError("; ".join(errors[:3]))
    return items
