"""Telegram public channels via the official Telegram API (Telethon).

One-time setup: fill TELEGRAM_API_ID / TELEGRAM_API_HASH in .env, then run
    python telegram_login.py
and log in with your own phone number. The session is saved in data/.
"""
import asyncio
from datetime import datetime, timedelta, timezone
from pathlib import Path

from analysis import make_id
from . import NotConfigured, env, iso

NAME = "telegram"
LABEL = "Telegram public channels"
SESSION = Path(__file__).parent.parent / "data" / "telegram"


def is_configured(_env=None) -> bool:
    return bool(env("TELEGRAM_API_ID") and env("TELEGRAM_API_HASH")
                and SESSION.with_suffix(".session").exists())


def collect(cfg: dict, _env=None) -> list[dict]:
    if not is_configured():
        raise NotConfigured("Telegram keys missing or not logged in (run telegram_login.py)")
    tcfg = cfg.get("telegram") or {}
    channels = tcfg.get("channels") or []
    if not channels:
        return []
    since = datetime.now(timezone.utc) - timedelta(hours=int(tcfg.get("lookback_hours", 48)))
    loop = asyncio.new_event_loop()
    try:
        return loop.run_until_complete(_collect(channels, since))
    finally:
        loop.close()


async def _collect(channels: list[str], since: datetime) -> list[dict]:
    from telethon import TelegramClient

    items = []
    client = TelegramClient(str(SESSION), int(env("TELEGRAM_API_ID")), env("TELEGRAM_API_HASH"))
    await client.connect()
    try:
        if not await client.is_user_authorized():
            raise NotConfigured("Telegram session expired — run telegram_login.py again")
        for ch in channels:
            entity = await client.get_entity(ch)
            title = getattr(entity, "title", ch)
            async for msg in client.iter_messages(entity, limit=3000):  # stops at the lookback date
                if msg.date < since:
                    break
                if not msg.message:
                    continue
                items.append({
                    "id": make_id("telegram", f"{ch}/{msg.id}"),
                    "platform": "telegram", "kind": "message",
                    "source_name": title,
                    "url": f"https://t.me/{ch}/{msg.id}", "title": None,
                    "text": msg.message[:3000],
                    "published_at": iso(msg.date),
                    "views": msg.views, "shares": msg.forwards,
                    "comments": getattr(getattr(msg, "replies", None), "replies", None),
                })
    finally:
        await client.disconnect()
    return items
