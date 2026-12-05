"""MoF Media Monitor — local web app.

Run:  python app.py   then open http://localhost:8050
"""
import csv
import io
import json
import os
import re
import threading
import time
import traceback
from datetime import datetime, timedelta, timezone

from dotenv import load_dotenv
from flask import Flask, Response, jsonify, render_template, request

load_dotenv()
for _k in ("ANTHROPIC_API_KEY", "ANTHROPIC_AUTH_TOKEN"):  # an empty value would shadow other credentials
    if not os.environ.get(_k, "").strip():
        os.environ.pop(_k, None)

import db  # noqa: E402
import report  # noqa: E402
import shield  # noqa: E402
import ai_review  # noqa: E402
import relevance  # noqa: E402
from analysis import load_config  # noqa: E402
from collectors import NotConfigured, facebook, instagram, linkedin, news, telegram, x, youtube  # noqa: E402

COLLECTORS = [news, youtube, instagram, facebook, telegram, x, linkedin]
# Platforms where every collected item is relevant by construction (own pages, chosen hashtags).
KEEP_UNTAGGED = {"instagram", "facebook"}

app = Flask(__name__)
app.json.ensure_ascii = False
app.config["SEND_FILE_MAX_AGE_DEFAULT"] = 0


@app.after_request
def _no_stale_pages(resp):
    """Always serve the current page and scripts (avoid a mix of old script + new server)."""
    if resp.mimetype in ("text/html", "application/javascript", "text/javascript", "text/css"):
        resp.headers["Cache-Control"] = "no-cache, must-revalidate"
    return resp
_run_lock = threading.Lock()
_run_state = {"running": False, "current": None, "last_finished": None}


# ---------------------------------------------------------------- collection
def run_collectors(only: list[str] | None = None) -> dict:
    if not _run_lock.acquire(blocking=False):
        return {"started": False, "reason": "already running"}
    _run_state["running"] = True
    summary = {}
    try:
        cfg = load_config()
        for col in COLLECTORS:
            if only and col.NAME not in only:
                continue
            _run_state["current"] = col.NAME
            run_id = db.start_run(col.NAME)
            try:
                raw = col.collect(cfg)
                kept, st, ai_err = relevance.filter_new(raw)
                new = db.upsert_items(kept)
                msg = f"{st['fetched']} fetched, {st['rules_kept']} relevant, {new} new"
                if ai_review.available():
                    msg += f", AI hid {st['ai_hidden']}" + (f" ({ai_err})" if ai_err else "")
                db.finish_run(run_id, "ok", new, msg)
                summary[col.NAME] = {"status": "ok", "new": new}
            except NotConfigured as exc:
                db.finish_run(run_id, "skipped", 0, str(exc))
                summary[col.NAME] = {"status": "skipped", "message": str(exc)}
            except Exception as exc:
                traceback.print_exc()
                db.finish_run(run_id, "error", 0, str(exc))
                summary[col.NAME] = {"status": "error", "message": str(exc)}
    finally:
        _run_state.update(running=False, current=None, last_finished=db.now_iso())
        _run_lock.release()
    return {"started": True, "summary": summary}


def scheduler():
    minutes = int(os.environ.get("RUN_EVERY_MINUTES", "180") or 0)
    if minutes <= 0:
        return
    time.sleep(5)
    while True:
        run_collectors()
        time.sleep(minutes * 60)


_report_state = {"running": False, "last": None, "error": None}


def generate_report(day=None):
    if _report_state["running"]:
        return
    _report_state.update(running=True, error=None)
    try:
        rep = report.build(day)
        _report_state["last"] = rep["date"]
    except Exception as exc:
        traceback.print_exc()
        _report_state["error"] = str(exc)
    finally:
        _report_state["running"] = False


def report_scheduler():
    """At REPORT_TIME (Cairo) every day: collect once more, then write the daily report."""
    at = os.environ.get("REPORT_TIME", "21:00").strip()
    if not at:
        return
    hh, mm = (int(x) for x in at.split(":"))
    while True:
        now = datetime.now(report.CAIRO)
        target = now.replace(hour=hh, minute=mm, second=0, microsecond=0)
        if target <= now:
            target += timedelta(days=1)
        time.sleep((target - now).total_seconds())
        run_collectors()
        generate_report()


