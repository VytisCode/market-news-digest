"""Antraštės iš RSS srautų."""
from __future__ import annotations

import calendar
import logging
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone

log = logging.getLogger(__name__)

USER_AGENT = "Mozilla/5.0 (compatible; market-news-digest/1.0)"


@dataclass
class Headline:
    title: str
    link: str
    published: datetime | None


@dataclass
class FeedResult:
    name: str
    url: str
    items: list[Headline] = field(default_factory=list)
    error: str | None = None
    stale: int = 0  # kiek įrašų atmesta kaip per senų


def _entry_time(entry) -> datetime | None:
    for key in ("published_parsed", "updated_parsed"):
        t = entry.get(key)
        if t:
            return datetime.fromtimestamp(calendar.timegm(t), tz=timezone.utc)
    return None


def parse_feed(name: str, url: str, parsed, now: datetime, max_age_hours: int, max_items: int) -> FeedResult:
    """Atrenka šviežius įrašus iš feedparser rezultato. Atskirta nuo tinklo, kad būtų galima testuoti."""
    result = FeedResult(name, url)
    if getattr(parsed, "bozo", False) and not parsed.entries:
        result.error = f"nepavyko nuskaityti ({parsed.get('bozo_exception', 'nežinoma klaida')})"
        return result
    cutoff = now - timedelta(hours=max_age_hours)
    seen: set[str] = set()
    fresh = []
    for entry in parsed.entries:
        title = " ".join((entry.get("title") or "").split())
        link = entry.get("link") or ""
        if not title or title.lower() in seen:
            continue
        published = _entry_time(entry)
        # Įrašai be datos atmetami: negalime patikrinti, ar jie šviežūs.
        if published is None or published < cutoff:
            result.stale += 1
            continue
        seen.add(title.lower())
        fresh.append(Headline(title, link, published))
    fresh.sort(key=lambda h: h.published, reverse=True)
    result.items = fresh[:max_items]
    if not parsed.entries:
        result.error = "srautas tuščias"
    return result


def fetch_feeds(feeds: list[tuple[str, str]], now: datetime, max_age_hours: int, max_items: int) -> list[FeedResult]:
    import feedparser

    results = []
    for name, url in feeds:
        try:
            parsed = feedparser.parse(url, agent=USER_AGENT)
            status = parsed.get("status")
            if status and status >= 400:
                results.append(FeedResult(name, url, error=f"HTTP {status}"))
                continue
            results.append(parse_feed(name, url, parsed, now, max_age_hours, max_items))
        except Exception as exc:
            log.warning("%s: %s", name, exc)
            results.append(FeedResult(name, url, error=str(exc)))
    return results
