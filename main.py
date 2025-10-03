from __future__ import annotations

import os
import sys
from datetime import date, datetime
from zoneinfo import ZoneInfo

import httpx

JST = ZoneInfo("Asia/Tokyo")
TARGET = date(2025, 11, 2)
FEST_DAYS = {date(2025, 11, 2), date(2025, 11, 3)}
WEBHOOK_URL = os.environ.get("DISCORD_WEBHOOK_URL")


def build_message(today: date) -> str | None:
    if today > max(FEST_DAYS):
        return None

    if today in FEST_DAYS:
        return "📣 **本日は、雙峰祭当日です！ 📣**"

    days_left = (TARGET - today).days
    if days_left <= 0:
        return None

    return f"本日のカウントダウン:\n💥 雙峰祭まであと **{days_left}日 💥**"


def main() -> int:
    if not WEBHOOK_URL:
        print("ERROR: DISCORD_WEBHOOK_URL is not set", file=sys.stderr)
        return 1

    now_jst = datetime.now(JST)
    msg = build_message(now_jst.date())
    if not msg:
        print("No post today (outside countdown window).")
        return 0

    payload = {"content": msg, "allowed_mentions": {"parse": []}}
    with httpx.Client(timeout=30) as client:
        r = client.post(WEBHOOK_URL, json=payload)
        r.raise_for_status()
    print("Posted.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
