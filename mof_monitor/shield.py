"""MoF Shield (درع المالية): detect, score and track sites impersonating the Ministry.

Pipeline (strategy document stages 1–4):
  1. Discover  — Certificate Transparency (crt.sh), look-alike domain generator + DNS,
                 links found in collected posts/comments, manual / citizen submissions.
  2. Inspect   — fetch the page's HTML only (no JavaScript, no downloads, no cookies),
                 compare images with the Ministry logo, read forms and text, query RDAP.
  3. Score     — 0–100 using the weights in config/shield.yaml.
  4. Label     — official / watch (<50) / review (50–79) / unauthorized (≥80); evidence saved;
                 takedown package prepared for human approval; hourly up/down re-check.
"""
import concurrent.futures as cf
import hashlib
import io
import json
import re
import socket
import threading
import traceback
from datetime import datetime, timedelta, timezone
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import quote, urljoin, urlparse

import requests
import urllib3
import yaml

import db
from analysis import normalize

ROOT = Path(__file__).parent
CONFIG = ROOT / "config" / "shield.yaml"
EVIDENCE = ROOT / "data" / "evidence"
LOGO = ROOT / "static" / "logo.png"
MAX_BYTES = 2_000_000
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 14_0) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126 Safari/537.36"

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
_scan_lock = threading.Lock()
state = {"running": False, "phase": None, "last_finished": None, "last_summary": None, "error": None}

SCHEMA = """
CREATE TABLE IF NOT EXISTS sites (
    domain        TEXT PRIMARY KEY,
    url           TEXT,
    final_url     TEXT,
    source        TEXT,
    first_seen    TEXT NOT NULL,
    last_checked  TEXT,
    status        TEXT,            -- official | watch | review | unauthorized | unreachable
    score         INTEGER DEFAULT 0,
    breakdown     TEXT DEFAULT '[]',
    title         TEXT,
    ip            TEXT,
    registrar     TEXT,
    registrar_abuse TEXT,
    host_org      TEXT,
    host_abuse    TEXT,
    created       TEXT,
    indicators    TEXT DEFAULT '{}',
    is_up         INTEGER,
    flagged_at    TEXT,
    taken_down_at TEXT,
    down_checks   INTEGER DEFAULT 0,
    reports_sent  TEXT DEFAULT '[]',
    note          TEXT
);
CREATE TABLE IF NOT EXISTS site_events (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    domain TEXT, at TEXT, event TEXT, detail TEXT
);
"""


def init():
    with db.connect() as c:
        c.executescript(SCHEMA)


def cfg() -> dict:
    with open(CONFIG, encoding="utf-8") as f:
        return yaml.safe_load(f) or {}


# ------------------------------------------------------------------ domains
_MULTI = {"com.eg", "net.eg", "org.eg", "edu.eg", "gov.eg", "sci.eg", "co.uk", "org.uk", "com.sa", "com.ae", "co.in", "com.tr"}


def host_of(url: str) -> str | None:
    url = url.strip()
    if not re.match(r"^[a-z]+://", url, re.I):
        url = "http://" + url
    h = (urlparse(url).hostname or "").lower().strip(".")
    if not h or "." not in h or not re.fullmatch(r"[a-z0-9.\-]+", h):
        return None
    return h[4:] if h.startswith("www.") else h


def registered(host: str) -> str:
    parts = host.split(".")
    if len(parts) >= 3 and ".".join(parts[-2:]) in _MULTI:
        return ".".join(parts[-3:])
    return ".".join(parts[-2:])


def is_official(host: str, c: dict) -> bool:
    al = c.get("allowlist") or {}
    if host in (al.get("domains") or []):
        return True
    return any(host == s or host.endswith("." + s) for s in al.get("suffixes") or [])


def is_ignored(host: str, c: dict) -> bool:
    reg = registered(host)
    return reg in ((c.get("allowlist") or {}).get("ignore") or [])


def _lev(a: str, b: str) -> int:
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca != cb)))
        prev = cur
    return prev[-1]


def _deglyph(s: str) -> str:
    return s.replace("0", "o").replace("1", "l").replace("rn", "m").replace("vv", "w")


