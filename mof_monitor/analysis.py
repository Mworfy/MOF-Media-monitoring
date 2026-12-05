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
        return re.compile(r"(?:\s|^)(?:و|ف|ب|ل|ك|ال|وال|بال|لل|فال|كال)?" + re.escape(n)
                          + r"(?:يين|يون|يه|ين|ون|ات|ان|ها|هم|هما|كم|نا|ه|ي|ك)?(?=\s|$)")
    return re.compile(r"(?<!\w)" + re.escape(n) + r"(?!\w)")


def _exact(term: str) -> re.Pattern:
    """Whole-word match for names (places, countries, currencies): prefixes like و/ب/ل/في allowed,
    no suffixes — so الرياض does not match الرياضية, and قنا does not match قناة."""
    n = normalize(str(term)).strip()
    if _ARABIC_CHAR.search(n):
        return re.compile(r"(?:\s|^)(?:و|ف|ب|ل|ك|ال|وال|بال|لل|فال|كال)?" + re.escape(n) + r"(?=\s|$)")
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


@lru_cache(maxsize=1)
def _extras_compiled(config_mtime: float):
    cfg = load_config()
    weak = {k for k, t in (cfg.get("topics") or {}).items() if t.get("weak")}
    m = cfg.get("minister") or {}
    names = [_pattern(n) for n in m.get("names", [])]
    titles = [_pattern(n) for n in m.get("titles", [])]
    voices = []  # (display name, group, pattern) — spelling variants share the first spelling's display name
    for group, g in (cfg.get("voices") or {}).items():
        for n in g.get("names", []):
            voices.append((n, group, _exact(n)))
    return weak, names, titles, voices


def _extras():
    return _extras_compiled(CONFIG_PATH.stat().st_mtime)


def weak_topics() -> set[str]:
    return _extras()[0]


def has_strong_topic(topics: list[str]) -> bool:
    weak = weak_topics()
    return any(t not in weak for t in topics)


@lru_cache(maxsize=1)
def _misc_compiled(config_mtime: float):
    cfg = load_config()
    ign = [normalize(x).strip() for x in (cfg.get("sentiment") or {}).get("ignore_phrases", [])]
    excl = [normalize(x).strip() for x in (cfg.get("minister") or {}).get("exclude", [])]
    nz = cfg.get("noise") or {}
    noise = [_pattern(x) for x in nz.get("comment_patterns", [])]
    return ign, excl, noise, int(nz.get("max_words", 14))


def _misc():
    return _misc_compiled(CONFIG_PATH.stat().st_mtime)


@lru_cache(maxsize=1)
def _negation_compiled(config_mtime: float):
    cfg = load_config()
    s = cfg.get("sentiment") or {}
    clean = lambda xs: [re.escape(v) for v in (normalize(str(x)).strip() for x in xs if isinstance(x, str)) if v]
    negs, poss, bads = clean(s.get("negators", [])), clean(s.get("positive", [])), clean(s.get("negative", []))
    if not negs:
        return None, None
    head = r"(?:\s|^)(?:و|ف)?(?:" + "|".join(negs) + r")\s+(?:و|ب|ال)?"
    mk = lambda words: re.compile(head + "(?:" + "|".join(words) + r")\w{0,2}(?=\s|$)") if words else None
    return mk(poss), mk(bads)


def _negated_hits(norm: str) -> int:
    rx = _negation_compiled(CONFIG_PATH.stat().st_mtime)[0]
    return len(rx.findall(norm)) if rx else 0


def _negated_bad_hits(norm: str) -> int:
    rx = _negation_compiled(CONFIG_PATH.stat().st_mtime)[1]
    return len(rx.findall(norm)) if rx else 0


def _strip_ignored(norm: str) -> str:
    for ph in _misc()[0]:
        if ph:
            norm = norm.replace(" " + ph + " ", " ")
    return norm


def is_noise_comment(text: str) -> bool:
    """A prayer / greeting / cheer with no complaint or question — no opinion to report."""
    norm = normalize(text)
    _, _, noise, max_words = _misc()
    if not any(p.search(norm) for p in noise):
        return False
    if len(norm.split()) > max_words or "؟" in text or "?" in text:
        return False
    label, _ = sentiment(text)
    return label != "negative" and not has_strong_topic(tag(text)[0])


def minister_ref(text: str, context: str = "") -> str | None:
    """'name' if the text names the Minister, 'title' if it says "وزير المالية", 'reply' if only the
    post it replies to mentions him, else None."""
    _, names, titles, _ = _extras()
    norm = normalize(text)
    for ph in _misc()[1]:  # "وزير المالية السابق" etc. is not the current Minister
        if ph:
            norm = norm.replace(" " + ph + " ", " ")
    if any(p.search(norm) for p in names):
        return "name"
    if any(p.search(norm) for p in titles):
        return "title"
    if context:
        cn = normalize(context)
        if any(p.search(cn) for p in names + titles):
            return "reply"
    return None


def voices_in(text: str) -> list[str]:
    """Public figures (from the voices list) named in the text — canonical name per person."""
    norm = normalize(text)
    found = []
    for name, _group, p in _extras()[3]:
        if p.search(norm):
            found.append(name)
    # collapse spelling variants (e.g. عمرو أديب / عمرو اديب) to one entry
    out, seen = [], set()
    for n in found:
        key = normalize(n).strip()
        if key not in seen:
            seen.add(key)
            out.append(n)
    return out


def voice_groups() -> dict[str, str]:
    """name -> group"""
    return {normalize(n).strip(): g for n, g, _ in _extras()[3]}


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
    norm = _strip_ignored(normalize(text))
    _, neg, pos = _rules()[:3]
    n = sum(1 for p in neg if p.search(norm))
    # negated praise ("غير مفيد", "مش كويس") counts as negative, not positive
    negd = _negated_hits(norm)
    n = max(0, n - _negated_bad_hits(norm)) + negd   # "مش فاشلة" cancels out; "غير مفيد" counts as negative
    p_ = max(0, sum(1 for p in pos if p.search(norm)) - negd)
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
    item["minister_ref"] = minister_ref(own, context if item.get("kind") == "comment" else "")
    item["voices"] = voices_in(own)
    if item.get("kind") in ("article", "video"):
        item["story_key"] = story_key(item.get("title") or "")
    return item
