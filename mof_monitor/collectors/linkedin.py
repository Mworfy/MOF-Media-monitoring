"""LinkedIn via the official Community Management API: the Ministry's OWN LinkedIn page —
its posts and the public comments on them.

Needs LINKEDIN_ACCESS_TOKEN (an admin of the page, app approved by LinkedIn for the Community
Management API) and LINKEDIN_ORG_ID (the page's numeric organization id). LinkedIn offers no
public post-search API, so other people's posts cannot be collected automatically.
Privacy: commenter names are not stored.
"""
from datetime import datetime, timedelta, timezone
from urllib.parse import quote

from analysis import make_id
from . import NotConfigured, env, iso

NAME = "linkedin"
LABEL = "LinkedIn (Ministry page)"
API = "https://api.linkedin.com/rest"


def is_configured(_env=None) -> bool:
    return bool(env("LINKEDIN_ACCESS_TOKEN") and env("LINKEDIN_ORG_ID"))


def _version() -> str:
    # LinkedIn requires a recent YYYYMM version header; use last month unless one is set
    v = env("LINKEDIN_VERSION")
    if v:
        return v
    d = datetime.now(timezone.utc).replace(day=1) - timedelta(days=1)
    return d.strftime("%Y%m")


def _ms(ts):
    try:
        return iso(datetime.fromtimestamp(int(ts) / 1000, tz=timezone.utc))
    except (TypeError, ValueError):
        return None


def collect(cfg: dict, _env=None) -> list[dict]:
    if not is_configured():
        raise NotConfigured("LINKEDIN_ACCESS_TOKEN / LINKEDIN_ORG_ID missing")
    import requests
    h = {"Authorization": f"Bearer {env('LINKEDIN_ACCESS_TOKEN')}", "LinkedIn-Version": _version(),
         "X-Restli-Protocol-Version": "2.0.0"}
    org = f"urn:li:organization:{env('LINKEDIN_ORG_ID')}"
    lcfg = cfg.get("linkedin") or {}
    r = requests.get(f"{API}/posts", headers=h, timeout=30,
                     params={"author": org, "q": "author", "count": int(lcfg.get("posts", 20)), "sortBy": "LAST_MODIFIED"})
    if r.status_code >= 400:
        raise RuntimeError(f"HTTP {r.status_code}: {r.text[:200]}")
    items = []
    for p in r.json().get("elements", []):
        urn = p.get("id", "")
        url = f"https://www.linkedin.com/feed/update/{urn}/"
        items.append({"id": make_id("linkedin", urn), "platform": "linkedin", "kind": "post", "source_name": "LinkedIn page",
                      "url": url, "title": None, "text": p.get("commentary", ""), "published_at": _ms(p.get("publishedAt"))})
        try:
            c = requests.get(f"{API}/socialActions/{quote(urn, safe='')}/comments", headers=h, timeout=30,
                             params={"count": int(lcfg.get("comments_per_post", 50))})
            for cm in (c.json().get("elements", []) if c.status_code == 200 else []):
                text = ((cm.get("message") or {}).get("text")) or ""
                if text:
                    items.append({"id": make_id("linkedin", cm.get("id") or cm.get("$URN") or text[:40]), "platform": "linkedin",
                                  "kind": "comment", "source_name": None, "url": url, "parent_url": url, "title": None,
                                  "text": text, "published_at": _ms((cm.get("created") or {}).get("time")),
                                  "_context": p.get("commentary", "")})
        except Exception:
            continue
    return items
