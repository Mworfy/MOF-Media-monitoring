"""MoF Scanner — our own local urlscan.io, built on Lookyloo's open-source capture engine
(github.com/Lookyloo/PlaywrightCapture, by CIRCL).

Each capture opens the URL in a throwaway headless Chromium (no profile, no cookies kept) posing as an
Egyptian Android phone arriving from Facebook — how these scam kits choose whom to show the fake page —
and records:
  * final address, redirect chain, HTTP status
  * every request (HAR): URL, type, status, size, server IP — and a SHA-256 fingerprint of every file
    the page loads (scripts, styles, images, logos). Two sites loading the same file = same scam kit.
  * page title, rendered page, page-text fingerprint, form fields
  * full-page screenshot, site icon
Everything heavy is stored under MOF_DATA_DIR (the external SSD), not on the Mac's disk.
If the Lookyloo engine is unavailable it falls back to the Mac's own Chrome.
"""
import asyncio
import base64
import gzip
import hashlib
import json
import os
import re
import uuid
from pathlib import Path
from urllib.parse import urlparse

import db

DATA = Path(os.environ.get("MOF_DATA_DIR") or (Path(__file__).parent / "data"))
SCANS = DATA / "scans"
MOBILE_UA = ("Mozilla/5.0 (Linux; Android 14; SM-A145F) AppleWebKit/537.36 (KHTML, like Gecko) "
             "Chrome/131.0.0.0 Mobile Safari/537.36")
# Arrive like a citizen who tapped a Facebook ad (many kits hide the fake page from everyone else)
AD_REFERER = "https://m.facebook.com/"

SCHEMA = """
CREATE TABLE IF NOT EXISTS scans (
    id          TEXT PRIMARY KEY,
    domain      TEXT,
    url         TEXT,
    final_url   TEXT,
    scanned_at  TEXT,
    ok          INTEGER,
    error       TEXT,
    title       TEXT,
    ip          TEXT,
    status      INTEGER,
    dom_sha256  TEXT,
    text_sha256 TEXT,
    redirects   TEXT DEFAULT '[]',
    requests    TEXT DEFAULT '[]',
    domains     TEXT DEFAULT '[]',
    inputs      TEXT DEFAULT '[]',
    text_len    INTEGER
);
CREATE INDEX IF NOT EXISTS idx_scans_domain ON scans(domain);
CREATE INDEX IF NOT EXISTS idx_scans_dom ON scans(dom_sha256);
CREATE INDEX IF NOT EXISTS idx_scans_text ON scans(text_sha256);
CREATE INDEX IF NOT EXISTS idx_scans_ip ON scans(ip);
CREATE TABLE IF NOT EXISTS scan_resources (
    scan_id TEXT, url TEXT, filename TEXT, sha256 TEXT, mime TEXT, size INTEGER, ip TEXT
);
CREATE INDEX IF NOT EXISTS idx_res_sha ON scan_resources(sha256);
CREATE INDEX IF NOT EXISTS idx_res_scan ON scan_resources(scan_id);
"""


def init():
    with db.connect() as c:
        c.executescript(SCHEMA)
        cols = {r[1] for r in c.execute("PRAGMA table_info(scans)")}
        for col, ddl in (("engine", "TEXT"), ("favicon_sha256", "TEXT"), ("submitted_by", "TEXT"),
                         ("shot_dhash", "TEXT"), ("tls", "TEXT")):
            if col not in cols:
                c.execute(f"ALTER TABLE scans ADD COLUMN {col} {ddl}")


def _visible_text(html: str) -> str:
    t = re.sub(r"<script.*?</script>|<style.*?</style>|<noscript.*?</noscript>", " ", html, flags=re.S | re.I)
    return " ".join(re.sub(r"<[^>]+>", " ", t).split())


def _inputs(html: str) -> list[str]:
    out = []
    for m in re.finditer(r"<(input|select|textarea)\b([^>]*)>", html or "", re.I):
        attrs = dict(re.findall(r'(\w[\w-]*)\s*=\s*["\']([^"\']*)', m.group(2)))
        out.append(" ".join(filter(None, [attrs.get(k) for k in ("name", "id", "type", "placeholder", "aria-label", "autocomplete")])))
    return [x for x in out if x][:40]


