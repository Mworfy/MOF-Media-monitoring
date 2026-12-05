"""AI review of collected items (optional — runs only when a Claude API key is configured).

For each NEW item that passed the rule-based filters, Claude decides:
  * relevant  — is it really about Egypt's Ministry of Finance, public finance, taxes, customs, wages,
                pensions, subsidies, prices or the Egyptian economy as citizens experience it?
  * sentiment — negative / neutral / positive, reading Egyptian dialect, sarcasm and complaints properly
  * reason    — a few words explaining a rejection (kept for audit)

Rejected items are hidden from the dashboard and reports, not deleted.
"""
import json
import os

MODEL = os.environ.get("AI_REVIEW_MODEL", "claude-opus-5-5")
BATCH = 40
MAX_PER_RUN = int(os.environ.get("AI_REVIEW_MAX", "400") or 400)

SYSTEM = """You filter a media-monitoring feed for the Egyptian Ministry of Finance's citizen-services team.
For each numbered item decide:

relevant = true only if the item is about EGYPT and at least one of: the Ministry of Finance or the Finance
Minister; taxes, customs, the budget, public debt, revenues or spending; salaries, pensions, subsidies,
ration cards or social support; prices, inflation, the Egyptian pound or the economy as Egyptians experience it.
A comment is relevant if it reacts to such a topic (its parent post is given as context), including short
complaints, questions or praise. Mark relevant = false for other countries (e.g. Tunisia's "قانون المالية",
Lebanon, Iraq, Gulf states, UK, Nigeria), unrelated topics, spam, prayers/greetings with no opinion, and ads.

sentiment toward the subject: "negative" (complaint, anger, fear, mockery, accusation), "positive"
(praise, thanks, relief), else "neutral" (news, questions, facts). Read Egyptian dialect and sarcasm.

minister: the item's stance toward the Finance Minister Ahmed Kouchouk personally (كجوك / وزير المالية):
"positive", "negative", "neutral", or "none" if he is not mentioned or addressed.

reason: max 8 words, only needed when relevant = false.
Return one result per item, using the item numbers given."""

SCHEMA = {
    "type": "object",
    "properties": {
        "results": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "n": {"type": "integer"},
                    "relevant": {"type": "boolean"},
                    "sentiment": {"type": "string", "enum": ["negative", "neutral", "positive"]},
                    "minister": {"type": "string", "enum": ["negative", "neutral", "positive", "none"]},
                    "reason": {"type": "string"},
                },
                "required": ["n", "relevant", "sentiment", "minister", "reason"],
                "additionalProperties": False,
            },
        }
    },
    "required": ["results"],
    "additionalProperties": False,
}


def available() -> bool:
    try:
        import anthropic  # noqa: F401
    except ImportError:
        return False
    return bool(os.environ.get("ANTHROPIC_API_KEY") or os.environ.get("ANTHROPIC_AUTH_TOKEN"))


def _line(i: int, it: dict, context: str) -> str:
    txt = " ".join(filter(None, [it.get("title"), it.get("text")])).replace("\n", " ")[:600]
    src = it.get("source_name") or ""
    ctx = f" [reply to: {context[:200]}]" if context else ""
    return f"[{i}] {it['platform']}/{it['kind']}{(' src=' + src) if src else ''}{ctx} :: {txt}"


def review(items: list[dict], contexts: dict[str, str]) -> tuple[dict[str, dict], str | None]:
    """Return ({item_id: {relevant, sentiment, reason}}, error_message_or_None)."""
    if not items:
        return {}, None
    import anthropic

    client = anthropic.Anthropic()
    out, err = {}, None
    items = items[:MAX_PER_RUN]
    for start in range(0, len(items), BATCH):
        chunk = items[start:start + BATCH]
        body = "\n".join(_line(i, it, contexts.get(it["id"], "")) for i, it in enumerate(chunk, 1))
        try:
            msg = client.beta.messages.create(
                model=MODEL,
                max_tokens=16000,
                betas=["server-side-fallback-2026-07-01"],
                fallbacks="default",
                system=SYSTEM,
                output_config={"effort": "low", "format": {"type": "json_schema", "schema": SCHEMA}},
                messages=[{"role": "user", "content": body}],
            )
        except anthropic.AuthenticationError:
            return out, "Claude API key is invalid"
        except anthropic.RateLimitError:
            err = "Claude rate limit — some items not reviewed"
            break
        except anthropic.APIStatusError as e:
            err = f"Claude API error {e.status_code}"
            continue
        except anthropic.APIConnectionError:
            err = "Could not reach Claude API"
            break
        if msg.stop_reason in ("refusal", "max_tokens"):
            err = f"AI review stopped ({msg.stop_reason}) for one batch"
            continue
        try:
            data = json.loads("".join(b.text for b in msg.content if b.type == "text"))
        except json.JSONDecodeError:
            err = "AI returned unreadable output for one batch"
            continue
        for r in data.get("results", []):
            n = r.get("n")
            if isinstance(n, int) and 1 <= n <= len(chunk):
                out[chunk[n - 1]["id"]] = {"relevant": bool(r["relevant"]), "sentiment": r["sentiment"],
                                           "minister": r.get("minister", "none"),
                                           "reason": (r.get("reason") or "")[:120]}
    return out, err
