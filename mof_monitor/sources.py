"""Free discovery & second-opinion sources for MoF Shield (besides urlscan.io and certificate logs).

  * OpenPhish  — free community feed of fresh phishing URLs (no key; ~300 links per update)
  * PhishStats — reported phishing pages, searchable by page title (50 requests/day without a key;
                 a free account key in PHISHSTATS_API_KEY raises the limit)
  * HackerTarget — reverse-IP: other domains seen on a campaign's server (20 lookups/day free)
  * Name families — campaigns reuse name patterns (osprey-copperheath.shop, grebe-copperheath.shop…):
                 certificate logs (crt.sh) are searched for each family word
  * AlienVault OTX — passive DNS: every domain name seen pointing at a server (free, no key)
  * Lookyloo (CIRCL) — free public capture service; flagged live pages are submitted for an
                 independent second capture (kept unlisted) and linked as evidence

Every function returns candidates as {host: {"url":…, "via":…, …}} and never raises.
"""
import os
import re
from urllib.parse import urlparse

import requests

UA = {"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 14_0) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131 Safari/537.36"}
_EG_HINT = re.compile(r"(egypt|misr|masr|mof|maliya|eta|gov-?eg|eg-?gov|\.eg(/|$)|instapay|vodafone|fawry|kompensac|preland|lander|tawid|ta3wid|da3m|tamwin)", re.I)


def _host(url: str) -> str | None:
    try:
        h = (urlparse(url if "://" in url else "http://" + url).hostname or "").lower().strip(".")
        return h[4:] if h.startswith("www.") else (h or None)
    except ValueError:
        return None


def openphish(limit: int = 300) -> tuple[dict, list[str]]:
    """Returns (egypt_hinted candidates, all feed urls). The caller checks page titles of the rest cheaply."""
    try:
        r = requests.get("https://openphish.com/feed.txt", headers=UA, timeout=25)  # redirects to the GitHub feed
        urls = [u.strip() for u in r.text.splitlines() if u.strip().startswith("http")][:limit]
    except Exception:
        return {}, []
    out = {}
    for u in urls:
        h = _host(u)
        if h and _EG_HINT.search(u):
            out.setdefault(h, {"url": u, "via": "OpenPhish"})
    return out, urls


def phishstats(terms: list[str], max_queries: int = 6) -> dict:
    key = os.environ.get("PHISHSTATS_API_KEY", "").strip()
    headers = dict(UA, **({"X-API-Key": key} if key else {}))
    out = {}
    for term in terms[:max_queries]:
        try:
            r = requests.get("https://api.phishstats.info/api/phishing", headers=headers, timeout=30,
                             params={"_where": f"(title,like,~{term}~)", "_sort": "-id", "_size": 100})
            if r.status_code != 200:
                continue
            for row in r.json() or []:
                u = row.get("url") or ""
                h = _host(u)
                if h:
                    out.setdefault(h, {"url": u, "via": "PhishStats", "title": row.get("title"), "ip": row.get("ip"),
                                       "time": row.get("date") or ""})
        except Exception:
            continue
    return out


def reverse_ip(ips: list[str], max_lookups: int = 5) -> dict:
    out = {}
    for ip in ips[:max_lookups]:
        try:
            r = requests.get("https://api.hackertarget.com/reverseiplookup/", params={"q": ip}, headers=UA, timeout=25)
            for line in r.text.splitlines():
                h = line.strip().lower()
                if h and "." in h and " " not in h and not h.startswith(("error", "no ", "api count")):
                    out.setdefault(h, {"url": f"https://{h}/", "via": f"HackerTarget same server {ip}", "ip": ip})
        except Exception:
            continue
    return out


def name_families(domains: list[str], max_families: int = 8) -> list[str]:
    """Learn the reusable part of a campaign's throwaway names: 'osprey-copperheath.shop' -> 'copperheath'."""
    from collections import Counter
    c = Counter()
    for d in domains:
        label = d.split(".")[0]
        parts = [p for p in re.split(r"[-_]", label) if len(p) >= 6 and not p.isdigit()]
        if len(parts) >= 2:
            c[parts[-1]] += 1
    return [w for w, n in c.most_common(max_families) if n >= 2]


def crtsh_families(families: list[str], lookback_days: int = 14) -> dict:
    """Certificate-log search for each family word (finds new members before anyone reports them)."""
    import concurrent.futures as cf
    from datetime import datetime, timedelta, timezone
    since = datetime.now(timezone.utc) - timedelta(days=lookback_days)

    def q(word):
        try:
            r = requests.get("https://crt.sh/", params={"q": word, "output": "json", "exclude": "expired"}, headers=UA, timeout=45)
            return word, (r.json() if r.status_code == 200 else [])
        except Exception:
            return word, []
    out = {}
    with cf.ThreadPoolExecutor(4) as ex:
        for word, rows in ex.map(q, families):
            for row in rows:
                nb = (row.get("not_before") or "")[:19]
                try:
                    if datetime.fromisoformat(nb).replace(tzinfo=timezone.utc) < since:
                        continue
                except ValueError:
                    pass
                for name in (row.get("name_value") or "").split("\n"):
                    h = name.strip().lower().lstrip("*.")
                    if word in h:
                        out.setdefault(h, {"url": f"https://{h}/", "via": f"name family '{word}' (certificate logs)"})
    return out


def lookyloo_submit(url: str) -> str | None:
    """Ask CIRCL's public Lookyloo for an independent capture (unlisted). Returns the capture link."""
    try:
        r = requests.post("https://lookyloo.circl.lu/submit", json={"url": url, "listing": False}, headers=UA, timeout=25)
        uid = r.json() if r.status_code == 200 else None
        if isinstance(uid, str) and re.fullmatch(r"[0-9a-f-]{36}", uid):
            return f"https://lookyloo.circl.lu/tree/{uid}"
    except Exception:
        pass
    return None


def otx_passive_dns(ip: str, max_age_days: int = 60) -> dict:
    """Every domain name AlienVault OTX has seen resolving to this server (free, no key)."""
    from datetime import datetime, timedelta, timezone
    since = (datetime.now(timezone.utc) - timedelta(days=max_age_days)).strftime("%Y-%m-%d")
    out = {}
    try:
        r = requests.get(f"https://otx.alienvault.com/api/v1/indicators/IPv4/{ip}/passive_dns", headers=UA, timeout=45)
        for rec in (r.json() or {}).get("passive_dns", []) if r.status_code == 200 else []:
            h = (rec.get("hostname") or "").lower().strip(".")
            if h and "." in h and (rec.get("last") or "") >= since:
                out.setdefault(h, {"url": f"https://{h}/", "via": f"OTX passive DNS: same server {ip}", "ip": ip,
                                   "first": (rec.get("first") or "")[:10], "last": (rec.get("last") or "")[:10]})
    except Exception:
        pass
    return out