# ------------------------------------------------------------------ extra evidence (urlscan-style)
def tls_info(host: str, port: int = 443) -> dict | None:
    """The site's HTTPS certificate: issuer, validity, names. Free 90-day certificates issued days ago
    are typical of throwaway scam domains."""
    import socket
    import ssl
    try:
        from cryptography import x509
        from cryptography.x509.oid import ExtensionOID, NameOID
        ctx = ssl.create_default_context()
        ctx.check_hostname, ctx.verify_mode = False, ssl.CERT_NONE
        with socket.create_connection((host, port), timeout=8) as sock, ctx.wrap_socket(sock, server_hostname=host) as ss:
            der = ss.getpeercert(binary_form=True)
        cert = x509.load_der_x509_certificate(der)
        cn = lambda name, oid: (name.get_attributes_for_oid(oid) or [None])[0]
        issuer_o = cn(cert.issuer, NameOID.ORGANIZATION_NAME) or cn(cert.issuer, NameOID.COMMON_NAME)
        try:
            sans = cert.extensions.get_extension_for_oid(ExtensionOID.SUBJECT_ALTERNATIVE_NAME).value.get_values_for_type(x509.DNSName)
        except Exception:
            sans = []
        nb = getattr(cert, "not_valid_before_utc", None) or cert.not_valid_before
        na = getattr(cert, "not_valid_after_utc", None) or cert.not_valid_after
        return {"issuer": issuer_o.value if issuer_o else None,
                "subject": (cn(cert.subject, NameOID.COMMON_NAME).value if cn(cert.subject, NameOID.COMMON_NAME) else None),
                "not_before": nb.isoformat(), "not_after": na.isoformat(), "names": sans[:20],
                "sha256": hashlib.sha256(der).hexdigest()}
    except Exception:
        return None


def shot_fingerprint(img_bytes: bytes) -> str | None:
    """Perceptual fingerprint of the top of the page (64-bit difference hash). Pages that LOOK the same
    get near-identical fingerprints even when their text, files or server differ."""
    try:
        import io
        from PIL import Image
        im = Image.open(io.BytesIO(img_bytes)).convert("L")
        w, h = im.size
        im = im.crop((0, 0, w, min(h, int(w * 2.2)))).resize((17, 16), Image.LANCZOS)
        px = list(im.getdata())
        bits = 0
        for r in range(16):
            for col in range(16):
                bits = (bits << 1) | (px[r * 17 + col] > px[r * 17 + col + 1])
        return f"{bits:064x}"   # 256-bit
    except Exception:
        return None


# ------------------------------------------------------------------ engines
def _capture_lookyloo(url: str) -> dict:
    from lookyloo_models import CaptureSettings
    from playwrightcapture import Capture

    async def run():
        cs = CaptureSettings(url=url, browser="chromium", headless=True, locale="ar-EG", timezone_id="Africa/Cairo",
                             user_agent=MOBILE_UA, referer=AD_REFERER, final_wait=4, general_timeout_in_sec=60)
        async with Capture(capture_settings=cs, loglevel="ERROR") as cap:
            await cap.initialize_context()
            return await cap.capture_page(url, max_depth_capture_time=60)
    r = asyncio.run(run())
    har = r.get("har") or {}
    entries = (har.get("log") or {}).get("entries", [])
    reqs, resources = [], []
    for e in entries:
        rq, rs = e.get("request", {}), e.get("response", {})
        content = rs.get("content", {}) or {}
        body = content.get("text")
        sha = None
        if body:
            raw = base64.b64decode(body) if content.get("encoding") == "base64" else body.encode("utf-8", "ignore")
            sha = hashlib.sha256(raw).hexdigest()
        u = rq.get("url", "")
        reqs.append({"url": u[:500], "type": (content.get("mimeType") or "").split(";")[0], "status": rs.get("status"),
                     "ip": e.get("serverIPAddress"), "method": rq.get("method"), "size": content.get("size"), "sha256": sha})
        if sha:
            resources.append({"url": u[:500], "filename": (urlparse(u).path.rsplit("/", 1)[-1] or "/")[:200], "sha256": sha,
                              "mime": (content.get("mimeType") or "").split(";")[0], "size": content.get("size"),
                              "ip": e.get("serverIPAddress")})
    # redirect chain of the main document
    chain = [e["request"]["url"] for e in entries
             if e.get("response", {}).get("status") in (301, 302, 303, 307, 308) or e["request"]["url"] == r.get("last_redirected_url")]
    favs = list(r.get("potential_favicons") or [])
    return {"ok": 0 if r.get("error") and not r.get("html") else 1, "error": r.get("error"), "final_url": r.get("last_redirected_url"),
            "html": r.get("html"), "screenshot": r.get("png"), "requests": reqs, "resources": resources,
            "redirects": chain or [url], "har": har, "favicon": favs[0] if favs else None, "engine": "lookyloo"}