# ---------------------------------------------------------------- query helpers
DATE_EXPR = "COALESCE(published_at, collected_at)"


def _filters(args) -> tuple[str, list]:
    where, params = [], []
    days = float(args.get("days", 7) or 7)
    since = (datetime.now(timezone.utc) - timedelta(days=days)).replace(microsecond=0).isoformat()
    where.append(f"{DATE_EXPR} >= ?")
    params.append(since)
    where.append("hidden = 0")
    for field in ("platform", "sentiment", "kind", "origin"):
        if args.get(field):
            where.append(f"{field} = ?")
            params.append(args[field])
    if args.get("topic"):
        where.append("EXISTS (SELECT 1 FROM json_each(items.topics) WHERE value = ?)")
        params.append(args["topic"])
    if args.get("q"):
        where.append("(COALESCE(title,'') || ' ' || COALESCE(text,'') || ' ' || COALESCE(source_name,'')) LIKE ?")
        params.append(f"%{args['q']}%")
    if args.get("flagged") == "1":
        where.append("flagged = 1")
    if args.get("voice"):
        where.append("EXISTS (SELECT 1 FROM json_each(items.voices) WHERE value = ?)")
        params.append(args["voice"])
    return " AND ".join(where), params


# ---------------------------------------------------------------- routes
@app.get("/")
def index():
    return render_template("index.html")


@app.get("/api/config")
def api_config():
    cfg = load_config()
    topics = {k: {"en": v.get("label_en", k), "ar": v.get("label_ar", k)}
              for k, v in (cfg.get("topics") or {}).items()}
    return jsonify({"topics": topics})


# ---------------------------------------------------------------- the Minister
TONE = "COALESCE(minister_sentiment, sentiment)"


def _minister_where(args) -> tuple[str, list]:
    base = {k: v for k, v in args.items() if k not in ("sentiment", "tone")}
    where, params = _filters(base)
    where += " AND minister_ref IS NOT NULL"
    if args.get("ref"):
        where += " AND minister_ref = ?"
        params.append(args["ref"])
    return where, params


@app.get("/minister")
def minister_page():
    return render_template("minister.html")


@app.get("/api/minister")
def api_minister():
    where, params = _minister_where(request.args)
    m = load_config().get("minister") or {}
    with db.connect() as c:
        totals = dict(c.execute(f"""
            SELECT COUNT(*) total,
                   SUM({TONE}='negative') negative, SUM({TONE}='positive') positive, SUM({TONE}='neutral') neutral,
                   SUM(minister_ref='name') by_name, SUM(minister_ref='title') by_title, SUM(minister_ref='reply') replies,
                   COUNT(DISTINCT source_name) outlets,
                   SUM(COALESCE(likes,0) + COALESCE(comments,0) + COALESCE(shares,0)) engagement,
                   SUM(COALESCE(views,0)) views
            FROM items WHERE {where}""", params).fetchone())
        timeline = [dict(r) for r in c.execute(f"""
            SELECT substr({DATE_EXPR},1,10) day, {TONE} tone, COUNT(*) n
            FROM items WHERE {where} GROUP BY day, tone ORDER BY day""", params)]
        by_source = [dict(r) for r in c.execute(f"""
            SELECT COALESCE(source_name, platform || ' · ' || kind) source, platform, COUNT(*) n,
                   SUM({TONE}='negative') neg, SUM({TONE}='positive') pos
            FROM items WHERE {where} GROUP BY source ORDER BY n DESC LIMIT 12""", params)]
        by_platform = [dict(r) for r in c.execute(f"""
            SELECT platform, COUNT(*) n, SUM({TONE}='negative') neg, SUM({TONE}='positive') pos
            FROM items WHERE {where} GROUP BY platform ORDER BY n DESC""", params)]
        voices = [dict(r) for r in c.execute(f"""
            SELECT v.value name, COUNT(*) n, SUM({TONE}='negative') neg, SUM({TONE}='positive') pos,
                   MAX({DATE_EXPR}) latest
            FROM items, json_each(items.voices) v WHERE {where}
            GROUP BY v.value ORDER BY n DESC LIMIT 20""", params)]
        topics = [dict(r) for r in c.execute(f"""
            SELECT j.value topic, COUNT(*) n, SUM({TONE}='negative') neg, SUM({TONE}='positive') pos
            FROM items, json_each(items.topics) j WHERE {where} AND j.value NOT IN ('ministry', 'general')
            GROUP BY j.value ORDER BY n DESC LIMIT 8""", params)]
        order = f"COALESCE(likes,0) + COALESCE(comments,0)*2 + COALESCE(shares,0)*3 + COALESCE(views,0)/100 DESC, {DATE_EXPR} DESC"
        top_neg = [db.row_to_dict(r) for r in c.execute(
            f"SELECT *, {TONE} tone FROM items WHERE {where} AND {TONE}='negative' ORDER BY {order} LIMIT 6", params)]
        top_pos = [db.row_to_dict(r) for r in c.execute(
            f"SELECT *, {TONE} tone FROM items WHERE {where} AND {TONE}='positive' ORDER BY {order} LIMIT 6", params)]
    return jsonify({"minister": {"ar": m.get("name_ar"), "en": m.get("name_en")}, "totals": totals,
                    "timeline": timeline, "by_source": by_source, "by_platform": by_platform, "voices": voices,
                    "topics": topics, "top_negative": top_neg, "top_positive": top_pos,
                    "ai_review": ai_review.available()})


