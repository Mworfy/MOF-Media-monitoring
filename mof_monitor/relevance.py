"""Relevance pipeline: rules first, then (optionally) AI review.

Used by the collectors run in app.py and by `python relevance.py --recheck` to re-filter stored items.
"""
import db
import ai_review
from analysis import enrich, is_egypt_related

KEEP_UNTAGGED = {"facebook"}   # the Ministry's own pages: every post/comment matters


def rule_check(it: dict) -> tuple[bool, str]:
    """Rule-based relevance for one enriched item (comments are handled by their parent)."""
    if not (it["topics"] or it["platform"] in KEEP_UNTAGGED):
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
    for it in rows:
        if it["kind"] == "comment" and it.get("parent_url") not in visible_parents:
            to_hide.append((it["id"], "rules: parent post not relevant"))
            hidden["orphan_comments"] += 1
    with db.connect() as c:
        c.executemany("UPDATE items SET hidden = 1, hidden_reason = ? WHERE id = ?", [(r, i) for i, r in to_hide])
    return hidden


if __name__ == "__main__":
    import sys
    from dotenv import load_dotenv
    load_dotenv()
    if "--recheck" in sys.argv:
        print(recheck_stored())
