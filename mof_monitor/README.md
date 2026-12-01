# MoF Media Monitor

A local dashboard for the Ministry of Finance media team. It collects public news and social media about the Ministry, taxes, customs, salaries, pensions, prices and the economy. Every evening it writes a **Daily Citizen Voice report** covering what people talked about, the recurring complaints and questions, and suggested service fixes.

## Start

```bash
./run.sh
```

The first run installs everything. The dashboard then opens at http://localhost:8050.

## What works immediately and what needs keys

| Source | Needs | What you get |
|---|---|---|
| News (Arabic + English) | nothing | Google News, Egypt edition, for every query in `config/watchlist.yaml` |
| YouTube | `YOUTUBE_API_KEY` | Recent videos about MoF topics **plus their public comments**, i.e. what people say |
| Instagram | `META_ACCESS_TOKEN`, `IG_USER_ID` | Public posts using your hashtags, plus posts from public business accounts you list |
| Facebook | `META_ACCESS_TOKEN`, `FB_PAGE_IDS` | Posts + comments on pages your token can read (your own pages, or others if Meta approves Page Public Content Access) |
| Telegram | `TELEGRAM_API_ID/HASH` + `python telegram_login.py` | Messages from public news channels you list |
| AI daily report | `ANTHROPIC_API_KEY` | Claude groups the day's reactions into themes, causes and recommended actions (Arabic + English) |

Put the keys in `.env`; `.env.example` lists every key. Edit `config/watchlist.yaml` to change keywords, queries, hashtags and channels.

## Daily report

* It is created automatically at `REPORT_TIME` (default 21:00 Cairo). The app collects once more first.
* To create it now, click **Generate today's report** on the dashboard, or run `.venv/bin/python report.py`.
* Each report is saved as `reports/YYYY-MM-DD.html` (open, print or save as PDF) and as `.json`, which you can give to the ChatGPT agent or another AI.

## Privacy and limits

* Only official, public data access is used. There is no scraping and no logging in with fake accounts.
* The names and IDs of people who comment are **not stored**. Only the text, likes and the post link are kept.
* Sentiment is a keyword indicator. AI themes are suggestions, and an analyst must review them before any external action.
* Full keyword search across all public Facebook pages needs a licensed listening tool. Its export can be added as another collector.

## MoF Shield (درع المالية): sites impersonating the Ministry

Open http://localhost:8050/shield or use the **🛡 درع المالية** tab. The page puts the anti-fraud strategy document into practice.

| Stage | What runs here |
|---|---|
| 1. Detect (every hour) | New HTTPS certificates containing MoF-like names (crt.sh); every link found in collected posts and comments; once a day, generated look-alike names (mof-refund.com, maliya-pay.site…) checked in DNS; the **Check a link** box |
| 2. Inspect | Reads the page HTML only (no scripts, no downloads), compares images with the Ministry seal, reads form fields, scam wording, RDAP registration date, hosting and registrar |
| 3. Score /100 | Logo or name 30 · look-alike domain 25 · asks for card/OTP/transfer 25 · scam phrases 10 · domain under 30 days old 10 |
| 4. Label | ≥80 Unauthorized · 50–79 Under review · <50 Watch. A label needs two signals **and** the Ministry's name or logo on the page. `*.gov.eg` is never flagged |
| 5. Takedown and follow-up | Evidence ZIP; Arabic + English report text; links to Google Safe Browsing, Microsoft, Netcraft, APWG, registrar and host abuse contacts, and EG-CERT; **Mark sent** logs each report; hourly up/down checks record when a site is taken down |
| ISPs (NTRA) | Export → `mof-shield.rpz` (DNS RPZ zone that sends flagged domains to the warning page) or a plain blocklist |

Settings such as the allowlist, keywords, weights and warning text are in `config/shield.yaml`.
**Nothing is sent outside automatically.** Every report is reviewed and sent by a person, then marked as sent.
