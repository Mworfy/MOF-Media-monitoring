"""End-of-day "Voice of the Citizen" report.

Collects everything published today (Cairo time), then:
  * always: computes volumes, topics, sentiment and the most-engaged reactions;
  * if Claude is configured (ANTHROPIC_API_KEY or `ant auth login`): asks Claude to
    group what people said into themes — complaints, questions, requests, rumours,
    praise — and to propose concrete service improvements for each.
Writes reports/YYYY-MM-DD.json and reports/YYYY-MM-DD.html (bilingual, printable).

Run manually:  python report.py            (today)
               python report.py 2026-12-01 (a given day)
"""
import html
import json
import os
import sys
from datetime import date, datetime, time, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

import db
from analysis import load_config

CAIRO = ZoneInfo("Africa/Cairo")
REPORTS = Path(__file__).parent / "reports"
MODEL = os.environ.get("REPORT_MODEL", "claude-opus-5-5")
MAX_SOCIAL_FOR_AI = 600   # social items sent to Claude (most engaged first)
MAX_NEWS_FOR_AI = 120


# ------------------------------------------------------------------ data
def day_bounds(d: date) -> tuple[str, str]:
    start = datetime.combine(d, time.min, tzinfo=CAIRO).astimezone(timezone.utc)
    end = start + timedelta(days=1)
    return start.isoformat(), end.isoformat()


def load_day(d: date) -> dict:
    start, end = day_bounds(d)
    q = "SELECT * FROM items WHERE COALESCE(published_at, collected_at) >= ? AND COALESCE(published_at, collected_at) < ? AND hidden = 0"
    with db.connect() as c:
        rows = [db.row_to_dict(r) for r in c.execute(q, (start, end))]
    social = [r for r in rows if r["kind"] in ("comment", "post", "message", "video")]
    news = [r for r in rows if r["kind"] == "article"]
    eng = lambda r: (r.get("likes") or 0) + 2 * (r.get("comments") or 0) + 3 * (r.get("shares") or 0)
    social.sort(key=eng, reverse=True)
    return {"rows": rows, "social": social, "news": news}


def stats(data: dict, cfg: dict) -> dict:
    rows = data["rows"]
    topics_cfg = cfg.get("topics") or {}
    by_platform, by_topic = {}, {}
    for r in rows:
        by_platform[r["platform"]] = by_platform.get(r["platform"], 0) + 1
        for t in r["topics"]:
            s = by_topic.setdefault(t, {"n": 0, "negative": 0, "neutral": 0, "positive": 0})
            s["n"] += 1
            s[r["sentiment"] or "neutral"] += 1
    topics = sorted(
        ({"topic": k, "label_en": topics_cfg.get(k, {}).get("label_en", k),
          "label_ar": topics_cfg.get(k, {}).get("label_ar", k), **v} for k, v in by_topic.items()),
        key=lambda x: -x["n"])
    sent = {s: sum(1 for r in data["social"] if r["sentiment"] == s) for s in ("negative", "neutral", "positive")}
    return {
        "total": len(rows), "social": len(data["social"]), "news": len(data["news"]),
        "by_platform": by_platform, "topics": topics, "social_sentiment": sent,
    }


