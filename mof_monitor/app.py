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
from collectors import NotConfigured, facebook, instagram, news, telegram, youtube  # noqa: E402

COLLECTORS = [news, youtube, instagram, facebook, telegram]
# Platforms where every collected item is relevant by construction (own pages, chosen hashtags).
KEEP_UNTAGGED = {"instagram", "facebook"}

app = Flask(__name__)
app.json.ensure_ascii = False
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
    if request.args.get("status"):
        where.append("status = ?")
        params.append(request.args["status"])
    else:
        where.append("status != 'official'")
    if request.args.get("q"):
        where.append("(domain LIKE ? OR COALESCE(title,'') LIKE ?)")
        params += [f"%{request.args['q']}%"] * 2
    with db.connect() as c:
        rows = [dict(r) for r in c.execute(
            f"""SELECT domain, url, source, first_seen, last_checked, status, score, title, is_up,
                       created, taken_down_at, flagged_at, reports_sent, host_org
                FROM sites WHERE {' AND '.join(where)}
                ORDER BY CASE status WHEN 'unauthorized' THEN 0 WHEN 'review' THEN 1 WHEN 'watch' THEN 2 ELSE 3 END,
                         score DESC, first_seen DESC LIMIT 300""", params)]
    for r in rows:
        r["reports_sent"] = len(json.loads(r["reports_sent"] or "[]"))
    return jsonify({"sites": rows})


@app.get("/api/shield/site/<domain>")
def shield_site(domain):
    s = shield.get(domain)
    return (jsonify(s), 200) if s else (jsonify({"error": "not found"}), 404)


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
    if os.environ.get("SHIELD_AUTO", "1") != "0":
        threading.Thread(target=shield_scheduler, daemon=True).start()
    port = int(os.environ.get("PORT", "8050"))
    print(f"MoF Media Monitor running at http://localhost:{port}")
    app.run(host="127.0.0.1", port=port, debug=False)