@app.get("/api/minister/items")
def api_minister_items():
    where, params = _minister_where(request.args)
    if request.args.get("tone"):
        where += f" AND {TONE} = ?"
        params.append(request.args["tone"])
    page = max(int(request.args.get("page", 1)), 1)
    size = min(int(request.args.get("size", 30)), 200)
    sort = {"engagement": "COALESCE(likes,0)+COALESCE(comments,0)*2+COALESCE(shares,0)*3 DESC"}.get(
        request.args.get("sort"), f"{DATE_EXPR} DESC")
    with db.connect() as c:
        total = c.execute(f"SELECT COUNT(*) FROM items WHERE {where}", params).fetchone()[0]
        rows = c.execute(f"SELECT *, {TONE} tone FROM items WHERE {where} ORDER BY {sort} LIMIT ? OFFSET ?",
                         params + [size, (page - 1) * size]).fetchall()
    return jsonify({"total": total, "page": page, "size": size, "items": [db.row_to_dict(r) for r in rows]})


@app.get("/api/overview")
def api_overview():
    where, params = _filters(request.args)
    with db.connect() as c:
        totals = dict(c.execute(f"""
            SELECT COUNT(*) total,
                   SUM(kind IN ('comment','post','message')) social,
                   SUM(kind='article') articles,
                   SUM(sentiment='negative') negative,
                   SUM(sentiment='positive') positive,
                   COUNT(DISTINCT source_name) sources
            FROM items WHERE {where}""", params).fetchone())

        since24 = (datetime.now(timezone.utc) - timedelta(hours=24)).replace(microsecond=0).isoformat()
        totals["last24h"] = c.execute(
            f"SELECT COUNT(*) FROM items WHERE {where} AND {DATE_EXPR} >= ?", params + [since24]
        ).fetchone()[0]

        timeline = [dict(r) for r in c.execute(f"""
            SELECT substr({DATE_EXPR},1,10) day, platform, COUNT(*) n
            FROM items WHERE {where} GROUP BY day, platform ORDER BY day""", params)]

        topics = [dict(r) for r in c.execute(f"""
            SELECT j.value topic, COUNT(*) n,
                   SUM(sentiment='negative') neg, SUM(sentiment='positive') pos
            FROM items, json_each(items.topics) j WHERE {where}
            GROUP BY j.value ORDER BY n DESC""", params)]

        sargs = {k: v for k, v in request.args.items() if k != "sentiment"}
        swhere, sparams = _filters(sargs)
        sentiment_counts = {r[0] or "neutral": r[1] for r in c.execute(
            f"SELECT sentiment, COUNT(*) FROM items WHERE {swhere} GROUP BY sentiment", sparams)}

        intl = [dict(r) for r in c.execute(f"""
            SELECT story_key, MAX(title) title, MAX(url) url, MAX(lang) lang, COUNT(DISTINCT source_name) outlets,
                   GROUP_CONCAT(DISTINCT source_name) source_list, MAX({DATE_EXPR}) latest,
                   MAX(sentiment) sentiment
            FROM items WHERE {where} AND origin='international' AND kind='article'
            GROUP BY COALESCE(story_key, id) ORDER BY latest DESC LIMIT 10""", params)]
        intl_outlets = [dict(r) for r in c.execute(f"""
            SELECT source_name, COUNT(*) n FROM items WHERE {where} AND origin='international' AND kind='article'
            GROUP BY source_name ORDER BY n DESC LIMIT 14""", params)]

        platforms = [dict(r) for r in c.execute(f"""
            SELECT platform, COUNT(*) n FROM items WHERE {where}
            GROUP BY platform ORDER BY n DESC""", params)]

        stories = [dict(r) for r in c.execute(f"""
            SELECT story_key, MAX(title) title, MAX(url) url, COUNT(*) copies,
                   COUNT(DISTINCT source_name) outlets, MAX({DATE_EXPR}) latest,
                   GROUP_CONCAT(DISTINCT source_name) source_list
            FROM items WHERE {where} AND kind='article' AND story_key IS NOT NULL
            GROUP BY story_key ORDER BY outlets DESC, latest DESC LIMIT 8""", params)]

        top_social = [db.row_to_dict(r) for r in c.execute(f"""
            SELECT * FROM items WHERE {where} AND kind IN ('comment','post','video','message')
            ORDER BY COALESCE(likes,0) + COALESCE(comments,0)*2 + COALESCE(shares,0)*3 DESC
            LIMIT 6""", params)]

        runs = [dict(r) for r in c.execute("""
            SELECT r.* FROM runs r JOIN (SELECT collector, MAX(id) id FROM runs GROUP BY collector) m
            ON r.id = m.id""")]

    run_by = {r["collector"]: r for r in runs}
    collectors = [{
        "name": col.NAME, "label": col.LABEL, "configured": col.is_configured(),
        "last_run": run_by.get(col.NAME),
    } for col in COLLECTORS]

    return jsonify({
        "totals": totals, "timeline": timeline, "topics": topics, "platforms": platforms,
        "stories": stories, "top_social": top_social, "sentiment_counts": sentiment_counts,
        "international": intl, "intl_outlets": intl_outlets,
        "ai_review": ai_review.available(), "collectors": collectors,
        "run_state": _run_state,
    })


