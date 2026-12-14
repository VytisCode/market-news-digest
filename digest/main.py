"""Paleidimas: python -m digest.main [--no-email] [--out reports]"""
from __future__ import annotations

import argparse
import logging
import sys
from datetime import datetime, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

from . import config, emailer
from .news import fetch_feeds
from .prices import fetch_quotes
from .render import render_html, render_markdown, title_line
from .site import build_payload, write_site_data


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Kasdienė rinkų suvestinė")
    ap.add_argument("--out", default="reports", help="katalogas Markdown failams")
    ap.add_argument("--site", default="site", help="dashboard'o katalogas (įrašomas data.json)")
    ap.add_argument("--no-email", action="store_true", help="nesiųsti el. laiško")
    args = ap.parse_args(argv)
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")

    now = datetime.now(timezone.utc)
    all_instruments = [i for items in config.INSTRUMENTS.values() for i in items]
    quotes = {q.symbol: q for q in fetch_quotes(all_instruments)}
    groups = {g: [quotes[s] for s, _ in items] for g, items in config.INSTRUMENTS.items()}
    feeds = fetch_feeds(config.FEEDS, now, config.MAX_NEWS_AGE_HOURS, config.MAX_ITEMS_PER_FEED)

    ok_quotes = sum(q.error is None for q in quotes.values())
    ok_feeds = sum(f.error is None and bool(f.items) for f in feeds)
    logging.info("Kainos: %d/%d, srautai su naujienomis: %d/%d", ok_quotes, len(quotes), ok_feeds, len(feeds))
    if ok_quotes == 0 and ok_feeds == 0:
        logging.error("Negauta jokių duomenų, suvestinė nekuriama.")
        return 1

    md = render_markdown(now, config.TIMEZONE, groups, feeds)
    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)
    local_date = now.astimezone(ZoneInfo(config.TIMEZONE)).date()
    path = out_dir / f"{local_date}.md"
    path.write_text(md, encoding="utf-8")
    (out_dir / "latest.md").write_text(md, encoding="utf-8")
    logging.info("Įrašyta: %s", path)
    write_site_data(Path(args.site) / "data.json", build_payload(now, config.TIMEZONE, groups, feeds, config.COMPARISONS))

    settings = None if args.no_email else emailer.smtp_settings()
    if settings:
        emailer.send(title_line(now, config.TIMEZONE), md, render_html(now, config.TIMEZONE, groups, feeds), settings)
        logging.info("El. laiškas išsiųstas: %s", ", ".join(settings["to"]))
    elif not args.no_email:
        logging.info("El. paštas nesukonfigūruotas (SMTP_USER/SMTP_PASSWORD/MAIL_TO), laiškas nesiunčiamas.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