# ------------------------------------------------------------------ Claude analysis
THEME_SCHEMA = {
    "type": "object",
    "properties": {
        "headline_en": {"type": "string"},
        "headline_ar": {"type": "string"},
        "summary_en": {"type": "string"},
        "summary_ar": {"type": "string"},
        "themes": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "title_en": {"type": "string"},
                    "title_ar": {"type": "string"},
                    "type": {"type": "string", "enum": ["complaint", "question", "request", "rumour", "praise", "suggestion", "news_reaction"]},
                    "topic": {"type": "string"},
                    "tone": {"type": "string", "enum": ["negative", "mixed", "neutral", "positive"]},
                    "approx_mentions": {"type": "integer"},
                    "what_people_say_en": {"type": "string"},
                    "what_people_say_ar": {"type": "string"},
                    "evidence_ids": {"type": "array", "items": {"type": "integer"}},
                    "likely_cause_en": {"type": "string"},
                    "likely_cause_ar": {"type": "string"},
                    "service_action_en": {"type": "string"},
                    "service_action_ar": {"type": "string"},
                    "suggested_owner": {"type": "string"},
                    "priority": {"type": "string", "enum": ["urgent", "high", "medium", "low"]},
                    "needs_verification": {"type": "boolean"},
                },
                "required": ["title_en", "title_ar", "type", "topic", "tone", "approx_mentions",
                             "what_people_say_en", "what_people_say_ar", "evidence_ids",
                             "likely_cause_en", "likely_cause_ar", "service_action_en", "service_action_ar",
                             "suggested_owner", "priority", "needs_verification"],
                "additionalProperties": False,
            },
        },
        "faq_gaps_en": {"type": "array", "items": {"type": "string"}},
        "faq_gaps_ar": {"type": "array", "items": {"type": "string"}},
        "limitations_en": {"type": "string"},
        "limitations_ar": {"type": "string"},
    },
    "required": ["headline_en", "headline_ar", "summary_en", "summary_ar", "themes",
                 "faq_gaps_en", "faq_gaps_ar", "limitations_en", "limitations_ar"],
    "additionalProperties": False,
}

SYSTEM = """You are the citizen-feedback analyst for the Egyptian Ministry of Finance's public-service team.
Your job: read one day of PUBLIC posts, comments and news collected from official sources and explain, plainly,
what people are talking about regarding the Ministry, taxes, customs, salaries, pensions, prices, debt and the
economy — so the Ministry can serve citizens better and fix real problems.

Rules:
- Ground every theme in the supplied items; cite their numeric ids in evidence_ids. Never invent items, numbers or quotes.
- Group by what people actually experience or ask (e.g. "e-invoice portal errors", "pension increase not received",
  "confusion about new tax on X"), not just by broad topic.
- Separate verified facts (official/news) from claims and rumours in social posts; mark needs_verification=true for
  rumours or unconfirmed claims.
- For each theme propose ONE practical service action the Ministry can take (clarification post, FAQ, fixing a
  process, hotline guidance, contacting the responsible authority, monitoring) and a suggested owner department.
- Do not identify, profile or single out private individuals. Speak about groups ("pensioners", "importers", "SMEs").
- Be politically neutral and factual. Put the most urgent/impactful themes first. 4–12 themes.
- faq_gaps: questions citizens asked repeatedly that an official FAQ should answer.
- Write Arabic in clear Modern Standard Arabic suitable for a government team; English in plain business English.
- limitations: say what the data could not show (platforms not covered, small samples, keyword sentiment, etc.)."""


def _ai_available() -> bool:
    try:
        import anthropic  # noqa: F401
    except ImportError:
        return False
    return bool(os.environ.get("ANTHROPIC_API_KEY") or os.environ.get("ANTHROPIC_AUTH_TOKEN")
                or Path.home().joinpath(".config", "anthropic").exists())


def _numbered(data: dict) -> tuple[list[dict], str]:
    """Give each item a small integer id for citation, and build the prompt payload."""
    picked = data["social"][:MAX_SOCIAL_FOR_AI] + data["news"][:MAX_NEWS_FOR_AI]
    lines = []
    for i, r in enumerate(picked, 1):
        txt = " ".join(filter(None, [r.get("title"), r.get("text")])).replace("\n", " ")[:500]
        eng = []
        for k in ("likes", "comments", "shares", "views"):
            if r.get(k):
                eng.append(f"{k}={r[k]}")
        src = r.get("source_name") or ""
        lines.append(f"[{i}] {r['platform']}/{r['kind']} {('src=' + src) if src else ''} "
                     f"{' '.join(eng)} topics={','.join(r['topics'])} :: {txt}")
    return picked, "\n".join(lines)


