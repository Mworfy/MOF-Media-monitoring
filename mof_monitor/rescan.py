"""Re-scan sites with MoF Scanner and re-score them.

  python rescan.py                 # all flagged (unauthorized/review) sites
  python rescan.py mof.net mof.app # specific domains
  python rescan.py --blocked       # also sites whose title is a security block page ("Access denied")
"""
import concurrent.futures as cf
import json
import re
import sys

from dotenv import load_dotenv

load_dotenv(".env")

import db  # noqa: E402
import scanner  # noqa: E402
import shield  # noqa: E402


def seed_of(s: dict) -> dict | None:
    ind = s.get("indicators") or {}
    res = ind.get("urlscan_result") or ""
    m = re.search(r"/result/([0-9a-f-]{36})", res)
    if not (m or ind.get("screenshot")):
        return None
    return {"url": s.get("url"), "title": s.get("title"), "uuid": m.group(1) if m else None, "time": "",
            "screenshot": ind.get("screenshot"), "result": res, "country": ind.get("hosting_country"),
            "asnname": ind.get("asn")}


def rescan(domain: str) -> tuple[str, str, int, str]:
    s = shield.get(domain) or {"url": f"https://{domain}/", "source": "manual"}
    before = s.get("status")
    try:
        res = shield.save(shield.inspect(domain, s.get("url"), s.get("source", "manual"), seed_of(s)))
        sc = scanner.latest(domain)
        return domain, f"{before} → {res['status']}", res["score"], (sc or {}).get("ip") or ""
    except Exception as e:
        return domain, f"error {type(e).__name__}", 0, ""


if __name__ == "__main__":
    scanner.init()
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    with db.connect() as c:
        if args:
            domains = args
        else:
            domains = [r[0] for r in c.execute("SELECT domain FROM sites WHERE status IN ('unauthorized','review') ORDER BY score DESC")]
            if "--blocked" in sys.argv:
                domains += [r[0] for r in c.execute("SELECT domain FROM sites WHERE title LIKE 'Access denied%' AND status NOT IN ('unauthorized','review')")]
    print(f"re-scanning {len(domains)} sites…", flush=True)
    done = 0
    with cf.ThreadPoolExecutor(4) as ex:
        for d, change, score, ip in ex.map(rescan, domains):
            done += 1
            print(f"[{done}/{len(domains)}] {d}: {change} ({score}) {ip}", flush=True)
    with db.connect() as c:
        print("statuses:", json.dumps(dict(c.execute("SELECT status, COUNT(*) FROM sites GROUP BY status").fetchall())))
        print("scans:", tuple(c.execute("SELECT COUNT(*), SUM(ok), COUNT(DISTINCT ip), COUNT(DISTINCT text_sha256) FROM scans").fetchone()))