def _capture_chrome(url: str) -> dict:
    """Fallback: the Mac's installed Chrome in a throwaway headless session."""
    from playwright.sync_api import sync_playwright
    out = {"ok": 0, "error": None, "engine": "chrome", "requests": [], "resources": [], "redirects": [], "har": None, "favicon": None}
    with sync_playwright() as pw:
        try:
            browser = pw.chromium.launch(channel="chrome", headless=True)
        except Exception:
            browser = pw.chromium.launch(headless=True)
        ctx = browser.new_context(user_agent=MOBILE_UA, viewport={"width": 412, "height": 915}, is_mobile=True, has_touch=True,
                                  locale="ar-EG", timezone_id="Africa/Cairo", accept_downloads=False, service_workers="block",
                                  ignore_https_errors=True, extra_http_headers={"Referer": AD_REFERER})
        page = ctx.new_page()
        reqs = []

        def on_response(r):
            try:
                addr = r.server_addr() or {}
            except Exception:
                addr = {}
            reqs.append({"url": r.url[:500], "type": r.request.resource_type, "status": r.status,
                         "ip": addr.get("ipAddress"), "method": r.request.method})
        page.on("response", on_response)
        nav = page.goto(url, wait_until="domcontentloaded", timeout=25000)
        page.wait_for_timeout(4000)
        chain, rq = [], nav.request if nav else None
        while rq:
            chain.insert(0, rq.url)
            rq = rq.redirected_from
        out.update(ok=1, final_url=page.url, html=page.content(), redirects=chain, requests=reqs[:400],
                   screenshot=page.screenshot(full_page=True, type="jpeg", quality=60))
        browser.close()
    return out


def capture(url: str, submitted_by: str = "shield") -> dict:
    """Scan one URL. Never raises: errors are recorded in the result."""
    init()
    sid = uuid.uuid4().hex[:16]
    res = {"id": sid, "domain": (urlparse(url).hostname or "").lower(), "url": url, "final_url": None,
           "scanned_at": db.now_iso(), "ok": 0, "error": None, "title": None, "ip": None, "status": None,
           "dom_sha256": None, "text_sha256": None, "redirects": [], "requests": [], "resources": [], "domains": [],
           "inputs": [], "text_len": 0, "html": None, "screenshot": None, "har": None, "favicon": None,
           "engine": None, "submitted_by": submitted_by}
    try:
        try:
            got = _capture_lookyloo(url)
        except ImportError:
            got = _capture_chrome(url)
        except Exception as e:  # engine failed (e.g. browser missing): try the Mac's Chrome
            try:
                got = _capture_chrome(url)
            except Exception:
                raise e
        res.update({k: v for k, v in got.items() if v is not None or k in ("error",)})
    except Exception as e:
        res["error"] = f"{type(e).__name__}: {str(e)[:200]}"
    html = res.get("html") or ""
    if html:
        m = re.search(r"<title[^>]*>([^<]*)", html, re.I)
        res["title"] = (m.group(1).strip() if m else "")[:300] or None
        text = _visible_text(html)
        res["text_len"] = len(text)
        res["dom_sha256"] = hashlib.sha256(html.encode()).hexdigest()
        norm = re.sub(r"[0-9]+", "#", text)
        res["text_sha256"] = hashlib.sha256(norm.encode()).hexdigest() if len(norm) > 40 else None
        res["inputs"] = _inputs(html)
    main = next((r for r in res["requests"] if res.get("final_url") and r["url"].split("#")[0] == res["final_url"].split("#")[0]), None) \
        or (res["requests"][0] if res["requests"] else None)
    if main:
        res["ip"], res["status"] = main.get("ip"), main.get("status")
    res["domains"] = sorted({(urlparse(r["url"]).hostname or "") for r in res["requests"]} - {""})[:100]
    res["favicon_sha256"] = hashlib.sha256(res["favicon"]).hexdigest() if res.get("favicon") else None
    res["shot_dhash"] = shot_fingerprint(res["screenshot"]) if res.get("screenshot") else None
    if (res.get("final_url") or url).lower().startswith("https://") and res.get("ok"):
        res["tls"] = tls_info(urlparse(res.get("final_url") or url).hostname or res["domain"])
    return _store(res)