def ai_analysis(d: date, data: dict, st: dict) -> tuple[dict | None, list[dict], str | None]:
    if not _ai_available():
        return None, [], "Claude is not configured (set ANTHROPIC_API_KEY in .env) — showing statistics only."
    if not data["rows"]:
        return None, [], "No items were collected today."
    import anthropic

    picked, payload = _numbered(data)
    user = (f"Date: {d.isoformat()} (Cairo). Totals: {json.dumps(st, ensure_ascii=False)}\n\n"
            f"Items ({len(picked)} shown, most-engaged social first, then news headlines):\n{payload}")
    client = anthropic.Anthropic()
    try:
        with client.beta.messages.stream(
            model=MODEL,
            max_tokens=32000,
            betas=["server-side-fallback-2026-07-01"],
            fallbacks="default",
            system=SYSTEM,
            output_config={"effort": "high", "format": {"type": "json_schema", "schema": THEME_SCHEMA}},
            messages=[{"role": "user", "content": user}],
        ) as stream:
            msg = stream.get_final_message()
    except anthropic.AuthenticationError:
        return None, picked, "Claude API key is invalid — showing statistics only."
    except anthropic.RateLimitError:
        return None, picked, "Claude rate limit reached — try generating the report again later."
    except anthropic.APIStatusError as e:
        return None, picked, f"Claude API error ({e.status_code}) — showing statistics only."
    except anthropic.APIConnectionError:
        return None, picked, "Could not reach the Claude API — showing statistics only."

    if msg.stop_reason == "refusal":
        return None, picked, "The AI declined to analyse today's data — showing statistics only."
    if msg.stop_reason == "max_tokens":
        return None, picked, "AI output was cut off — showing statistics only."
    text = "".join(b.text for b in msg.content if b.type == "text")
    try:
        return json.loads(text), picked, None
    except json.JSONDecodeError:
        return None, picked, "AI returned an unreadable answer — showing statistics only."