def name_signal(host: str, c: dict) -> str | None:
    label = _deglyph(registered(host).split(".")[0])
    flat = label.replace("-", "")
    words = [w for w in (c.get("discovery") or {}).get("combo_words") or [] if w] + ["egypt", "misr", "masr"]
    for t in c.get("brand_tokens") or []:
        t2 = t.replace("-", "")
        if len(t2) <= 3:
            # short tokens (mof, eta) count only as a separate word, or glued to a known word
            # (mofrefund, egyptmof) — so "mofa" or "metamof" do not match
            if (re.search(rf"(^|[-.]){re.escape(t2)}($|[-.])", label)
                    or any(flat == t2 + w or flat.startswith(t2 + w) or flat == w + t2 or flat.endswith(w + t2) for w in words)):
                return f"domain contains “{t}”"
        elif t2 in flat:
            return f"domain contains “{t}”"
    for o in c.get("official_labels") or []:
        d = _lev(flat, o)
        if 0 < d <= (1 if len(o) <= 4 else 2):
            return f"domain is {d} letter(s) from official “{o}”"
    return None


# ------------------------------------------------------------------ HTML parsing
class _Page(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.title, self.text, self.inputs, self.images, self.links = "", [], [], [], []
        self._in_title = self._skip = False

    def handle_starttag(self, tag, attrs):
        a = {k: (v or "") for k, v in attrs}
        if tag == "title":
            self._in_title = True
        elif tag in ("script", "style", "noscript"):
            self._skip = True
        elif tag in ("input", "select", "textarea"):
            self.inputs.append(" ".join(a.get(k, "") for k in ("name", "id", "placeholder", "autocomplete", "aria-label", "type")))
        elif tag == "img":
            self.images.append(a.get("src", "") or a.get("data-src", ""))
            if a.get("alt"):
                self.text.append(a["alt"])
        elif tag == "link" and "icon" in a.get("rel", "").lower():
            self.images.insert(0, a.get("href", ""))
        elif tag == "meta" and a.get("property", "") in ("og:image",):
            self.images.append(a.get("content", ""))
        elif tag == "a" and a.get("href"):
            self.links.append(a["href"])

    def handle_endtag(self, tag):
        if tag == "title":
            self._in_title = False
        elif tag in ("script", "style", "noscript"):
            self._skip = False

    def handle_data(self, data):
        if self._in_title:
            self.title += data
        elif not self._skip and data.strip():
            self.text.append(data.strip())


def _get(url: str, max_bytes=MAX_BYTES, timeout=15):
    """GET with size cap; retries without certificate verification (phishing sites often have bad certs)."""
    for verify in (True, False):
        try:
            r = requests.get(url, headers={"User-Agent": UA, "Accept-Language": "ar,en;q=0.8"},
                             timeout=timeout, stream=True, allow_redirects=True, verify=verify)
            body = b""
            for chunk in r.iter_content(65536):
                body += chunk
                if len(body) > max_bytes:
                    break
            r.close()
            return r, body
        except requests.exceptions.SSLError:
            continue
    raise requests.exceptions.SSLError("TLS failed")


def _decode(r, body: bytes) -> str:
    """Header charset → <meta charset> → UTF-8 → Windows-1256 (common on Arabic sites)."""
    enc = None
    if "charset=" in r.headers.get("Content-Type", "").lower():
        enc = r.encoding
    if not enc:
        m = re.search(rb"<meta[^>]+charset=[\"']?([\w-]+)", body[:4000], re.I)
        enc = m.group(1).decode() if m else None
    for e in filter(None, [enc, "utf-8", "windows-1256"]):
        try:
            return body.decode(e)
        except (LookupError, UnicodeDecodeError):
            continue
    return body.decode("utf-8", errors="replace")


# ------------------------------------------------------------------ logo matching
def _dhash(img) -> int:
    from PIL import Image
    g = img.convert("L").resize((9, 8), Image.LANCZOS)
    px = list(g.getdata())
    bits = 0
    for row in range(8):
        for col in range(8):
            bits = (bits << 1) | (px[row * 9 + col] > px[row * 9 + col + 1])
    return bits


_logo_hashes = None


def _logo_refs() -> list[int]:
    global _logo_hashes
    if _logo_hashes is None:
        from PIL import Image
        im = Image.open(LOGO).convert("RGBA")
        bg = Image.new("RGBA", im.size, (255, 255, 255, 255))
        flat = Image.alpha_composite(bg, im)
        w, h = flat.size
        inner = flat.crop((int(w * .18), int(h * .18), int(w * .82), int(h * .82)))  # eagle only
        _logo_hashes = [_dhash(flat), _dhash(inner)]
    return _logo_hashes


def logo_match(base_url: str, srcs: list[str]) -> str | None:
    try:
        from PIL import Image
    except ImportError:
        return None
    refs = _logo_refs()
    seen = set()
    for src in srcs[:14]:
        if not src or src.startswith("data:") or src.lower().endswith(".svg"):
            continue
        u = urljoin(base_url, src)
        if u in seen:
            continue
        seen.add(u)
        try:
            r, body = _get(u, max_bytes=1_500_000, timeout=8)
            if r.status_code != 200:
                continue
            im = Image.open(io.BytesIO(body))
            im.seek(0)
            if im.mode in ("RGBA", "LA", "P"):
                im = im.convert("RGBA")
                bg = Image.new("RGBA", im.size, (255, 255, 255, 255))
                im = Image.alpha_composite(bg, im)
            h = _dhash(im)
            best = min(bin(h ^ ref).count("1") for ref in refs)
            if best <= 10:
                return f"image matches Ministry seal ({64 - best}/64 similarity): {u[:120]}"
        except Exception:
            continue
    return None


# ------------------------------------------------------------------ RDAP
def rdap_domain(domain: str) -> dict:
    out = {"created": None, "registrar": None, "registrar_abuse": None}
    try:
        r = requests.get(f"https://rdap.org/domain/{domain}", timeout=15, headers={"Accept": "application/rdap+json"})
        if r.status_code != 200:
            return out
        d = r.json()
        for ev in d.get("events", []):
            if ev.get("eventAction") == "registration":
                out["created"] = ev.get("eventDate")
        for ent in d.get("entities", []):
            if "registrar" in ent.get("roles", []):
                out["registrar"] = _vcard(ent, "fn")
                for sub in ent.get("entities", []):
                    if "abuse" in sub.get("roles", []):
                        out["registrar_abuse"] = _vcard(sub, "email")
    except Exception:
        pass
    return out


def rdap_ip(ip: str) -> dict:
    out = {"host_org": None, "host_abuse": None}
    try:
        r = requests.get(f"https://rdap.org/ip/{ip}", timeout=15, headers={"Accept": "application/rdap+json"})
        if r.status_code != 200:
            return out
        d = r.json()
        out["host_org"] = d.get("name")

        def walk(ents):
            for e in ents or []:
                if "abuse" in e.get("roles", []) and not out["host_abuse"]:
                    out["host_abuse"] = _vcard(e, "email")
                if "registrant" in e.get("roles", []) and _vcard(e, "fn"):
                    out["host_org"] = _vcard(e, "fn")
                walk(e.get("entities"))
        walk(d.get("entities"))
    except Exception:
        pass
    return out


def _vcard(ent: dict, field: str):
    for item in (ent.get("vcardArray") or [None, []])[1]:
        if item and item[0] == field:
            return item[3] if isinstance(item[3], str) else None
    return None


# ------------------------------------------------------------------ indicators
_PHONE = re.compile(r"(?<!\d)(?:\+20|0020|0)\s?1[0125][\s-]?\d{4}[\s-]?\d{4}(?!\d)")
_EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")
_PAYLINK = re.compile(r"https?://[^\s\"'<>]*(?:instapay|ipn\.eg|fawry|paymob|accept\.paymob|vodafone|wa\.me|t\.me)[^\s\"'<>]*", re.I)


def indicators(text: str, links: list[str]) -> dict:
    phones = sorted({re.sub(r"[\s-]", "", p) for p in _PHONE.findall(text)})[:20]
    emails = sorted({e for e in _EMAIL.findall(text) if not e.lower().endswith((".png", ".jpg"))})[:20]
    pay = sorted({l for l in links + _PAYLINK.findall(text) if _PAYLINK.match(l)})[:20]
    return {"phones": phones, "emails": emails, "payment_links": pay}


def _hits(norm_text: str, terms: list[str]) -> list[str]:
    return [t for t in terms if normalize(t).strip() and normalize(t) in norm_text]


# ------------------------------------------------------------------ inspect + score
def resolves(host: str) -> str | None:
    try:
        return socket.gethostbyname(host)
    except OSError:
        return None


def inspect(host: str, url: str | None = None, source: str = "manual") -> dict:
    c = cfg()
    sc = c.get("scoring") or {}
    res = {"domain": host, "url": url or f"https://{host}", "source": source, "breakdown": [],
           "score": 0, "status": "watch", "title": None, "final_url": None, "ip": None, "is_up": 0,
           "indicators": {}, "_html": None}

    if is_official(host, c):
        res.update(status="official", score=0)
        res["breakdown"].append({"key": "official", "points": 0, "evidence": "On the official allowlist"})
        return res

    def add(key, pts, ev):
        res["breakdown"].append({"key": key, "points": pts, "evidence": ev})

    name = name_signal(host, c)
    if name:
        add("name_lookalike", sc.get("name_lookalike", 25), name)

    reg = registered(host)
    rd = rdap_domain(reg)
    res.update(created=rd["created"], registrar=rd["registrar"], registrar_abuse=rd["registrar_abuse"])
    if rd["created"]:
        try:
            age = (datetime.now(timezone.utc) - datetime.fromisoformat(rd["created"].replace("Z", "+00:00"))).days
            if age < sc.get("young_domain_days", 30):
                add("young_domain", sc.get("young_domain", 10), f"registered {age} day(s) ago")
        except ValueError:
            pass

    ip = resolves(host)
    res["ip"] = ip
    if not ip:
        res["status"] = "unreachable"
        res["score"] = sum(b["points"] for b in res["breakdown"])
        return res
    res.update(rdap_ip(ip))

    page = None
    for candidate in ([url] if url else []) + [f"https://{host}/", f"http://{host}/"]:
        try:
            r, body = _get(candidate)
            if r.status_code < 500 and "html" in r.headers.get("Content-Type", "html"):
                page = (r, body)
                break
        except Exception:
            continue
    if not page:
        res["status"] = "unreachable"
        res["score"] = sum(b["points"] for b in res["breakdown"])
        return res

    r, body = page
    res["is_up"] = 1
    res["final_url"] = r.url
    html_text = _decode(r, body)
    res["_html"] = html_text
    p = _Page()
    try:
        p.feed(html_text)
    except Exception:
        pass
    res["title"] = p.title.strip()[:200] or None
    text = " ".join([p.title] + p.text)
    norm = normalize(text)

    # 30 — logo / branding
    logo = logo_match(r.url, p.images)
    brand = _hits(norm, c.get("brand_phrases") or [])
    if logo:
        add("logo_or_design", sc.get("logo_or_design", 30), logo)
    elif brand and (normalize(p.title) and any(normalize(b) in normalize(p.title) for b in brand)):
        add("logo_or_design", sc.get("logo_or_design", 30) // 2, f"Ministry name in page title: {', '.join(brand[:3])}")
    elif brand:
        add("brand_mention", 0, f"mentions: {', '.join(brand[:3])}")

    # 25 — asks for card / OTP / fees / transfers
    fields_norm = normalize(" ".join(p.inputs))
    sens = _hits(fields_norm, c.get("sensitive_fields") or []) or _hits(norm, [f for f in c.get("sensitive_fields") or [] if len(f) > 6])
    pay = _hits(norm, c.get("payment_hints") or [])
    if sens or (pay and p.inputs):
        add("asks_sensitive", sc.get("asks_sensitive", 25), "requests: " + ", ".join((sens + pay)[:5]))

    # 10 — scam wording
    scam = _hits(norm, c.get("scam_phrases") or [])
    if scam:
        add("scam_phrases", sc.get("scam_phrases", 10), ", ".join(scam[:5]))

    res["indicators"] = indicators(text + " " + html_text[:200000], [urljoin(r.url, l) for l in p.links])
    score = min(100, sum(b["points"] for b in res["breakdown"]))
    th = sc.get("thresholds") or {}
    res["score"] = score
    # A label needs more than one independent signal (strategy p.3)
    signals = sum(1 for b in res["breakdown"] if b["points"] > 0)
    # ...and the page itself must present the Ministry (logo or name); a look-alike domain with an
    # ordinary login form (e.g. an unrelated foreign company) stays under watch.
    brand_on_page = any(b["key"] in ("logo_or_design", "brand_mention") for b in res["breakdown"])
    if score >= th.get("unauthorized", 80) and signals >= 2 and brand_on_page:
        res["status"] = "unauthorized"
    elif score >= th.get("review", 50) and signals >= 2 and brand_on_page:
        res["status"] = "review"
    else:
        res["status"] = "watch"
    return res


# ------------------------------------------------------------------ persistence
def _event(c, domain, event, detail=""):
    c.execute("INSERT INTO site_events (domain, at, event, detail) VALUES (?,?,?,?)", (domain, db.now_iso(), event, detail[:500]))


def save(res: dict) -> dict:
    now = db.now_iso()
    html_text = res.pop("_html", None)
    with db.connect() as c:
        old = c.execute("SELECT * FROM sites WHERE domain=?", (res["domain"],)).fetchone()
        flagged_at = old["flagged_at"] if old else None
        if res["status"] in ("unauthorized", "review") and not flagged_at:
            flagged_at = now
        fields = {
            "url": res.get("url"), "final_url": res.get("final_url"), "last_checked": now,
            "status": res["status"], "score": res["score"],
            "breakdown": json.dumps(res["breakdown"], ensure_ascii=False), "title": res.get("title"),
            "ip": res.get("ip"), "registrar": res.get("registrar"), "registrar_abuse": res.get("registrar_abuse"),
            "host_org": res.get("host_org"), "host_abuse": res.get("host_abuse"), "created": res.get("created"),
            "indicators": json.dumps(res.get("indicators") or {}, ensure_ascii=False),
            "is_up": res.get("is_up", 0), "flagged_at": flagged_at,
        }
        if old:
            c.execute(f"UPDATE sites SET {', '.join(k + '=?' for k in fields)} WHERE domain=?",
                      list(fields.values()) + [res["domain"]])
            if old["status"] != res["status"]:
                _event(c, res["domain"], "status", f"{old['status']} → {res['status']} (score {res['score']})")
        else:
            fields.update(domain=res["domain"], source=res.get("source"), first_seen=now)
            c.execute(f"INSERT INTO sites ({', '.join(fields)}) VALUES ({', '.join('?' for _ in fields)})", list(fields.values()))
            _event(c, res["domain"], "detected", f"source={res.get('source')} status={res['status']} score={res['score']}")
    if html_text and res["status"] in ("unauthorized", "review"):
        d = EVIDENCE / res["domain"]
        d.mkdir(parents=True, exist_ok=True)
        stamp = now.replace(":", "")
        (d / f"{stamp}.html.txt").write_text(html_text, encoding="utf-8")  # .txt so it never renders/executes
        meta = {k: v for k, v in res.items()}
        meta["captured_at"] = now
        meta["sha256"] = hashlib.sha256(html_text.encode()).hexdigest()
        (d / f"{stamp}.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    return get(res["domain"])


def get(domain: str) -> dict | None:
    with db.connect() as c:
        r = c.execute("SELECT * FROM sites WHERE domain=?", (domain,)).fetchone()
        if not r:
            return None
        d = dict(r)
        d["events"] = [dict(e) for e in c.execute("SELECT at, event, detail FROM site_events WHERE domain=? ORDER BY id DESC LIMIT 30", (domain,))]
    for k in ("breakdown", "indicators", "reports_sent"):
        d[k] = json.loads(d[k] or ("{}" if k == "indicators" else "[]"))
    return d


def check_url(url: str, source="manual") -> dict:
    host = host_of(url)
    if not host:
        return {"error": "invalid url"}
    c = cfg()
    if is_ignored(host, c):
        return {"domain": host, "status": "platform",
                "message": "This is a social platform or link service — report the specific page to the platform."}
    return save(inspect(host, url if "://" in url else None, source))


# ------------------------------------------------------------------ discovery
def discover_ct(c: dict) -> set[str]:
    d = c.get("discovery") or {}
    since = datetime.now(timezone.utc) - timedelta(days=int(d.get("ct_lookback_days", 14)))
    found = set()

    def query(q):
        # crt.sh: a plain keyword is a fast full-text match (finds "mofegypt.com"); the %wildcard% form also
        # finds "mofrefundegypt.com" but crt.sh often rejects it with 502 when busy — best effort.
        try:
            r = requests.get(f"https://crt.sh/?q={quote(q)}&output=json&exclude=expired", timeout=60,
                             headers={"User-Agent": UA})
            return r.json() if r.status_code == 200 else []
        except Exception:
            return []

    qs = [q for kw in d.get("ct_keywords") or [] for q in (kw, f"%{kw}%")]
    with cf.ThreadPoolExecutor(4) as ex:
        results = list(ex.map(query, qs))
    for rows in results:
        try:
            for row in rows:
                nb = row.get("not_before") or row.get("entry_timestamp") or ""
                try:
                    if datetime.fromisoformat(nb[:19]).replace(tzinfo=timezone.utc) < since:
                        continue
                except ValueError:
                    pass
                for name in (row.get("name_value") or "").split("\n"):
                    h = host_of(name.replace("*.", ""))
                    if h:
                        found.add(h)
        except Exception:
            continue
    return found


def discover_combos(c: dict) -> set[str]:
    d = c.get("discovery") or {}
    names = set()
    for b in d.get("combo_brands") or []:
        for w in d.get("combo_words") or [""]:
            for sep in (["", "-"] if w else [""]):
                for tld in d.get("combo_tlds") or []:
                    names.add(f"{b}{sep}{w}.{tld}" if w else f"{b}.{tld}")
                    if w:
                        names.add(f"{w}{sep}{b}.{tld}")
    live = set()
    with cf.ThreadPoolExecutor(64) as ex:
        for name, ip in zip(names, ex.map(resolves, names)):
            if ip:
                live.add(name)
    return live


_URL = re.compile(r"(?:https?://|www\.)[^\s\"'<>()\]]+|\b[a-z0-9-]{3,}\.(?:com|net|org|online|site|info|xyz|top|live|store|shop|app|com\.eg)\b(?:/[^\s]*)?", re.I)


def discover_collected(c: dict, days: int = 3) -> dict[str, str]:
    since = (datetime.now(timezone.utc) - timedelta(days=days)).isoformat()
    out = {}
    with db.connect() as conn:
        rows = conn.execute("SELECT text, url FROM items WHERE kind IN ('comment','post','message','video') AND collected_at >= ?", (since,)).fetchall()
    for r in rows:
        for m in _URL.findall(r["text"] or ""):
            h = host_of(m)
            if h and not is_ignored(h, c):
                out.setdefault(h, m if "://" in m else None)
    return out


# ------------------------------------------------------------------ scan jobs
def run_scan(full: bool = False) -> dict:
    """full=True also runs the look-alike generator (slower; daily)."""
    if not _scan_lock.acquire(blocking=False):
        return {"started": False}
    state.update(running=True, error=None)
    summary = {"candidates": 0, "checked": 0, "new_flags": 0}
    try:
        init()
        c = cfg()
        cands: dict[str, tuple[str | None, str]] = {}
        state["phase"] = "ct"
        for h in discover_ct(c):
            cands.setdefault(h, (None, "certificate"))
        if (c.get("discovery") or {}).get("scan_collected_links", True):
            state["phase"] = "links"
            for h, u in discover_collected(c).items():
                cands.setdefault(h, (u, "social-link"))
        if full:
            state["phase"] = "lookalikes"
            for h in discover_combos(c):
                cands.setdefault(h, (None, "lookalike"))
        cands = {h: v for h, v in cands.items() if not is_ignored(h, c) and not is_official(h, c)}
        summary["candidates"] = len(cands)

        # skip domains checked in the last 24h
        cutoff = (datetime.now(timezone.utc) - timedelta(hours=24)).isoformat()
        with db.connect() as conn:
            recent = {r[0] for r in conn.execute("SELECT domain FROM sites WHERE last_checked >= ?", (cutoff,))}
        todo = [(h, u, s) for h, (u, s) in cands.items() if h not in recent]
        state["phase"] = f"inspecting {len(todo)}"

        def work(t):
            h, u, s = t
            try:
                before = get(h)
                after = save(inspect(h, u, s))
                return (before or {}).get("status") not in ("unauthorized", "review") and after["status"] in ("unauthorized", "review")
            except Exception:
                traceback.print_exc()
                return False

        with cf.ThreadPoolExecutor(6) as ex:
            for flagged in ex.map(work, todo):
                summary["checked"] += 1
                summary["new_flags"] += int(bool(flagged))
        state["phase"] = "recheck"
        recheck()
    except Exception as exc:
        traceback.print_exc()
        state["error"] = str(exc)
    finally:
        state.update(running=False, phase=None, last_finished=db.now_iso(), last_summary=summary)
        _scan_lock.release()
    return summary


def recheck():
    """Hourly: is each flagged site still up? Two failed checks in a row = taken down."""
    with db.connect() as c:
        rows = c.execute("SELECT domain, url FROM sites WHERE status IN ('unauthorized','review') AND taken_down_at IS NULL").fetchall()
    for r in rows:
        up = False
        if resolves(r["domain"]):
            try:
                resp, _ = _get(r["url"] or f"https://{r['domain']}/", max_bytes=50_000, timeout=12)
                up = resp.status_code < 400
            except Exception:
                up = False
        with db.connect() as c:
            if up:
                c.execute("UPDATE sites SET is_up=1, down_checks=0, last_checked=? WHERE domain=?", (db.now_iso(), r["domain"]))
            else:
                row = c.execute("SELECT down_checks FROM sites WHERE domain=?", (r["domain"],)).fetchone()
                n = (row["down_checks"] or 0) + 1
                done = db.now_iso() if n >= 2 else None
                c.execute("UPDATE sites SET is_up=0, down_checks=?, taken_down_at=COALESCE(taken_down_at, ?), last_checked=? WHERE domain=?",
                          (n, done, db.now_iso(), r["domain"]))
                if done:
                    _event(c, r["domain"], "down", "site no longer reachable (2 consecutive checks)")


# ------------------------------------------------------------------ actions
def set_status(domain: str, status: str, note: str | None = None):
    with db.connect() as c:
        c.execute("UPDATE sites SET status=?, note=COALESCE(?, note) WHERE domain=?", (status, note, domain))
        _event(c, domain, "analyst", f"status set to {status}" + (f": {note}" if note else ""))


def mark_reported(domain: str, channel: str):
    s = get(domain)
    sent = s["reports_sent"] + [{"channel": channel, "at": db.now_iso()}]
    with db.connect() as c:
        c.execute("UPDATE sites SET reports_sent=? WHERE domain=?", (json.dumps(sent), domain))
        _event(c, domain, "reported", channel)


def takedown_package(domain: str) -> dict:
    s = get(domain)
    if not s:
        return {}
    url = s["final_url"] or s["url"] or f"https://{domain}"
    reasons = "; ".join(f"{b['evidence']} (+{b['points']})" for b in s["breakdown"] if b["points"])
    ind = s["indicators"] or {}
    body_en = (f"Subject: Abuse report — website impersonating the Egyptian Ministry of Finance: {domain}\n\n"
               f"The website {url} impersonates the Ministry of Finance of the Arab Republic of Egypt and appears to "
               f"collect citizens' payment or personal data.\n\n"
               f"Evidence (automatically collected {s['last_checked']}):\n- {reasons}\n"
               f"- IP: {s['ip'] or 'n/a'}; hosting: {s['host_org'] or 'n/a'}; registrar: {s['registrar'] or 'n/a'}; "
               f"domain created: {s['created'] or 'n/a'}\n"
               + (f"- Phone numbers on the page: {', '.join(ind.get('phones', []))}\n" if ind.get("phones") else "")
               + (f"- Payment links: {', '.join(ind.get('payment_links', []))}\n" if ind.get("payment_links") else "")
               + "\nThe official website of the Ministry is https://www.mof.gov.eg. We request suspension of this domain/hosting.\n")
    body_ar = (f"الموضوع: بلاغ عن موقع ينتحل صفة وزارة المالية المصرية: {domain}\n\n"
               f"الموقع {url} ينتحل صفة وزارة المالية بجمهورية مصر العربية ويبدو أنه يجمع بيانات دفع أو بيانات شخصية من المواطنين.\n\n"
               f"الأدلة (جُمعت آلياً في {s['last_checked']}):\n- {reasons}\n"
               f"- عنوان IP: {s['ip'] or '—'}؛ الاستضافة: {s['host_org'] or '—'}؛ مسجل النطاق: {s['registrar'] or '—'}؛ تاريخ التسجيل: {s['created'] or '—'}\n"
               + "\nالموقع الرسمي للوزارة هو https://www.mof.gov.eg. نطلب إيقاف النطاق/الاستضافة.\n")
    return {
        "domain": domain, "url": url,
        "channels": [
            {"id": "google_safe_browsing", "label": "Google Safe Browsing", "type": "form",
             "url": f"https://safebrowsing.google.com/safebrowsing/report_phish/?url={quote(url, safe='')}"},
            {"id": "microsoft", "label": "Microsoft SmartScreen", "type": "form",
             "url": "https://www.microsoft.com/en-us/wdsi/support/report-unsafe-site-guest"},
            {"id": "netcraft", "label": "Netcraft", "type": "form", "url": "https://report.netcraft.com/report"},
            {"id": "apwg", "label": "APWG (reportphishing@apwg.org)", "type": "email", "to": "reportphishing@apwg.org"},
            {"id": "registrar", "label": f"Registrar abuse — {s['registrar'] or 'unknown'}", "type": "email", "to": s["registrar_abuse"]},
            {"id": "host", "label": f"Hosting abuse — {s['host_org'] or 'unknown'}", "type": "email", "to": s["host_abuse"]},
            {"id": "eg_cert", "label": "EG-CERT", "type": "manual", "url": "https://www.egcert.eg/"},
        ],
        "email_en": body_en, "email_ar": body_ar,
        "reports_sent": s["reports_sent"],
    }


def rpz_zone(warning_host: str = "warning.mof.gov.eg") -> str:
    """DNS RPZ zone for ISPs (strategy p.7): flagged domains → official warning page."""
    with db.connect() as c:
        doms = [r[0] for r in c.execute("SELECT domain FROM sites WHERE status='unauthorized' ORDER BY domain")]
    serial = datetime.now(timezone.utc).strftime("%Y%m%d%H")
    lines = ["$TTL 300", f"@ IN SOA localhost. hostmaster.localhost. ({serial} 3600 600 86400 300)", "  IN NS localhost.", ""]
    for d in doms:
        lines += [f"{d} CNAME {warning_host}.", f"*.{d} CNAME {warning_host}."]
    return "\n".join(lines) + "\n"


def metrics() -> dict:
    with db.connect() as c:
        rows = [dict(r) for r in c.execute("SELECT status, first_seen, flagged_at, taken_down_at, created, reports_sent FROM sites")]
    counts = {}
    for r in rows:
        counts[r["status"]] = counts.get(r["status"], 0) + 1
    down = [r for r in rows if r["taken_down_at"] and r["flagged_at"]]
    hours = sorted((datetime.fromisoformat(r["taken_down_at"]) - datetime.fromisoformat(r["flagged_at"])).total_seconds() / 3600 for r in down)
    det = []
    for r in rows:
        if r["created"]:
            try:
                det.append((datetime.fromisoformat(r["first_seen"]) - datetime.fromisoformat(r["created"].replace("Z", "+00:00"))).total_seconds() / 3600)
            except ValueError:
                pass
    det = sorted(x for x in det if 0 <= x <= 24 * 60)  # only domains first seen within 60 days of registration
    med = lambda xs: round(xs[len(xs) // 2], 1) if xs else None
    return {"total": len(rows), "counts": counts, "taken_down": len(down),
            "median_hours_to_takedown": med(hours), "median_hours_to_detect": med(det),
            "reported": sum(1 for r in rows if json.loads(r["reports_sent"] or "[]"))}
