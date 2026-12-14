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


def compute_quote(symbol: str, name: str, closes: list[tuple[date, float]]) -> Quote:
    """Iš uždarymo kainų sąrašo (seniausia pirma) apskaičiuoja paskutinę kainą ir pokyčius."""
    clean = [(d, c) for d, c in closes if c is not None and c == c]  # c == c atmeta NaN
    if not clean:
        return Quote(symbol, name, None, None, None, None, error="nėra duomenų")
    last_date, last = clean[-1]
    d1 = _pct(last, clean[-2][1]) if len(clean) >= 2 else None
    d5 = _pct(last, clean[-6][1]) if len(clean) >= 6 else None
    return Quote(symbol, name, last, last_date, d1, d5)


def _pct(new: float, old: float) -> float | None:
    if not old:
        return None
    return (new / old - 1.0) * 100.0


def fetch_quotes(instruments: list[tuple[str, str]]) -> list[Quote]:
    import yfinance as yf

    symbols = [s for s, _ in instruments]
    try:
        data = yf.download(symbols, period="1mo", interval="1d", auto_adjust=False,
                           progress=False, group_by="ticker", threads=True)
    except Exception as exc:  # tinklo ar Yahoo klaida: grąžiname klaidas, bet nenulūžtame
        log.warning("yfinance klaida: %s", exc)
        return [Quote(s, n, None, None, None, None, error=str(exc)) for s, n in instruments]

    quotes = []
    for symbol, name in instruments:
        try:
            series = data[symbol]["Close"].dropna()
            closes = [(idx.date(), float(v)) for idx, v in series.items()]
            quotes.append(compute_quote(symbol, name, closes))
        except Exception as exc:
            log.warning("%s: %s", symbol, exc)
            quotes.append(Quote(symbol, name, None, None, None, None, error="nėra duomenų"))
    return quotes
