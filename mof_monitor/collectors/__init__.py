"""Collectors. Each module exposes NAME, LABEL, is_configured(env) and collect(cfg, env) -> list[dict]."""
import os
from datetime import datetime, timezone

import requests

HTTP = requests.Session()
HTTP.headers["User-Agent"] = "MediaMonitor/1.0 (+public-news-rss)"
TIMEOUT = 25


class NotConfigured(Exception):
    """Raised when a collector's credentials are missing."""


def env(key: str, default: str = "") -> str:
    return (os.environ.get(key) or default).strip()


def iso(dt: datetime | None) -> str | None:
    if dt is None:
        return None
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc).replace(microsecond=0).isoformat()


def parse_iso(s: str | None) -> str | None:
    if not s:
        return None
    try:
        return iso(datetime.fromisoformat(s.replace("Z", "+00:00").replace("+0000", "+00:00")))
    except ValueError:
        return None


def get_json(url: str, params: dict) -> dict:
    r = HTTP.get(url, params=params, timeout=TIMEOUT)
    try:
        data = r.json()
    except ValueError:
        r.raise_for_status()
        raise
    if r.status_code >= 400 or "error" in data:
        err = data.get("error", {})
        msg = err.get("message") if isinstance(err, dict) else str(err)
        raise RuntimeError(f"HTTP {r.status_code}: {msg or r.text[:200]}")
    return data
