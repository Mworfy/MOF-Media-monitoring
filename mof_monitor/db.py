"""SQLite storage for collected items and collection runs."""
import json
import re
import sqlite3
import threading
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path

DB_PATH = Path(__file__).parent / "data" / "monitor.db"
_lock = threading.Lock()

SCHEMA = """
CREATE TABLE IF NOT EXISTS items (
    id            TEXT PRIMARY KEY,
    platform      TEXT NOT NULL,      -- news | youtube | instagram | facebook | telegram
    kind          TEXT NOT NULL,      -- article | video | comment | post | message
    source_name   TEXT,               -- outlet / channel / page / hashtag (never a private commenter)
    url           TEXT,
    parent_url    TEXT,               -- for comments: the post/video they belong to
    title         TEXT,
    text          TEXT,
    lang          TEXT,
    published_at  TEXT,
    collected_at  TEXT NOT NULL,
    topics        TEXT NOT NULL DEFAULT '[]',
    keywords      TEXT NOT NULL DEFAULT '[]',
    sentiment     TEXT,               -- negative | neutral | positive
    sentiment_score REAL,
    likes         INTEGER,
    comments      INTEGER,
    shares        INTEGER,
    views         INTEGER,
    story_key     TEXT,
    flagged       INTEGER NOT NULL DEFAULT 0,
    note          TEXT
);
CREATE INDEX IF NOT EXISTS idx_items_pub ON items(published_at);
CREATE INDEX IF NOT EXISTS idx_items_platform ON items(platform);
CREATE INDEX IF NOT EXISTS idx_items_story ON items(story_key);

CREATE TABLE IF NOT EXISTS runs (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    collector   TEXT NOT NULL,
    started_at  TEXT NOT NULL,
    finished_at TEXT,
    status      TEXT,                 -- ok | skipped | error
    new_items   INTEGER DEFAULT 0,
    message     TEXT
);
"""


def now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


@contextmanager
def connect():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    with _lock:
        conn = sqlite3.connect(DB_PATH)
        conn.row_factory = sqlite3.Row
        try:
            yield conn
            conn.commit()
        finally:
            conn.close()


def init():
    with connect() as c:
        c.executescript(SCHEMA)
        cols = {r[1] for r in c.execute("PRAGMA table_info(items)")}
        if "origin" not in cols:  # local | international
            c.execute("ALTER TABLE items ADD COLUMN origin TEXT DEFAULT 'local'")
        for col, ddl in (("hidden", "INTEGER NOT NULL DEFAULT 0"), ("hidden_reason", "TEXT"), ("sentiment_src", "TEXT"),
                         ("minister_ref", "TEXT"), ("minister_sentiment", "TEXT"), ("voices", "TEXT NOT NULL DEFAULT '[]'")):
            if col not in cols:
                c.execute(f"ALTER TABLE items ADD COLUMN {col} {ddl}")
        c.execute("CREATE INDEX IF NOT EXISTS idx_items_hidden ON items(hidden)")


ITEM_FIELDS = [
    "id", "platform", "kind", "source_name", "url", "parent_url", "title", "text",
    "lang", "published_at", "collected_at", "topics", "keywords", "sentiment",
    "sentiment_score", "likes", "comments", "shares", "views", "story_key", "origin", "hidden", "hidden_reason", "sentiment_src",
    "minister_ref", "minister_sentiment", "voices",
]


def upsert_items(items: list[dict]) -> int:
    """Insert new items; refresh engagement counts on existing ones. Returns # new."""
    new = 0
    with connect() as c:
        for it in items:
            row = {k: it.get(k) for k in ITEM_FIELDS}
            row["topics"] = json.dumps(it.get("topics", []), ensure_ascii=False)
            row["keywords"] = json.dumps(it.get("keywords", []), ensure_ascii=False)
            row["voices"] = json.dumps(it.get("voices", []), ensure_ascii=False)
            row["collected_at"] = row["collected_at"] or now_iso()
            row["origin"] = row["origin"] or "local"
            row["hidden"] = int(row["hidden"] or 0)
            row["sentiment_src"] = row["sentiment_src"] or "rules"
            exists = c.execute("SELECT 1 FROM items WHERE id=?", (row["id"],)).fetchone()
            if exists:
                c.execute(
                    "UPDATE items SET likes=?, comments=?, shares=?, views=? WHERE id=?",
                    (row["likes"], row["comments"], row["shares"], row["views"], row["id"]),
                )
            else:
                cols = ",".join(ITEM_FIELDS)
                qs = ",".join("?" for _ in ITEM_FIELDS)
                c.execute(f"INSERT INTO items ({cols}) VALUES ({qs})", [row[k] for k in ITEM_FIELDS])
                new += 1
    return new


def start_run(collector: str) -> int:
    with connect() as c:
        cur = c.execute(
            "INSERT INTO runs (collector, started_at, status) VALUES (?, ?, 'running')",
            (collector, now_iso()),
        )
        return cur.lastrowid


_SECRET = re.compile(r"(key|access_token|token|api_hash)=[^&\s'\"]+", re.I)


def redact(text: str) -> str:
    """Remove API keys/tokens from URLs in error messages before they are stored or shown."""
    return _SECRET.sub(r"\1=***", text or "")


def finish_run(run_id: int, status: str, new_items: int = 0, message: str = ""):
    message = redact(message)
    with connect() as c:
        c.execute(
            "UPDATE runs SET finished_at=?, status=?, new_items=?, message=? WHERE id=?",
            (now_iso(), status, new_items, message[:500], run_id),
        )


def row_to_dict(r: sqlite3.Row) -> dict:
    d = dict(r)
    for k in ("topics", "keywords", "voices"):
        if k in d and isinstance(d[k], str):
            d[k] = json.loads(d[k] or "[]")
    return d


def existing_ids(ids: list[str]) -> set[str]:
    out = set()
    with connect() as c:
        for i in range(0, len(ids), 500):
            chunk = ids[i:i + 500]
            out |= {r[0] for r in c.execute(f"SELECT id FROM items WHERE id IN ({','.join('?' * len(chunk))})", chunk)}
    return out


def visible_parent_urls(urls: list[str]) -> set[str]:
    out = set()
    with connect() as c:
        for i in range(0, len(urls), 500):
            chunk = urls[i:i + 500]
            out |= {r[0] for r in c.execute(
                f"SELECT url FROM items WHERE hidden = 0 AND url IN ({','.join('?' * len(chunk))})", chunk)}
    return out