@app.get("/api/items")
def api_items():
    where, params = _filters(request.args)
    page = max(int(request.args.get("page", 1)), 1)
    size = min(int(request.args.get("size", 30)), 200)
    sort = {"engagement": "COALESCE(likes,0)+COALESCE(comments,0)*2+COALESCE(shares,0)*3 DESC"}.get(
        request.args.get("sort"), f"{DATE_EXPR} DESC")
    with db.connect() as c:
        total = c.execute(f"SELECT COUNT(*) FROM items WHERE {where}", params).fetchone()[0]
        rows = c.execute(f"SELECT * FROM items WHERE {where} ORDER BY {sort} LIMIT ? OFFSET ?",
                         params + [size, (page - 1) * size]).fetchall()
    return jsonify({"total": total, "page": page, "size": size, "items": [db.row_to_dict(r) for r in rows]})


@app.post("/api/items/<item_id>/flag")
def api_flag(item_id):
    body = request.get_json(silent=True) or {}
    with db.connect() as c:
        c.execute("UPDATE items SET flagged=?, note=COALESCE(?, note) WHERE id=?",
                  (1 if body.get("flagged", True) else 0, body.get("note"), item_id))
    return jsonify({"ok": True})


@app.post("/api/run")
def api_run():
    if _run_state["running"]:
        return jsonify({"started": False, "reason": "already running"}), 409
    only = (request.get_json(silent=True) or {}).get("only")
    threading.Thread(target=run_collectors, args=(only,), daemon=True).start()
    return jsonify({"started": True})