def _store(res: dict) -> dict:
    d = SCANS / res["id"]
    if res.get("html") or res.get("screenshot") or res.get("har"):
        d.mkdir(parents=True, exist_ok=True)
        if res.get("html"):
            (d / "page.html.txt").write_text(res["html"], encoding="utf-8")  # .txt: never rendered/executed
        if res.get("screenshot"):
            shot = res["screenshot"]
            (d / ("screenshot.png" if shot[:4] == b"\x89PNG" else "screenshot.jpg")).write_bytes(shot)
        if res.get("har"):
            with gzip.open(d / "capture.har.gz", "wt", encoding="utf-8") as f:
                json.dump(res["har"], f)
        if res.get("favicon"):
            (d / "favicon.bin").write_bytes(res["favicon"])
    row = {k: res.get(k) for k in ("id", "domain", "url", "final_url", "scanned_at", "ok", "error", "title", "ip",
                                   "status", "dom_sha256", "text_sha256", "text_len", "engine", "favicon_sha256", "submitted_by",
                                   "shot_dhash")}
    row["tls"] = json.dumps(res.get("tls")) if res.get("tls") else None
    for k in ("redirects", "requests", "domains", "inputs"):
        row[k] = json.dumps(res.get(k) or [], ensure_ascii=False)
    with db.connect() as c:
        c.execute(f"INSERT OR REPLACE INTO scans ({','.join(row)}) VALUES ({','.join('?' * len(row))})", list(row.values()))
        c.executemany("INSERT INTO scan_resources (scan_id, url, filename, sha256, mime, size, ip) VALUES (?,?,?,?,?,?,?)",
                      [(res["id"], r["url"], r["filename"], r["sha256"], r["mime"], r["size"], r["ip"]) for r in res.get("resources") or []])
    return res


# ------------------------------------------------------------------ reading back
def _row(r) -> dict:
    d = dict(r)
    for k in ("redirects", "requests", "domains", "inputs"):
        d[k] = json.loads(d.get(k) or "[]")
    d["tls"] = json.loads(d["tls"]) if d.get("tls") else None
    d["has_screenshot"] = screenshot_path(d["id"]) is not None
    d["has_har"] = (SCANS / d["id"] / "capture.har.gz").exists()
    return d


def get_scan(scan_id: str) -> dict | None:
    init()
    with db.connect() as c:
        r = c.execute("SELECT * FROM scans WHERE id=?", (scan_id,)).fetchone()
        if not r:
            return None
        d = _row(r)
        d["resources"] = [dict(x) for x in c.execute(
            """SELECT r.url, r.filename, r.sha256, r.mime, r.size, r.ip,
                      (SELECT COUNT(DISTINCT s2.domain) FROM scan_resources r2 JOIN scans s2 ON s2.id = r2.scan_id
                       WHERE r2.sha256 = r.sha256 AND s2.domain != ?) AS seen_elsewhere
               FROM scan_resources r WHERE r.scan_id=?""", (d["domain"], scan_id))]
    return d


def latest(domain: str) -> dict | None:
    init()
    with db.connect() as c:
        r = c.execute("SELECT * FROM scans WHERE domain=? ORDER BY scanned_at DESC LIMIT 1", (domain,)).fetchone()
    return _row(r) if r else None


def _distinct_shot(h) -> bool:
    """A usable 256-bit screenshot fingerprint — blank / single-colour pages (few edges) are skipped."""
    if not h or len(h) != 64:
        return False
    ones = bin(int(h, 16)).count("1")
    return 24 <= ones <= 232


def kit_links(scan: dict, flagged: set[str]) -> dict:
    """How this capture ties to already-flagged sites: their own kit files, same page text, or same look."""
    out = {"kit": [], "page": [], "look": []}
    for r in related(scan):
        if r["domain"] not in flagged:
            continue
        if r.get("same_kit"):
            out["kit"].append(r["domain"])
        if r.get("same_page"):
            out["page"].append(r["domain"])
        if r.get("looks_same"):
            out["look"].append(r["domain"])
    return out


