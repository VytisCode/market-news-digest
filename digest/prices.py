"""Kainų duomenys iš Yahoo Finance (per neoficialią yfinance biblioteką)."""
from __future__ import annotations

import logging
from dataclasses import dataclass
from datetime import date

log = logging.getLogger(__name__)


@dataclass
class Quote:
    symbol: str
    name: str
    last: float | None
    last_date: date | None
    change_1d_pct: float | None
    change_5d_pct: float | None
    error: str | None = None
    change_1d_abs: float | None = None
    change_5d_abs: float | None = None
    history: list[tuple[date, float]] | None = None


def compute_quote(symbol: str, name: str, closes: list[tuple[date, float]]) -> Quote:
    """Iš uždarymo kainų sąrašo (seniausia pirma) apskaičiuoja paskutinę kainą ir pokyčius."""
    clean = [(d, c) for d, c in closes if c is not None and c == c]  # c == c atmeta NaN
    if not clean:
        return Quote(symbol, name, None, None, None, None, error="nėra duomenų")
    last_date, last = clean[-1]
    d1 = _pct(last, clean[-2][1]) if len(clean) >= 2 else None
    d5 = _pct(last, clean[-6][1]) if len(clean) >= 6 else None
    a1 = last - clean[-2][1] if len(clean) >= 2 else None
    a5 = last - clean[-6][1] if len(clean) >= 6 else None
    return Quote(symbol, name, last, last_date, d1, d5, change_1d_abs=a1, change_5d_abs=a5, history=clean)


def _pct(new: float, old: float) -> float | None:
    if not old:
        return None
    return (new / old - 1.0) * 100.0


def _closes_from_history(df) -> list[tuple[date, float]]:
    series = df["Close"].dropna()
    return [(idx.date(), float(v)) for idx, v in series.items()]


def _refetch_single(symbol: str, name: str) -> Quote | None:
    """Bendras atsisiuntimas kartais praleidžia paskutinę Azijos rinkų dieną; bandome atskirai."""
    import yfinance as yf
    try:
        df = yf.Ticker(symbol).history(period="6mo", interval="1d", auto_adjust=False)
        return compute_quote(symbol, name, _closes_from_history(df))
    except Exception as exc:
        log.warning("%s (atskirai): %s", symbol, exc)
        return None


def fetch_quotes(instruments: list[tuple[str, str]]) -> list[Quote]:
    quotes = _fetch_bulk(instruments)
    newest = max((q.last_date for q in quotes if q.last_date), default=None)
    for i, q in enumerate(quotes):
        if newest and (q.last_date is None or q.last_date < newest):
            better = _refetch_single(q.symbol, q.name)
            if better and better.last_date and (q.last_date is None or better.last_date > q.last_date):
                log.info("%s: atnaujinta iki %s", q.symbol, better.last_date)
                quotes[i] = better
    return quotes


def _fetch_bulk(instruments: list[tuple[str, str]]) -> list[Quote]:
    import yfinance as yf

    symbols = [s for s, _ in instruments]
    try:
        data = yf.download(symbols, period="6mo", interval="1d", auto_adjust=False,
                           progress=False, group_by="ticker", threads=False)
    except Exception as exc:  # tinklo ar Yahoo klaida: grąžiname klaidas, bet nenulūžtame
        log.warning("yfinance klaida: %s", exc)
        return [Quote(s, n, None, None, None, None, error=str(exc)) for s, n in instruments]

    quotes = []
    for symbol, name in instruments:
        try:
            quotes.append(compute_quote(symbol, name, _closes_from_history(data[symbol])))
        except Exception as exc:
            log.warning("%s: %s", symbol, exc)
            quotes.append(Quote(symbol, name, None, None, None, None, error="nėra duomenų"))
    return quotes