@app.get("/api/run")
def api_run_status():
    return jsonify(_run_state)


@app.get("/api/reports")
def api_reports():
    return jsonify({"reports": report.list_reports(), "state": _report_state,
                    "report_time": os.environ.get("REPORT_TIME", "21:00")})


@app.post("/api/reports")
def api_reports_generate():
    if _report_state["running"]:
        return jsonify({"started": False}), 409
    threading.Thread(target=generate_report, daemon=True).start()
    return jsonify({"started": True})


@app.get("/reports/<day>")
def view_report(day):
    path = report.REPORTS / f"{day}.html"
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", day) or not path.exists():
        return "Report not found", 404
    return Response(path.read_text(encoding="utf-8"), mimetype="text/html")


# ---------------------------------------------------------------- MoF Shield (anti-fraud)
@app.get("/shield")
def shield_page():
    return render_template("shield.html")


@app.get("/api/shield/overview")
def shield_overview():
    shield.init()
    sc = shield.cfg()
    return jsonify({"metrics": shield.metrics(), "state": shield.state,
                    "warning": {"ar": sc.get("public_warning_ar"), "en": sc.get("public_warning_en")}})


@app.get("/api/shield/sites")
def shield_sites():
    where, params = ["1=1"], []
    st = request.args.get("status") or "all"
    if st == "threats":
        where.append("status IN ('unauthorized','review')")
    elif st == "server":
        where.append("ip = ?")
        params.append(request.args.get("ip", ""))
    elif st == "all":
        where.append("status NOT IN ('official','media')")
    else:
        where.append("status = ?")
        params.append(st)
    if request.args.get("q"):
        q = request.args["q"].strip()
        # also matches what our scanner saw: a file fingerprint (sha256), a kit file name, a contacted domain
        where.append("""(domain LIKE ? OR COALESCE(title,'') LIKE ? OR COALESCE(ip,'') LIKE ? OR COALESCE(url,'') LIKE ?
                         OR domain IN (SELECT s.domain FROM scans s WHERE s.text_sha256 = ? OR s.favicon_sha256 = ? OR s.id IN
                              (SELECT scan_id FROM scan_resources WHERE sha256 = ? OR (length(?) > 5 AND filename LIKE ?))))""")
        params += [f"%{q}%"] * 4 + [q, q, q, q, f"%{q}%"]
    up = request.args.get("up")
    if up == "up":
        where.append("is_up = 1 AND taken_down_at IS NULL")
    elif up == "down":
        where.append("COALESCE(is_up, 0) = 0")
    elif up == "taken":
        where.append("taken_down_at IS NOT NULL")
    with db.connect() as c:
        rows = [dict(r) for r in c.execute(
            f"""SELECT domain, url, source, first_seen, last_checked, status, score, title, is_up,
                       created, taken_down_at, flagged_at, reports_sent, host_org, ip
                FROM sites WHERE {' AND '.join(where)}
                ORDER BY CASE status WHEN 'unauthorized' THEN 0 WHEN 'review' THEN 1 WHEN 'watch' THEN 2 ELSE 3 END,
                         score DESC, first_seen DESC LIMIT 5000""", params)]
    for r in rows:
        r["reports_sent"] = len(json.loads(r["reports_sent"] or "[]"))
    if st == "threats":
        base, bp = "status IN ('unauthorized','review')", []
    elif st == "server":
        base, bp = "ip = ?", [request.args.get("ip", "")]
    elif st == "all":
        base, bp = "status NOT IN ('official','media')", []
    else:
        base, bp = "status = ?", [st]
    with db.connect() as c:
        row = c.execute(f"""SELECT SUM(is_up = 1 AND taken_down_at IS NULL), SUM(COALESCE(is_up, 0) = 0),
                                   SUM(taken_down_at IS NOT NULL), COUNT(*) FROM sites WHERE {base}""", bp).fetchone()
    upc = {k: (v or 0) for k, v in zip(("up", "down", "taken", "all"), row)}
    return jsonify({"sites": rows, "up_counts": upc})


