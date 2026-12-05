"""Relevance pipeline: rules first, then (optionally) AI review.

Used by the collectors run in app.py and by `python relevance.py --recheck` to re-filter stored items.
"""
import db
import ai_review
from analysis import egypt_evidence, enrich, has_strong_topic, is_egypt_related, is_noise_comment

KEEP_UNTAGGED = {"facebook", "linkedin"}   # the Ministry's own pages: every post/comment matters


def rule_check(it: dict) -> tuple[bool, str]:
    """Rule-based relevance for one enriched item (comments are handled by their parent)."""
    # general words alone (اقتصاد، المواطن، عجز…) are not enough; a Minister mention always is
    if not (has_strong_topic(it["topics"]) or it.get("minister_ref") in ("name", "title")
            or it["platform"] in KEEP_UNTAGGED):
        return False, "no finance topic"
    text = " ".join(filter(None, [it.get("title"), it.get("text")]))
    kind, src = it["kind"], it.get("source_name")
    if kind == "article":
        strict = it.get("origin") == "international"
    elif kind in ("video", "message"):
        strict = True
    else:  # instagram / facebook posts
        strict = False
    if it["platform"] in KEEP_UNTAGGED:
        return True, ""
    if not is_egypt_related(text, it.get("lang"), src, strict=strict):
        return False, "not about Egypt"
    return True, ""


def filter_new(raw: list[dict]) -> tuple[list[dict], dict, str | None]:
    """Enrich + filter freshly collected items. Returns (items_to_store, stats, ai_error)."""
    contexts, kept, parents_kept = {}, [], set()
    stats = {"fetched": len(raw), "rules_kept": 0, "ai_hidden": 0}
    # parents (non-comments) first so comments can follow them
    ordered = [i for i in raw if i.get("kind") != "comment"] + [i for i in raw if i.get("kind") == "comment"]
    comment_parents = list({i.get("parent_url") for i in raw if i.get("kind") == "comment" and i.get("parent_url")})
    parents_in_db = db.visible_parent_urls(comment_parents) if comment_parents else set()
    for it in ordered:
        ctx = it.pop("_context", "") or ""
        enrich(it, ctx)
        if it["kind"] == "comment":
            if it.get("parent_url") not in parents_kept | parents_in_db:
                continue
            if is_noise_comment(it.get("text") or ""):
                continue
            ev = egypt_evidence(it.get("text") or "")
            if ev["foreign"] and len(ev["foreign"]) > len(ev["egypt"]):
                continue
            if not (it["topics"] or it["platform"] in KEEP_UNTAGGED):
                # short reactions often name no topic — keep them; the parent is relevant
                pass
        else:
            ok, _ = rule_check(it)
            if not ok:
                continue
            if it.get("url"):
                parents_kept.add(it["url"])
        contexts[it["id"]] = ctx
        kept.append(it)
    stats["rules_kept"] = len(kept)

    # AI review — only for items not already stored (keeps cost down)
    err = None
    if ai_review.available() and kept:
        new_ids = set(i["id"] for i in kept) - db.existing_ids([i["id"] for i in kept])
        todo = [i for i in kept if i["id"] in new_ids]
        verdicts, err = ai_review.review(todo, contexts)
        hidden_parents = set()
        for it in kept:
            v = verdicts.get(it["id"])
            if not v:
                continue
            it["sentiment"], it["sentiment_src"] = v["sentiment"], "ai"
            if v.get("minister") and v["minister"] != "none":
                it["minister_sentiment"] = v["minister"]
            if not v["relevant"]:
                it["hidden"], it["hidden_reason"] = 1, "AI: " + (v["reason"] or "not relevant")
                if it["kind"] != "comment" and it.get("url"):
                    hidden_parents.add(it["url"])
        for it in kept:  # comments of an AI-rejected post are hidden too
            if it["kind"] == "comment" and it.get("parent_url") in hidden_parents and not it.get("hidden"):
                it["hidden"], it["hidden_reason"] = 1, "AI: parent post not relevant"
        stats["ai_hidden"] = sum(1 for i in kept if i.get("hidden"))
    return kept, stats, err


def recheck_stored() -> dict:
    """Re-apply the current rules to everything stored; hide what no longer qualifies."""
    db.init()
    hidden = {"rules": 0, "orphan_comments": 0}
    with db.connect() as c:
        rows = [db.row_to_dict(r) for r in c.execute("SELECT * FROM items WHERE hidden = 0")]
    visible_parents = set()
    to_hide = []
    for it in rows:
        if it["kind"] == "comment":
            continue
        ok, why = rule_check(it)
        if ok:
            visible_parents.add(it["url"])
        else:
            to_hide.append((it["id"], "rules: " + why))
            hidden["rules"] += 1
    hidden["noise_comments"] = 0
    for it in rows:
        if it["kind"] == "comment" and it.get("parent_url") not in visible_parents:
            to_hide.append((it["id"], "rules: parent post not relevant"))
            hidden["orphan_comments"] += 1
        elif it["kind"] == "comment" and is_noise_comment(it.get("text") or ""):
            to_hide.append((it["id"], "rules: greeting/prayer, no opinion"))
            hidden["noise_comments"] += 1
        elif it["kind"] == "comment":
            ev = egypt_evidence(it.get("text") or "")
            if ev["foreign"] and len(ev["foreign"]) > len(ev["egypt"]):
                to_hide.append((it["id"], "rules: comment about another country"))
                hidden["foreign_comments"] = hidden.get("foreign_comments", 0) + 1
    with db.connect() as c:
        c.executemany("UPDATE items SET hidden = 1, hidden_reason = ? WHERE id = ?", [(r, i) for i, r in to_hide])
    return hidden


def backfill_tags() -> int:
    """Recompute topics, Minister references and public voices for stored items (after config changes)."""
    import json
    from analysis import minister_ref, sentiment, tag, voices_in
    db.init()
    with db.connect() as c:
        rows = [dict(r) for r in c.execute("SELECT id, kind, title, text, parent_url, sentiment_src FROM items")]
        parents = {r[0]: " ".join(filter(None, [r[1], r[2]])) for r in c.execute(
            "SELECT url, title, text FROM items WHERE kind != 'comment'")}
    updates = []
    for r in rows:
        own = " ".join(filter(None, [r["title"], r["text"]]))
        ctx = parents.get(r["parent_url"], "") if r["kind"] == "comment" else ""
        topics, kws = tag(own + " " + ctx)
        lab, score = sentiment(own)
        keep_ai = r.get("sentiment_src") == "ai"
        updates.append((json.dumps(topics, ensure_ascii=False), json.dumps(kws, ensure_ascii=False),
                        minister_ref(own, ctx), json.dumps(voices_in(own), ensure_ascii=False),
                        None if keep_ai else lab, None if keep_ai else score, r["id"]))
    with db.connect() as c:
        c.executemany("""UPDATE items SET topics=?, keywords=?, minister_ref=?, voices=?,
                         sentiment=COALESCE(?, sentiment), sentiment_score=COALESCE(?, sentiment_score) WHERE id=?""", updates)
    return len(updates)


if __name__ == "__main__":
    import sys
    from dotenv import load_dotenv
    load_dotenv()
    if "--backfill" in sys.argv:
        print("retagged", backfill_tags())
    if "--recheck" in sys.argv:
        print(recheck_stored())
