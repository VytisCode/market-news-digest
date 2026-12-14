"""Duomenys dashboard'ui (site/data.json)."""
from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from .news import FeedResult
from .prices import Quote
from .render import YIELD_SYMBOLS, newest_date


def build_payload(now: datetime, tz: str, groups: dict[str, list[Quote]], feeds: list[FeedResult],
                  comparisons: list[tuple[str, list[str]]] | None = None) -> dict:
    newest = newest_date(groups)

    def quote(q: Quote) -> dict:
        return {
            "symbol": q.symbol, "name": q.name, "error": q.error,
            "last": q.last, "date": q.last_date.isoformat() if q.last_date else None,
            "stale": bool(q.last_date and newest and q.last_date < newest),
            "yield": q.symbol in YIELD_SYMBOLS,
            "d1": q.change_1d_pct, "d5": q.change_5d_pct,
            "d1abs": q.change_1d_abs, "d5abs": q.change_5d_abs,
            "history": [[d.isoformat(), round(v, 6)] for d, v in (q.history or [])],
        }

    return {
        "generated": now.astimezone(ZoneInfo(tz)).isoformat(timespec="minutes"),
        "timezone": tz,
        "comparisons": [{"name": n, "symbols": syms} for n, syms in (comparisons or [])],
        "groups": [{"name": g, "quotes": [quote(q) for q in qs]} for g, qs in groups.items()],
        "feeds": [{"name": f.name, "error": f.error,
                   "items": [{"title": h.title, "link": h.link,
                              "published": h.published.isoformat() if h.published else None} for h in f.items]}
                  for f in feeds],
    }


def write_site_data(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