@app.get("/api/shield/site/<domain>")
def shield_site(domain):
    """One record for a site: Shield verdict + actions + the full capture from our scanner."""
    import scanner
    s = shield.get(domain)
    want = request.args.get("scan")
    sc = scanner.get_scan(want) if want else None
    if sc and sc.get("domain") != domain:
        sc = None
    if not sc:
        last = scanner.latest(domain)
        sc = scanner.get_scan(last["id"]) if last else None
    if not s and not sc:
        return jsonify({"error": "not found"}), 404
    s = s or {"domain": domain, "status": None, "score": None, "in_register": False}
    s.setdefault("in_register", True)
    if sc:
        sc["requests"] = sc["requests"][:400]
        with db.connect() as c:
            sc["history"] = [dict(r) for r in c.execute(
                "SELECT id, scanned_at, engine, ok FROM scans WHERE domain=? ORDER BY scanned_at DESC LIMIT 20", (domain,))]
        s["scan"] = sc
        rel = scanner.related(sc)
        with db.connect() as c:
            st = {r[0]: (r[1], r[2]) for r in c.execute(
                f"SELECT domain, status, score FROM sites WHERE domain IN ({','.join('?' * len(rel)) or 'NULL'})",
                [r["domain"] for r in rel])}
        for r in rel:
            r["status"], r["score"] = st.get(r["domain"], (None, None))
        s["related"] = rel
    return jsonify(s)


# ---------------------------------------------------------------- MoF Scanner (local urlscan)
_scan_jobs: dict[str, dict] = {}


@app.get("/scanner")
def scanner_page():
    # the scanner now lives inside MoF Shield (Captures section)
    from flask import redirect
    sid = request.args.get("id")
    return redirect("/shield?view=captures" + (f"&scan={sid}" if sid and re.fullmatch(r"[0-9a-f]{16}", sid) else ""))


@app.post("/api/scanner/scan")
def scanner_submit():
    import scanner
    import uuid as _uuid
    url = ((request.get_json(silent=True) or {}).get("url") or "").strip()
    if not url:
        return jsonify({"error": "url required"}), 400
    if not re.match(r"^https?://", url, re.I):
        url = "https://" + url
    job = _uuid.uuid4().hex[:12]
    _scan_jobs[job] = {"status": "running", "url": url, "scan_id": None, "started": db.now_iso()}

    def run():
        try:
            r = scanner.capture(url, submitted_by="manual")
            _scan_jobs[job].update(status="done", scan_id=r["id"])
            # also score it in the Shield register
            host = shield.host_of(url)
            if host and not shield.is_ignored(host, shield.cfg()):
                shield.save(shield.inspect(host, url, "manual"))
        except Exception as e:
            _scan_jobs[job].update(status="error", error=str(e)[:200])
    threading.Thread(target=run, daemon=True).start()
    return jsonify({"job": job})


@app.get("/api/scanner/job/<job>")
def scanner_job(job):
    return jsonify(_scan_jobs.get(job) or {"status": "unknown"})


@app.get("/api/scanner/search")
def scanner_search():
    import scanner
    scans = scanner.search(request.args.get("q", ""), limit=min(int(request.args.get("limit", 100)), 500))
    with db.connect() as c:
        st = {r[0]: r[1] for r in c.execute("SELECT domain, status FROM sites")}
    for x in scans:
        x["shield_status"] = st.get(x["domain"])
        for k in ("inputs", "domains", "redirects"):
            x.pop(k, None)
    return jsonify({"scans": scans})


@app.get("/api/scanner/scan/<scan_id>")
def scanner_result(scan_id):
    import scanner
    s = scanner.get_scan(scan_id)
    if not s:
        return jsonify({"error": "not found"}), 404
    s["related"] = scanner.related(s)
    site = shield.get(s["domain"]) if s.get("domain") else None
    s["shield"] = {k: site.get(k) for k in ("status", "score", "created", "registrar", "host_org")} if site else None
    return jsonify(s)