def related(scan: dict) -> list[dict]:
    """Other domains: same page text, same server, same kit file (identical script/style/image), same icon."""
    if not scan:
        return []
    with db.connect() as c:
        rows = c.execute("""
            SELECT s.domain, MAX(s.scanned_at) at,
                   MAX(s.text_sha256 IS NOT NULL AND s.text_sha256 = ?) same_page,
                   MAX(s.ip IS NOT NULL AND s.ip = ?) same_ip,
                   MAX(s.favicon_sha256 IS NOT NULL AND s.favicon_sha256 = ?) same_icon,
                   MAX(EXISTS (SELECT 1 FROM scan_resources a JOIN scan_resources b ON a.sha256 = b.sha256
                               WHERE a.scan_id = ? AND b.scan_id = s.id AND a.mime NOT LIKE 'text/html%'
                                 AND COALESCE(a.size, 0) > 300
                                 AND instr(a.url, ?) > 0 AND instr(b.url, s.domain) > 0)) same_kit
            FROM scans s WHERE s.domain != ? AND s.ok = 1
            GROUP BY s.domain
            HAVING same_page OR same_ip OR same_icon OR same_kit
            ORDER BY same_kit DESC, same_page DESC, at DESC LIMIT 100""",
                         (scan.get("text_sha256"), scan.get("ip"), scan.get("favicon_sha256"), scan["id"], scan["domain"], scan["domain"])).fetchall()
    out = {r["domain"]: dict(r) for r in rows}
    # visually similar pages (screenshot fingerprint within 24 of 256 bits)
    if _distinct_shot(scan.get("shot_dhash")):
        me = int(scan["shot_dhash"], 16)
        with db.connect() as c:
            for r in c.execute("SELECT domain, MAX(scanned_at) at, shot_dhash FROM scans WHERE domain != ? AND ok = 1 AND shot_dhash IS NOT NULL GROUP BY domain",
                               (scan["domain"],)):
                if _distinct_shot(r["shot_dhash"]) and bin(int(r["shot_dhash"], 16) ^ me).count("1") <= 24:
                    e = out.setdefault(r["domain"], {"domain": r["domain"], "at": r["at"], "same_page": 0, "same_ip": 0, "same_icon": 0, "same_kit": 0})
                    e["looks_same"] = 1
    return sorted(out.values(), key=lambda r: (-(r.get("same_kit") or 0), -(r.get("looks_same") or 0), -(r.get("same_page") or 0)))[:150]


def search(q: str = "", limit: int = 100) -> list[dict]:
    """Search captures by domain, IP, title, URL, page fingerprint, file fingerprint or file name."""
    init()
    q = (q or "").strip()
    with db.connect() as c:
        if not q:
            rows = c.execute("SELECT * FROM scans ORDER BY scanned_at DESC LIMIT ?", (limit,)).fetchall()
        elif re.fullmatch(r"[0-9a-f]{64}", q):
            rows = c.execute("""SELECT * FROM scans WHERE text_sha256=? OR dom_sha256=? OR favicon_sha256=?
                                OR id IN (SELECT scan_id FROM scan_resources WHERE sha256=?) ORDER BY scanned_at DESC LIMIT ?""",
                             (q, q, q, q, limit)).fetchall()
        else:
            like = f"%{q}%"
            rows = c.execute("""SELECT * FROM scans WHERE domain LIKE ? OR ip LIKE ? OR title LIKE ? OR url LIKE ? OR final_url LIKE ?
                                OR id IN (SELECT scan_id FROM scan_resources WHERE filename LIKE ? OR url LIKE ?)
                                ORDER BY scanned_at DESC LIMIT ?""", (like, like, like, like, like, like, like, limit)).fetchall()
    out = []
    for r in rows:
        d = _row(r)
        d.pop("requests", None)
        out.append(d)
    return out


def screenshot_path(scan_id: str) -> Path | None:
    if not re.fullmatch(r"[0-9a-f]{16}", scan_id or ""):
        return None
    for name in ("screenshot.png", "screenshot.jpg"):
        p = SCANS / scan_id / name
        if p.exists():
            return p
    return None


def har_path(scan_id: str) -> Path | None:
    if not re.fullmatch(r"[0-9a-f]{16}", scan_id or ""):
        return None
    p = SCANS / scan_id / "capture.har.gz"
    return p if p.exists() else None
