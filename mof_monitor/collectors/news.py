"""News via Google News RSS (Arabic + English, Egypt edition) and optional outlet RSS feeds."""
import calendar
import re
from datetime import datetime, timezone
from html import unescape
from urllib.parse import quote_plus

import feedparser

from analysis import make_id
from . import HTTP, TIMEOUT, iso

NAME = "news"
LABEL = "News (Google News + RSS)"

_TAG = re.compile(r"<[^>]+>")


def is_configured(_env=None) -> bool:
    return True


def _feed_url(query: str, lookback: str, lang: str) -> str:
    q = quote_plus(f"{query} when:{lookback}")
    if lang == "ar":
        return f"https://news.google.com/rss/search?q={q}&hl=ar&gl=EG&ceid=EG:ar"
    return f"https://news.google.com/rss/search?q={q}&hl=en-US&gl=US&ceid=US:en"


def _parse(url: str) -> list:
    r = HTTP.get(url, timeout=TIMEOUT)
    r.raise_for_status()
    return feedparser.parse(r.content).entries


def _entry_to_item(e, lang_hint: str | None) -> dict:
    published = None
    if getattr(e, "published_parsed", None):
        published = iso(datetime.fromtimestamp(calendar.timegm(e.published_parsed), tz=timezone.utc))
    source = getattr(getattr(e, "source", None), "title", None) or ""
    title = unescape(e.get("title", ""))
    if source and title.endswith(f" - {source}"):
        title = title[: -len(source) - 3]
    summary = unescape(_TAG.sub(" ", e.get("summary", ""))).strip()
    if summary.startswith(title[:40]):
        summary = ""  # Google News summaries just repeat the headline
    return {
        "id": make_id("news", e.get("id") or e.get("link")),
        "platform": "news",
        "kind": "article",
        "source_name": source or None,
        "url": e.get("link"),
        "title": title,
        "text": summary,
        "lang": lang_hint,
        "published_at": published,
    }


def collect(cfg: dict, _env=None) -> list[dict]:
    ncfg = cfg.get("news") or {}
    lookback = ncfg.get("lookback", "2d")
    items, errors = [], []
    jobs = [(q, "ar") for q in ncfg.get("queries_ar", [])] + [(q, "en") for q in ncfg.get("queries_en", [])]
    for query, lang in jobs:
        try:
            for e in _parse(_feed_url(query, lookback, lang)):
                items.append(_entry_to_item(e, lang))
        except Exception as exc:  # keep going if one query fails
            errors.append(f"{query}: {exc}")
    for url in ncfg.get("extra_rss", []) or []:
        try:
            for e in _parse(url):
                items.append(_entry_to_item(e, None))
        except Exception as exc:
            errors.append(f"{url}: {exc}")

    # Media 360 outlets (Arabic, kept as local coverage): topic + site, 5 sites per query
    sites = ncfg.get("outlet_sites_ar") or []
    otopic = ncfg.get("outlet_topic_ar", "")
    for i in range(0, len(sites), 5):
        q = f"{otopic} (" + " OR ".join(f"site:{x}" for x in sites[i:i + 5]) + ")"
        try:
            for e in _parse(_feed_url(q, lookback, "ar")):
                items.append(_entry_to_item(e, "ar"))
        except Exception as exc:
            errors.append(f"outlets: {exc}")

    # Public voices: '"name" + topic' (one query per person; spelling variants skipped)
    vtopic = ncfg.get("voice_topic_ar", "")
    seen = set()
    for g in (cfg.get("voices") or {}).values():
        for name in g.get("names", []):
            key = name.replace("أ", "ا").replace("إ", "ا")
            if key in seen or not any("\u0600" <= ch <= "\u06FF" for ch in name):
                continue
            seen.add(key)
            try:
                for e in _parse(_feed_url(f'"{name}" {vtopic}', lookback, "ar")):
                    items.append(_entry_to_item(e, "ar"))
            except Exception as exc:
                errors.append(f"{name}: {exc}")

    # Foreign media on Egypt: site-restricted queries, 5 outlets per query
    icfg = ncfg.get("international") or {}
    ilook = icfg.get("lookback", "7d")
    intl_jobs = []
    for lang, key, topic, country in (("en", "outlets_en", icfg.get("topic", ""), "Egypt"),
                                      ("ar", "outlets_ar", icfg.get("topic_ar", ""), "مصر")):
        outlets = icfg.get(key) or []
        for i in range(0, len(outlets), 5):
            sites = " OR ".join(f"site:{o}" for o in outlets[i:i + 5])
            intl_jobs.append((f"{country} {topic} ({sites})", lang))
    intl_ids = set()
    for query, lang in intl_jobs:
        try:
            for e in _parse(_feed_url(query, ilook, lang)):
                it = _entry_to_item(e, lang)
                it["origin"] = "international"
                intl_ids.add(it["id"])
                items.append(it)
        except Exception as exc:
            errors.append(f"{query[:40]}: {exc}")

    names = {n.strip().lower() for n in icfg.get("outlet_names") or []}
    for it in items:
        if it["id"] not in intl_ids:
            it["origin"] = "international" if (it.get("source_name") or "").strip().lower() in names else "local"

    if errors and not items:
        raise RuntimeError("; ".join(errors[:3]))
    return items