@app.get("/api/scanner/scan/<scan_id>/har")
def scanner_har(scan_id):
    import scanner
    from flask import send_file
    pth = scanner.har_path(scan_id)
    return send_file(pth, mimetype="application/gzip", as_attachment=True, download_name=f"{scan_id}.har.gz") if pth else ("not found", 404)


@app.get("/api/shield/servers")
def shield_servers():
    """Suspicious servers (hosting confirmed scam sites) and what the Shield knows about each."""
    servers = shield.suspicious_servers()
    out = []
    with db.connect() as c:
        for ip, info in servers.items():
            row = dict(c.execute("""
                SELECT COUNT(*) domains, SUM(status='unauthorized') unauthorized, SUM(status='review') review,
                       SUM(status='linked') linked, SUM(is_up = 1 AND taken_down_at IS NULL) up,
                       SUM(taken_down_at IS NOT NULL) taken, MIN(first_seen) first_seen, MAX(last_checked) last_checked,
                       MAX(host_org) host_org, MAX(host_abuse) host_abuse
                FROM sites WHERE ip = ?""", (ip,)).fetchone())
            asn = c.execute("SELECT indicators FROM sites WHERE ip = ? AND indicators LIKE '%asn%' LIMIT 1", (ip,)).fetchone()
            ind = json.loads(asn[0]) if asn else {}
            row.update(ip=ip, asn=ind.get("asn"), country=ind.get("hosting_country"))
            out.append(row)
    out.sort(key=lambda r: -(r["domains"] or 0))
    return jsonify({"servers": out})


@app.get("/api/shield/scan/<scan_id>/screenshot")
def shield_scan_shot(scan_id):
    import scanner
    from flask import send_file
    pth = scanner.screenshot_path(scan_id)
    return send_file(pth, mimetype="image/png" if pth and pth.suffix == ".png" else "image/jpeg") if pth else ("not found", 404)


@app.post("/api/shield/site/<domain>/deepscan")
def shield_deepscan(domain):
    """Run MoF Scanner on the site now, then re-score it with what was captured."""
    s = shield.get(domain)
    url = (s or {}).get("final_url") or (s or {}).get("url") or f"https://{domain}/"
    import scanner
    sres = scanner.capture(url)
    seed = None
    if s and (s.get("indicators") or {}).get("urlscan_result"):
        seed = {"url": s["url"], "title": s.get("title"), "time": ""}
    shield.save(shield.inspect(domain, url, (s or {}).get("source", "manual"), seed))
    return jsonify({"ok": sres["ok"], "error": sres["error"], "site": shield.get(domain)})


@app.post("/api/shield/check")
def shield_check():
    url = ((request.get_json(silent=True) or {}).get("url") or "").strip()
    if not url:
        return jsonify({"error": "url required"}), 400
    shield.init()
    return jsonify(shield.check_url(url, source="manual"))


@app.post("/api/shield/scan")
def shield_scan():
    if shield.state["running"]:
        return jsonify({"started": False}), 409
    full = bool((request.get_json(silent=True) or {}).get("full"))
    threading.Thread(target=shield.run_scan, args=(full,), daemon=True).start()
    return jsonify({"started": True})


@app.post("/api/shield/site/<domain>/status")
def shield_set_status(domain):
    body = request.get_json(silent=True) or {}
    if body.get("status") not in ("unauthorized", "review", "watch", "official"):
        return jsonify({"error": "bad status"}), 400
    shield.set_status(domain, body["status"], body.get("note"))
    return jsonify(shield.get(domain))


@app.post("/api/shield/site/<domain>/reported")
def shield_reported(domain):
    shield.mark_reported(domain, (request.get_json(silent=True) or {}).get("channel", "manual"))
    return jsonify(shield.get(domain))


@app.post("/api/shield/site/<domain>/recheck")
def shield_recheck(domain):
    s = shield.get(domain)
    return jsonify(shield.save(shield.inspect(domain, s["url"] if s else None, s["source"] if s else "manual")))


@app.get("/api/shield/site/<domain>/takedown")
def shield_takedown(domain):
    return jsonify(shield.takedown_package(domain))


