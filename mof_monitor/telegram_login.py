"""One-time Telegram login. Run:  python telegram_login.py
You will be asked for your phone number and the code Telegram sends you.
"""
from dotenv import load_dotenv

load_dotenv()

from telethon.sync import TelegramClient  # noqa: E402

from collectors import env  # noqa: E402
from collectors.telegram import SESSION  # noqa: E402

SESSION.parent.mkdir(parents=True, exist_ok=True)
with TelegramClient(str(SESSION), int(env("TELEGRAM_API_ID")), env("TELEGRAM_API_HASH")) as client:
    me = client.get_me()
    print(f"Logged in. Session saved to {SESSION}.session")
