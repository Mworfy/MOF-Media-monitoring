"""Text normalisation, topic tagging, indicative sentiment and de-duplication."""
import hashlib
import re
from functools import lru_cache
from pathlib import Path

import yaml

CONFIG_PATH = Path(__file__).parent / "config" / "watchlist.yaml"

_AR_DIACRITICS = re.compile(r"[ؗ-ًؚ-ْٰـ]")  # harakat + tatweel
_ARABIC_CHAR = re.compile(r"[؀-ۿ]")
_NON_WORD = re.compile(r"[^\w\s]", re.UNICODE)
_SPACES = re.compile(r"\s+")


def load_config() -> dict:
    with open(CONFIG_PATH, encoding="utf-8") as f:
        return yaml.safe_load(f) or {}


def normalize(text: str) -> str:
    """Normalise Arabic spelling variants so أ/إ/آ/ا, ة/ه, ى/ي and diacritics all match."""
    if not text:
        return ""
    t = _AR_DIACRITICS.sub("", text)
    t = re.sub("[إأآٱ]", "ا", t)
    t = t.replace("ة", "ه").replace("ى", "ي").replace("ؤ", "و").replace("ئ", "ي")
    t = t.lower().replace("_", " ").replace("#", " ")
    t = _NON_WORD.sub(" ", t)
    return " " + _SPACES.sub(" ", t).strip() + " "


def detect_lang(text: str) -> str:
    if not text:
        return "unknown"
    letters = [c for c in text if c.isalpha()]
    if not letters:
        return "unknown"
    ar = sum(1 for c in letters if _ARABIC_CHAR.match(c))
    return "ar" if ar / len(letters) > 0.3 else "en"


def _pattern(term: str) -> re.Pattern:
    n = normalize(term).strip()
    # Arabic: allow attached prefixes (و، ب، ل، ال، فال...) and suffixes; English: word boundaries.
    if _ARABIC_CHAR.search(n):
        # allowed endings: real Arabic suffixes only (so مصر ≠ مصرف, قنا ≠ قناة)
        return re.compile(r"(?:\s|^)(?:و|ف|ب|ل|ك|وال|بال|لل|فال)?" + re.escape(n)
                          + r"(?:يين|يون|يه|ين|ون|ات|ان|ها|هم|هما|كم|نا|ه|ي|ك)?(?=\s|$)")
    return re.compile(r"(?<!\w)" + re.escape(n) + r"(?!\w)")


def _exact(term: str) -> re.Pattern:
    """Whole-word match for names (places, countries, currencies): prefixes like و/ب/ل/في allowed,
    no suffixes — so الرياض does not match الرياضية, and قنا does not match قناة."""
    n = normalize(str(term)).strip()
    if _ARABIC_CHAR.search(n):
        return re.compile(r"(?:\s|^)(?:و|ف|ب|ل|ك|وال|بال|لل|فال)?" + re.escape(n) + r"(?=\s|$)")
    return re.compile(r"(?<!\w)" + re.escape(n) + r"(?!\w)")


@lru_cache(maxsize=1)
def _compiled(config_mtime: float):
    cfg = load_config()
    topics = {
        key: [(kw, _pattern(kw)) for kw in t.get("keywords", [])]
        for key, t in (cfg.get("topics") or {}).items()
    }
    sent = cfg.get("sentiment") or {}
    neg = [_pattern(w) for w in sent.get("negative", [])]
    pos = [_pattern(w) for w in sent.get("positive", [])]
    egypt = [(w, _exact(w)) for w in cfg.get("egypt_markers", [])]
    foreign = [(w, _exact(w)) for w in cfg.get("foreign_markers", [])]
    sources = {normalize(str(s)).strip() for s in cfg.get("egypt_sources", [])}
    return topics, neg, pos, egypt, foreign, sources


def _rules():
    return _compiled(CONFIG_PATH.stat().st_mtime)


def egypt_evidence(text: str, source: str | None = None) -> dict:
    """Count Egyptian vs foreign evidence in a text (+ whether the source itself is Egyptian)."""
    _, _, _, egypt, foreign, sources = _rules()
    norm = normalize(text)
    eg = sorted({w for w, p in egypt if p.search(norm)})
    fr = sorted({w for w, p in foreign if p.search(norm)})
    src = normalize(source or "").strip()
    egypt_source = bool(src) and (src in sources or any(s and len(s) > 3 and s in src for s in sources)
                                  or bool(re.search(r"(^|\s)(مصر|مصري|المصري|المصريه)(\s|$)|egypt", src)))
    return {"egypt": eg, "foreign": fr, "egypt_source": egypt_source}


def is_egypt_related(text: str, lang: str | None = None, source: str | None = None,
                     strict: bool = False) -> bool:
    """Decide whether an item is about Egypt.

    strict=False (news articles from Egypt-edition searches): keep unless foreign evidence outweighs Egyptian.
    strict=True  (YouTube, Telegram, foreign media): require positive Egyptian evidence — an Egyptian
                 marker in the text, or an Egyptian source — and not outweighed by foreign evidence.
    English items are always strict (international coverage of Egypt names Egypt).
    """
    ev = egypt_evidence(text, source)
    eg = len(ev["egypt"]) + (1 if ev["egypt_source"] else 0)
    fr = len(ev["foreign"])
    if (lang or detect_lang(text)) == "en":
        strict = True
    if strict:
        return eg > 0 and eg >= fr
    return fr == 0 or eg >= fr


def tag(text: str) -> tuple[list[str], list[str]]:
    """Return (topics, matched keywords)."""
    norm = normalize(text)
    topics_rules = _rules()[0]
    topics, kws = [], []
    for key, rules in topics_rules.items():
        hit = [kw for kw, p in rules if p.search(norm)]
        if hit:
            topics.append(key)
            kws.extend(hit)
    return topics, sorted(set(kws))


def sentiment(text: str) -> tuple[str, float]:
    """Indicative lexicon score in [-1, 1]. Not a substitute for analyst judgement."""
    norm = normalize(text)
    _, neg, pos = _rules()[:3]
    n = sum(1 for p in neg if p.search(norm))
    p_ = sum(1 for p in pos if p.search(norm))
    if n == p_ == 0:
        return "neutral", 0.0
    score = round((p_ - n) / (p_ + n), 2)
    label = "positive" if score > 0.2 else "negative" if score < -0.2 else "neutral"
    return label, score


def make_id(platform: str, external_id: str) -> str:
    return hashlib.sha1(f"{platform}:{external_id}".encode()).hexdigest()[:20]


def story_key(title: str) -> str | None:
    """Group syndicated copies of the same headline ("Title - Outlet")."""
    if not title:
        return None
    base = re.split(r"\s[-–|]\s(?=[^-–|]+$)", title)[0]
    norm = normalize(base).strip()[:70]
    return hashlib.sha1(norm.encode()).hexdigest()[:16] if norm else None


def enrich(item: dict, context: str = "") -> dict:
    """Add lang, topics, keywords, sentiment and story key to a raw item.

    `context` (e.g. the parent video title) helps tag short comments, but
    sentiment is scored on the item's own text only.
    """
    own = " ".join(filter(None, [item.get("title"), item.get("text")]))
    item["lang"] = item.get("lang") or detect_lang(own)
    item["topics"], item["keywords"] = tag(own + " " + context)
    item["sentiment"], item["sentiment_score"] = sentiment(own)
    if item.get("kind") in ("article", "video"):
        item["story_key"] = story_key(item.get("title") or "")
    return item