@app.get("/api/shield/site/<domain>/evidence.zip")
def shield_evidence(domain):
    import zipfile
    s = shield.get(domain)
    if not s:
        return "not found", 404
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("site.json", json.dumps(s, ensure_ascii=False, indent=2))
        pkg = shield.takedown_package(domain)
        z.writestr("report_en.txt", pkg["email_en"])
        z.writestr("report_ar.txt", pkg["email_ar"])
        d = shield.EVIDENCE / domain
        if d.exists():
            for f in sorted(d.iterdir()):
                z.write(f, f"snapshots/{f.name}")
    return Response(buf.getvalue(), mimetype="application/zip",
                    headers={"Content-Disposition": f"attachment; filename=evidence-{domain}.zip"})


@app.get("/api/shield/rpz")
def shield_rpz():
    return Response(shield.rpz_zone(), mimetype="text/plain",
                    headers={"Content-Disposition": "attachment; filename=mof-shield.rpz"})


@app.get("/api/shield/blocklist.txt")
def shield_blocklist():
    with db.connect() as c:
        doms = [r[0] for r in c.execute("SELECT domain FROM sites WHERE status='unauthorized' ORDER BY domain")]
    return Response("\n".join(doms) + "\n", mimetype="text/plain",
                    headers={"Content-Disposition": "attachment; filename=mof-shield-blocklist.txt"})


def shield_scheduler():
    """Hourly scan (certificates + collected links + re-check); look-alike sweep once a day."""
    time.sleep(20)
    last_full = None
    while True:
        full = last_full is None or (datetime.now() - last_full) > timedelta(hours=24)
        shield.run_scan(full=full)
        if full:
            last_full = datetime.now()
        time.sleep(3600)


EXPORT_FIELDS = ["id", "platform", "kind", "source_name", "published_at", "title", "text", "url",
                 "parent_url", "lang", "topics", "keywords", "sentiment", "sentiment_score",
                 "likes", "comments", "shares", "views", "flagged", "note"]


@app.get("/api/export.<fmt>")
def api_export(fmt):
    where, params = _filters(request.args)
    with db.connect() as c:
        rows = [db.row_to_dict(r) for r in
                c.execute(f"SELECT * FROM items WHERE {where} ORDER BY {DATE_EXPR} DESC", params)]
    stamp = datetime.now().strftime("%Y%m%d-%H%M")
    if fmt == "json":
        payload = {
            "schema_version": "mof-monitor-export/1.0",
            "generated_at": db.now_iso(),
            "filters": dict(request.args),
            "notes": ("Collected only from public, officially accessible sources. Sentiment is an "
                      "indicative keyword score, not a verified assessment. Commenter identities are not stored."),
            "items": [{k: r.get(k) for k in EXPORT_FIELDS} for r in rows],
        }
        return Response(json.dumps(payload, ensure_ascii=False, indent=2), mimetype="application/json",
                        headers={"Content-Disposition": f"attachment; filename=mof-monitor-{stamp}.json"})
    buf = io.StringIO()
    buf.write("﻿")  # BOM so Excel shows Arabic correctly
    w = csv.DictWriter(buf, fieldnames=EXPORT_FIELDS, extrasaction="ignore")
    w.writeheader()
    for r in rows:
        r = dict(r, topics="|".join(r["topics"]), keywords="|".join(r["keywords"]))
        w.writerow(r)
    return Response(buf.getvalue(), mimetype="text/csv",
                    headers={"Content-Disposition": f"attachment; filename=mof-monitor-{stamp}.csv"})


if __name__ == "__main__":
    db.init()
    threading.Thread(target=scheduler, daemon=True).start()
    threading.Thread(target=report_scheduler, daemon=True).start()
    shield.init()
    import scanner
    scanner.init()
    if os.environ.get("SHIELD_AUTO", "1") != "0":
        threading.Thread(target=shield_scheduler, daemon=True).start()
    port = int(os.environ.get("PORT", "8050"))
    print(f"MoF Media Monitor running at http://localhost:{port}")
    app.run(host="127.0.0.1", port=port, debug=False)