# ------------------------------------------------------------------ build
def build(d: date | None = None) -> dict:
    db.init()
    d = d or datetime.now(CAIRO).date()
    cfg = load_config()
    data = load_day(d)
    st = stats(data, cfg)
    ai, picked, note = ai_analysis(d, data, st)

    evidence = {}
    if ai:
        for th in ai.get("themes", []):
            refs = []
            for i in th.get("evidence_ids", [])[:5]:
                if 1 <= i <= len(picked):
                    r = picked[i - 1]
                    refs.append({"platform": r["platform"], "kind": r["kind"], "url": r["url"],
                                 "text": (r.get("title") or r.get("text") or "")[:280]})
            th["evidence"] = refs

    top_negative = [r for r in data["social"] if r["sentiment"] == "negative"][:8]
    report = {
        "schema_version": "mof-daily-voice/1.0",
        "date": d.isoformat(),
        "generated_at": db.now_iso(),
        "model": MODEL if ai else None,
        "stats": st,
        "ai": ai,
        "ai_note": note,
        "top_negative": [{k: r.get(k) for k in ("platform", "kind", "url", "text", "likes", "topics")} for r in top_negative],
        "top_stories": _top_stories(data["news"]),
    }
    REPORTS.mkdir(exist_ok=True)
    (REPORTS / f"{d.isoformat()}.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    (REPORTS / f"{d.isoformat()}.html").write_text(render_html(report), encoding="utf-8")
    return report


def _top_stories(news: list[dict]) -> list[dict]:
    groups = {}
    for r in news:
        g = groups.setdefault(r.get("story_key") or r["id"], {"title": r["title"], "url": r["url"], "outlets": set()})
        if r.get("source_name"):
            g["outlets"].add(r["source_name"])
    out = sorted(groups.values(), key=lambda g: -len(g["outlets"]))[:8]
    return [{"title": g["title"], "url": g["url"], "outlets": sorted(g["outlets"])} for g in out]


def list_reports() -> list[str]:
    if not REPORTS.exists():
        return []
    return sorted((p.stem for p in REPORTS.glob("*.html")), reverse=True)


# ------------------------------------------------------------------ HTML
LBL = {
    "en": {"title": "Daily Citizen Voice Report", "org": "Ministry of Finance — Arab Republic of Egypt",
           "total": "Items collected", "social": "Public reactions", "news": "News articles", "neg": "Negative reactions",
           "summary": "What people talked about today", "themes": "Themes, causes and recommended service actions",
           "says": "What people say", "cause": "Likely cause", "action": "Recommended action", "owner": "Suggested owner",
           "evidence": "Examples", "verify": "Needs verification", "faq": "Questions an official FAQ should answer",
           "topics": "Topics", "stories": "Most-covered news", "negtop": "Most-engaged negative reactions",
           "limits": "Limitations", "mentions": "mentions", "outlets": "outlets", "print": "Print / Save as PDF",
           "priority": {"urgent": "Urgent", "high": "High", "medium": "Medium", "low": "Low"},
           "type": {"complaint": "Complaint", "question": "Question", "request": "Request", "rumour": "Rumour",
                    "praise": "Praise", "suggestion": "Suggestion", "news_reaction": "Reaction to news"},
           "foot": "Generated automatically from public sources. Sentiment is indicative; themes are AI-assisted and must be reviewed by an analyst before any external action. Commenter identities are not stored."},
    "ar": {"title": "التقرير اليومي لصوت المواطن", "org": "وزارة المالية — جمهورية مصر العربية",
           "total": "إجمالي ما تم رصده", "social": "تفاعلات الجمهور", "news": "مقالات إخبارية", "neg": "تفاعلات سلبية",
           "summary": "ماذا قال الناس اليوم", "themes": "المحاور والأسباب والإجراءات الخدمية المقترحة",
           "says": "ماذا يقول الناس", "cause": "السبب المرجّح", "action": "الإجراء المقترح", "owner": "الجهة المقترحة",
           "evidence": "أمثلة", "verify": "يحتاج تحقق", "faq": "أسئلة يجب أن تجيب عنها صفحة الأسئلة الشائعة",
           "topics": "الموضوعات", "stories": "أكثر الأخبار تداولاً", "negtop": "أكثر التفاعلات السلبية انتشاراً",
           "limits": "حدود التحليل", "mentions": "إشارة", "outlets": "منفذ", "print": "طباعة / حفظ PDF",
           "priority": {"urgent": "عاجل", "high": "مرتفع", "medium": "متوسط", "low": "منخفض"},
           "type": {"complaint": "شكوى", "question": "سؤال", "request": "طلب", "rumour": "شائعة",
                    "praise": "إشادة", "suggestion": "اقتراح", "news_reaction": "رد فعل على خبر"},
           "foot": "أُعد تلقائياً من مصادر عامة. تصنيف الاتجاه مؤشّري، والمحاور مُعدّة بمساعدة الذكاء الاصطناعي ويجب أن يراجعها محلل قبل أي إجراء خارجي. لا تُخزَّن هويات أصحاب التعليقات."},
}


def _e(s) -> str:
    return html.escape(str(s or ""))


def _section(rep: dict, lang: str) -> str:
    L, st, ai = LBL[lang], rep["stats"], rep.get("ai")
    sfx = "_" + lang
    neg = st["social_sentiment"].get("negative", 0)
    out = [f'<section class="lang" lang="{lang}" dir="{"rtl" if lang == "ar" else "ltr"}">',
           f'<h1>{L["title"]}</h1><div class="date">{_e(rep["date"])}</div>']
    out.append(f'<div class="kpis"><div><b>{st["total"]}</b>{L["total"]}</div><div><b>{st["social"]}</b>{L["social"]}</div>'
               f'<div><b>{st["news"]}</b>{L["news"]}</div><div class="neg"><b>{neg}</b>{L["neg"]}</div></div>')
    if ai:
        out.append(f'<h2>{L["summary"]}</h2><p class="headline">{_e(ai["headline" + sfx])}</p><p>{_e(ai["summary" + sfx])}</p>')
        out.append(f'<h2>{L["themes"]}</h2>')
        for i, th in enumerate(ai.get("themes", []), 1):
            ev = "".join(f'<li><a href="{_e(x["url"])}" target="_blank">{_e(x["text"])}</a></li>' for x in th.get("evidence", []))
            out.append(
                f'<article class="theme p-{th["priority"]}"><div class="th-head"><span class="num">{i}</span>'
                f'<h3>{_e(th["title" + sfx])}</h3><span class="tag">{L["type"].get(th["type"], th["type"])}</span>'
                f'<span class="tag pr">{L["priority"].get(th["priority"], th["priority"])}</span>'
                f'{"<span class=tag>" + L["verify"] + "</span>" if th.get("needs_verification") else ""}'
                f'<span class="cnt">~{th["approx_mentions"]} {L["mentions"]}</span></div>'
                f'<dl><dt>{L["says"]}</dt><dd>{_e(th["what_people_say" + sfx])}</dd>'
                f'<dt>{L["cause"]}</dt><dd>{_e(th["likely_cause" + sfx])}</dd>'
                f'<dt>{L["action"]}</dt><dd class="act">{_e(th["service_action" + sfx])}</dd>'
                f'<dt>{L["owner"]}</dt><dd>{_e(th["suggested_owner"])}</dd></dl>'
                f'{"<details><summary>" + L["evidence"] + "</summary><ul>" + ev + "</ul></details>" if ev else ""}</article>')
        faq = ai.get("faq_gaps" + sfx) or []
        if faq:
            out.append(f'<h2>{L["faq"]}</h2><ul>' + "".join(f"<li>{_e(q)}</li>" for q in faq) + "</ul>")
    elif rep.get("ai_note"):
        out.append(f'<p class="note">{_e(rep["ai_note"])}</p>')

    if st["topics"]:
        rows = "".join(
            f'<tr><td>{_e(t["label" + sfx])}</td><td>{t["n"]}</td><td class="neg">{t["negative"]}</td>'
            f'<td>{t["neutral"]}</td><td class="pos">{t["positive"]}</td></tr>' for t in st["topics"])
        head = ("<th>الموضوع</th><th>العدد</th><th>سلبي</th><th>محايد</th><th>إيجابي</th>" if lang == "ar"
                else "<th>Topic</th><th>Items</th><th>Negative</th><th>Neutral</th><th>Positive</th>")
        out.append(f'<h2>{L["topics"]}</h2><table><thead><tr>{head}</tr></thead><tbody>{rows}</tbody></table>')
    if rep["top_negative"]:
        out.append(f'<h2>{L["negtop"]}</h2><ul class="list quotes">' + "".join(
            f'<li dir="auto"><a href="{_e(r["url"])}" target="_blank">{_e((r["text"] or "")[:260])}</a></li>'
            for r in rep["top_negative"]) + "</ul>")
    if rep["top_stories"]:
        out.append(f'<h2>{L["stories"]}</h2><ul class="list">' + "".join(
            f'<li dir="auto"><a href="{_e(s["url"])}" target="_blank">{_e(s["title"])}</a> '
            f'<span class="muted">({len(s["outlets"])} {L["outlets"]})</span></li>' for s in rep["top_stories"]) + "</ul>")
    if ai:
        out.append(f'<h2>{L["limits"]}</h2><p class="muted">{_e(ai["limitations" + sfx])}</p>')
    out.append(f'<p class="foot">{L["foot"]}</p></section>')
    return "".join(out)


def render_html(rep: dict) -> str:
    d = rep["date"]
    return f"""<!doctype html><html lang="ar"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1"><title>{LBL['en']['title']} — {d}</title>
<link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Sans+Arabic:wght@400;600;700&display=swap" rel="stylesheet">
<style>
:root{{--bg:#f5f5f7;--card:#fff;--fill:rgba(118,118,128,.12);--fill2:rgba(118,118,128,.07);--ink:#1d1d1f;--ink2:#6e6e73;--muted:#86868b;
--sep:rgba(60,60,67,.14);--tint:#0b5cad;--red:#e5302a;--orange:#c96a00;--yellow:#a07800;--blue:#2a78d6;--chrome:rgba(251,251,253,.8);
--font:-apple-system,BlinkMacSystemFont,"SF Pro Text","SF Arabic",system-ui,"IBM Plex Sans Arabic","Segoe UI",sans-serif}}
@media (prefers-color-scheme:dark){{:root{{--bg:#000;--card:#1c1c1e;--fill:rgba(118,118,128,.24);--fill2:rgba(118,118,128,.14);--ink:#f5f5f7;--ink2:#a1a1a6;
--muted:#8e8e93;--sep:rgba(84,84,88,.55);--tint:#4aa3f0;--red:#ff453a;--orange:#ff9f0a;--yellow:#ffd60a;--blue:#4aa3f0;--chrome:rgba(22,22,23,.72)}}}}
*{{box-sizing:border-box}}body{{margin:0;background:var(--bg);color:var(--ink);font:15px/1.55 var(--font);-webkit-font-smoothing:antialiased}}
a{{color:inherit;text-decoration:none}}a:hover{{color:var(--tint)}}
header{{position:sticky;top:0;z-index:5;display:flex;align-items:center;gap:12px;padding:10px 28px;background:var(--chrome);
-webkit-backdrop-filter:saturate(180%) blur(20px);backdrop-filter:saturate(180%) blur(20px);border-bottom:.5px solid var(--sep)}}
header img{{width:30px;height:30px}}header .org{{font-size:14px;font-weight:600;line-height:1.2}}header .sub{{font-size:12px;color:var(--ink2)}}
.seg{{margin-inline-start:auto;display:inline-flex;background:var(--fill);border-radius:9px;padding:2px}}
.seg button{{border:0;background:none;color:var(--ink);font:500 13px var(--font);padding:5px 14px;border-radius:7px;cursor:pointer}}
.seg button.on{{background:var(--card);box-shadow:0 3px 8px rgba(0,0,0,.12),0 3px 1px rgba(0,0,0,.04);font-weight:600}}
.pbtn{{border:0;background:var(--tint);color:#fff;font:500 13px var(--font);padding:7px 14px;border-radius:10px;cursor:pointer}}
.pbtn:active,.seg button:active{{transform:scale(.97)}}
main{{max-width:880px;margin:0 auto;padding:32px 28px 64px}}
.lang+.lang{{margin-top:56px;padding-top:40px;border-top:.5px solid var(--sep)}}
h1{{font-size:34px;line-height:1.12;margin:0;font-weight:700}}.lang[lang=en] h1{{letter-spacing:-.022em}}
.date{{color:var(--ink2);margin:6px 0 24px}}
h2{{font-size:21px;line-height:1.25;margin:36px 0 12px;font-weight:700}}.lang[lang=en] h2{{letter-spacing:-.012em}}
.headline{{font-size:19px;font-weight:600;line-height:1.45;margin:0 0 8px}}
.kpis{{display:grid;grid-template-columns:repeat(4,1fr);background:var(--card);border-radius:18px;padding:6px 0}}
.kpis div{{padding:10px 18px;border-inline-start:.5px solid var(--sep);color:var(--ink2);font-size:13px}}.kpis div:first-child{{border-inline-start:0}}
.kpis b{{display:block;font-size:28px;line-height:1.2;color:var(--ink);font-variant-numeric:tabular-nums}}.kpis .neg b{{color:var(--red)}}
.theme{{background:var(--card);border-radius:18px;padding:18px 20px;margin:12px 0;break-inside:avoid}}
.th-head{{display:flex;align-items:center;gap:10px;flex-wrap:wrap}}
.num{{width:26px;height:26px;border-radius:50%;background:var(--fill);display:grid;place-items:center;font-size:13px;font-weight:600;color:var(--ink2);flex:none}}
h3{{margin:0;font-size:17px;font-weight:600;flex:1 1 220px}}
.tag{{font-size:12.5px;color:var(--ink2)}}.tag+.tag::before{{content:"·";margin-inline-end:8px;color:var(--muted)}}
.tag.pr{{font-weight:600}}.p-urgent .tag.pr{{color:var(--red)}}.p-high .tag.pr{{color:var(--orange)}}.p-medium .tag.pr{{color:var(--yellow)}}
.tag.pr::after{{content:"";display:inline-block;width:7px;height:7px;border-radius:50%;background:currentColor;margin-inline-start:5px;vertical-align:1px}}
.cnt{{margin-inline-start:auto;color:var(--muted);font-size:12.5px;font-variant-numeric:tabular-nums}}
dl{{display:grid;grid-template-columns:130px 1fr;margin:12px 0 0}}dt,dd{{padding:8px 0;border-top:.5px solid var(--sep)}}
dt{{color:var(--ink2);font-size:13.5px}}dd{{margin:0}}dd.act{{font-weight:600;color:var(--tint)}}
details{{margin-top:10px;font-size:13.5px}}summary{{cursor:pointer;color:var(--tint);font-weight:500}}details ul{{color:var(--ink2);margin:8px 0 0;padding-inline-start:20px}}
ul{{padding-inline-start:20px}}li{{margin-bottom:6px}}
.list{{background:var(--card);border-radius:18px;padding:6px 20px;list-style:none}}.list li{{padding:10px 0;margin:0;border-top:.5px solid var(--sep)}}.list li:first-child{{border-top:0}}
table{{width:100%;border-collapse:collapse;font-size:14px;background:var(--card);border-radius:18px;overflow:hidden}}
th,td{{padding:10px 16px;text-align:start;border-top:.5px solid var(--sep);font-variant-numeric:tabular-nums}}th{{color:var(--muted);font-weight:500;font-size:12px;border-top:0}}
td.neg{{color:var(--red)}}td.pos{{color:var(--blue)}}
.muted{{color:var(--muted)}}.note{{background:var(--fill2);border-radius:14px;padding:12px 16px;color:var(--ink2)}}
.foot{{color:var(--muted);font-size:12px;margin-top:32px;line-height:1.6}}
body.only-ar .lang[lang=en],body.only-en .lang[lang=ar]{{display:none}}body.only-ar .lang+.lang,body.only-en .lang+.lang{{margin-top:0;padding-top:0;border:0}}
@media print{{header{{display:none}}body{{background:#fff}}.lang{{page-break-after:always}}.theme,.kpis,table,.list{{box-shadow:0 0 0 .5px #ccc}}details>*{{display:block}}}}
@media (max-width:640px){{main,header{{padding-inline:16px}}header .sub{{display:none}}h1{{font-size:28px}}.kpis{{grid-template-columns:1fr 1fr}}
.kpis div:nth-child(3){{border-inline-start:0}}.kpis div:nth-child(n+3){{border-top:.5px solid var(--sep)}}dl{{grid-template-columns:1fr}}dd{{border-top:0;padding-top:0}}}}
</style></head><body class="only-ar">
<header><img src="/static/logo.png" alt=""><div><div class="org">{LBL['ar']['org']}</div><div class="sub">{LBL['en']['org']}</div></div>
<div class="seg" role="group"><button data-l="ar" class="on">عربي</button><button data-l="en">English</button><button data-l="both">عربي + EN</button></div>
<button class="pbtn" onclick="window.print()">{LBL['ar']['print']}</button></header>
<main>{_section(rep, "ar")}{_section(rep, "en")}</main>
<script>document.querySelectorAll('[data-l]').forEach(b=>b.onclick=()=>{{document.body.className=b.dataset.l==='both'?'':'only-'+b.dataset.l;document.querySelectorAll('[data-l]').forEach(x=>x.classList.toggle('on',x===b));}});</script>
</body></html>"""


if __name__ == "__main__":
    from dotenv import load_dotenv

    load_dotenv(Path(__file__).parent / ".env")
    for _k in ("ANTHROPIC_API_KEY", "ANTHROPIC_AUTH_TOKEN"):
        if not os.environ.get(_k, "").strip():
            os.environ.pop(_k, None)
    day = date.fromisoformat(sys.argv[1]) if len(sys.argv) > 1 else None
    rep = build(day)
    print(f"Report written: reports/{rep['date']}.html  ({rep['stats']['total']} items; AI: {'yes' if rep['ai'] else rep['ai_note']})")
