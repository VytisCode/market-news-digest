import time
from datetime import date, datetime, timedelta, timezone

import feedparser
import pytest

from digest.news import parse_feed
from digest.prices import compute_quote
from digest.render import fmt_num, fmt_pct, render_html, render_markdown, top_movers

NOW = datetime(2026, 12, 14, 6, 0, tzinfo=timezone.utc)


def rss(items):
    body = "".join(f"<item><title>{t}</title><link>https://ex.com/{i}</link>"
                   + (f"<pubDate>{d}</pubDate>" if d else "") + "</item>"
                   for i, (t, d) in enumerate(items))
    return f"<?xml version='1.0'?><rss version='2.0'><channel><title>T</title>{body}</channel></rss>"


def test_compute_quote_changes():
    closes = [(date(2026, 12, d), v) for d, v in
              [(4, 100.0), (7, 101.0), (8, 102.0), (9, 103.0), (10, 99.0), (11, 110.0)]]
    q = compute_quote("^X", "X", closes)
    assert q.last == 110.0 and q.last_date == date(2026, 12, 11)
    assert q.change_1d_pct == pytest.approx(11.1111, rel=1e-4)
    assert q.change_5d_pct == pytest.approx(10.0)


def test_compute_quote_skips_nan_and_short_history():
    q = compute_quote("^X", "X", [(date(2026, 12, 10), 50.0), (date(2026, 12, 11), float("nan"))])
    assert q.last == 50.0 and q.change_1d_pct is None and q.change_5d_pct is None
    assert compute_quote("^X", "X", []).error == "nėra duomenų"


def test_lithuanian_number_format():
    assert fmt_num(7066.17) == "7 066,17"
    assert fmt_pct(-3.16) == "−3,16 %"
    assert fmt_pct(0.28) == "+0,28 %"
    assert fmt_pct(None) == "–"


def test_parse_feed_filters_stale_undated_and_duplicates():
    fresh = (NOW - timedelta(hours=2)).strftime("%a, %d %b %Y %H:%M:%S GMT")
    old = (NOW - timedelta(days=400)).strftime("%a, %d %b %Y %H:%M:%S GMT")
    parsed = feedparser.parse(rss([("Stocks rally", fresh), ("Stocks  rally", fresh),
                                   ("Old news", old), ("No date", None)]))
    r = parse_feed("F", "u", parsed, NOW, 36, 8)
    assert [h.title for h in r.items] == ["Stocks rally"]
    assert r.stale == 2 and r.error is None


def test_parse_feed_broken():
    r = parse_feed("F", "u", feedparser.parse("not xml at all <<<"), NOW, 36, 8)
    assert r.items == [] and r.error


def _groups():
    def q(sym, name, d1):
        return compute_quote(sym, name, [(date(2026, 12, 10), 100.0), (date(2026, 12, 11), 100.0 + d1)])
    return {"JAV": [q("^GSPC", "S&P 500", 0.3), q("^VIX", "VIX", 9.0)],
            "Azija ir Ramusis vandenynas": [q("^N225", "Nikkei", 2.1), q("^AXJO", "ASX", -0.1)],
            "Obligacijos, valiutos ir žaliavos": [q("BZ=F", "Brent", -6.0)]}


def test_top_movers_excludes_vix_and_commodities():
    gainers, losers = top_movers(_groups())
    assert [g.name for g in gainers] == ["Nikkei", "S&P 500"]
    assert [l.name for l in losers] == ["ASX"]


def test_render_outputs():
    parsed = feedparser.parse(rss([("Fed &amp; ECB", (NOW - timedelta(hours=1)).strftime("%a, %d %b %Y %H:%M:%S GMT"))]))
    feeds = [parse_feed("F", "u", parsed, NOW, 36, 8)]
    md = render_markdown(NOW, "Europe/Vilnius", _groups(), feeds)
    assert "2026-12-14 (pirmadienis)" in md and "| S&P 500 | 100,30 |" in md and "Antraštės" in md
    page = render_html(NOW, "Europe/Vilnius", _groups(), feeds)
    assert "[Fed & ECB](https://ex.com/0)" in md
    assert "<a href='https://ex.com/0'>Fed &amp; ECB</a>" in page


def test_main_writes_report_and_skips_email(tmp_path, monkeypatch):
    from digest import main as m
    from digest.news import FeedResult
    monkeypatch.delenv("SMTP_USER", raising=False)
    monkeypatch.setattr(m, "fetch_quotes", lambda inst: [compute_quote(s, n, [(date(2026, 12, 11), 1.0)]) for s, n in inst])
    monkeypatch.setattr(m, "fetch_feeds", lambda feeds, *a: [FeedResult(n, u, error="HTTP 403") for n, u in feeds])
    assert m.main(["--out", str(tmp_path), "--site", str(tmp_path / "site")]) == 0
    assert (tmp_path / "latest.md").read_text(encoding="utf-8").startswith("# Pasaulio")
    import json
    data = json.loads((tmp_path / "site" / "data.json").read_text(encoding="utf-8"))
    assert data["groups"][0]["quotes"][0]["history"] == [["2026-12-11", 1.0]]
    assert data["feeds"][0]["error"] == "HTTP 403"


def test_main_fails_when_no_data(tmp_path, monkeypatch):
    from digest import main as m
    from digest.news import FeedResult
    from digest.prices import Quote
    monkeypatch.setattr(m, "fetch_quotes", lambda inst: [Quote(s, n, None, None, None, None, "x") for s, n in inst])
    monkeypatch.setattr(m, "fetch_feeds", lambda feeds, *a: [FeedResult(n, u, error="x") for n, u in feeds])
    assert m.main(["--out", str(tmp_path), "--site", str(tmp_path / "s"), "--no-email"]) == 1


def test_stale_quote_excluded_from_movers_and_flagged():
    from digest.render import render_markdown
    groups = _groups()
    stale = compute_quote("^KS11", "Kospi", [(date(2026, 12, 9), 100.0), (date(2026, 12, 10), 90.0)])
    groups["Azija ir Ramusis vandenynas"].append(stale)
    gainers, losers = top_movers(groups)
    assert "Kospi" not in [q.name for q in gainers + losers]
    md = render_markdown(NOW, "Europe/Vilnius", groups, [])
    assert "| Kospi | 90,00 | 12-10 ⚠ |" in md


def test_yield_change_in_percentage_points():
    from digest.render import fmt_change
    q = compute_quote("^TNX", "10y", [(date(2026, 12, 10), 4.85), (date(2026, 12, 11), 4.89)])
    assert fmt_change(q, "1d") == "+0,04 p. p."
