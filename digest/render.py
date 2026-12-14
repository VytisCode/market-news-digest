"""Suvestinės atvaizdavimas Markdown ir HTML formatu."""
from __future__ import annotations

import html
from datetime import datetime
from zoneinfo import ZoneInfo

from .news import FeedResult
from .prices import Quote

WEEKDAYS = ["pirmadienis", "antradienis", "trečiadienis", "ketvirtadienis",
            "penktadienis", "šeštadienis", "sekmadienis"]


def fmt_num(value: float | None, decimals: int = 2) -> str:
    """1234.5 -> '1 234,50' (lietuviškas formatas)."""
    if value is None:
        return "–"
    s = f"{value:,.{decimals}f}"
    return s.replace(",", " ").replace(".", ",")


def fmt_pct(value: float | None) -> str:
    if value is None:
        return "–"
    sign = "+" if value > 0 else ("−" if value < 0 else "")
    return f"{sign}{fmt_num(abs(value))} %"


YIELD_SYMBOLS = {"^TNX", "^FVX", "^TYX", "^IRX"}


def fmt_change(q: Quote, period: str) -> str:
    """Pajamingumams rodomas pokytis procentiniais punktais, kitiems instrumentams – procentais."""
    if q.symbol in YIELD_SYMBOLS:
        v = q.change_1d_abs if period == "1d" else q.change_5d_abs
        if v is None:
            return "–"
        sign = "+" if v > 0 else ("−" if v < 0 else "")
        return f"{sign}{fmt_num(abs(v))} p. p."
    return fmt_pct(q.change_1d_pct if period == "1d" else q.change_5d_pct)


def newest_date(groups: dict[str, list[Quote]]):
    return max((q.last_date for qs in groups.values() for q in qs if q.last_date), default=None)


def _decimals(q: Quote) -> int:
    return 4 if q.symbol.endswith("=X") and "JPY" not in q.symbol else 2


def title_line(now: datetime, tz: str) -> str:
    local = now.astimezone(ZoneInfo(tz))
    return f"Pasaulio akcijų rinkų suvestinė, {local:%Y-%m-%d} ({WEEKDAYS[local.weekday()]})"


def top_movers(groups: dict[str, list[Quote]], n: int = 3) -> tuple[list[Quote], list[Quote]]:
    """Didžiausi akcijų indeksų pokyčiai per dieną (be obligacijų, valiutų, žaliavų ir VIX)."""
    # Tik šviežios kainos: pasenusi kaina su vakarykščiu pokyčiu klaidintų.
    newest = newest_date(groups)
    pool = [q for g, qs in groups.items() if g != "Obligacijos, valiutos ir žaliavos"
            for q in qs if q.change_1d_pct is not None and q.symbol != "^VIX" and q.last_date == newest]
    ranked = sorted(pool, key=lambda q: q.change_1d_pct)
    losers = [q for q in ranked[:n] if q.change_1d_pct < 0]
    gainers = [q for q in reversed(ranked[-n:]) if q.change_1d_pct > 0]
    return gainers, losers


def render_markdown(now: datetime, tz: str, groups: dict[str, list[Quote]], feeds: list[FeedResult]) -> str:
    local = now.astimezone(ZoneInfo(tz))
    out = [f"# {title_line(now, tz)}", "",
           f"*Sugeneruota {local:%Y-%m-%d %H:%M} ({tz}). Kainos yra paskutinės prieinamos dienos "
           "uždarymo arba naujausios Yahoo Finance kainos, ne realaus laiko kotiruotės. "
           "Antraštės pateikiamos originalo kalba, be vertimo ir be apibendrinimo.*", ""]

    gainers, losers = top_movers(groups)
    if gainers or losers:
        out += ["## Trumpai", ""]
        if gainers:
            out.append("- Daugiausia pakilo: " + ", ".join(f"{q.name} {fmt_pct(q.change_1d_pct)}" for q in gainers))
        if losers:
            out.append("- Daugiausia nukrito: " + ", ".join(f"{q.name} {fmt_pct(q.change_1d_pct)}" for q in losers))
        out.append("")

    newest = newest_date(groups)
    for group, quotes in groups.items():
        out += [f"## {group}", "", "| Instrumentas | Kaina | Data | Per dieną | Per 5 d. |", "|---|---:|---|---:|---:|"]
        for q in quotes:
            if q.error:
                out.append(f"| {q.name} | – | – | {q.error} | |")
            else:
                stale = " ⚠" if newest and q.last_date < newest else ""
                out.append(f"| {q.name} | {fmt_num(q.last, _decimals(q))} | {q.last_date:%m-%d}{stale} | "
                           f"{fmt_change(q, '1d')} | {fmt_change(q, '5d')} |")
        out.append("")

    if any(q.last_date and newest and q.last_date < newest for qs in groups.values() for q in qs):
        out += ["*⚠ – kaina ne iš naujausios dienos (rinka buvo uždaryta arba Yahoo dar neturi duomenų). "
                "Jos pokytis yra tos senesnės dienos ir į „Trumpai“ neįtraukiamas.*", ""]

    out += ["## Antraštės", ""]
    for f in feeds:
        out.append(f"### {f.name}")
        if f.error:
            out += [f"*Šaltinis nepasiekiamas: {f.error}.*", ""]
            continue
        if not f.items:
            out += [f"*Naujų įrašų nėra (atmesta senų: {f.stale}).*", ""]
            continue
        for h in f.items:
            t = h.published.astimezone(ZoneInfo(tz)).strftime("%m-%d %H:%M") if h.published else ""
            out.append(f"- [{h.title}]({h.link}) <sub>{t}</sub>")
        out.append("")

    out += ["---", "Kainų šaltinis: Yahoo Finance (per yfinance). Antraščių šaltiniai: išvardyti RSS srautai. "
            "Duomenys gali vėluoti arba būti netikslūs; prieš priimdami sprendimus, patikrinkite oficialiuose šaltiniuose.", ""]
    return "\n".join(out)


def render_html(now: datetime, tz: str, groups: dict[str, list[Quote]], feeds: list[FeedResult]) -> str:
    e = html.escape
    parts = [f"<h2>{e(title_line(now, tz))}</h2>",
             "<p style='color:#666;font-size:12px'>Kainos nėra realaus laiko. Antraštės originalo kalba.</p>"]

    def color(v):
        return "#0a7d32" if v and v > 0 else ("#b3261e" if v and v < 0 else "#333")

    for group, quotes in groups.items():
        parts.append(f"<h3>{e(group)}</h3><table cellpadding='4' style='border-collapse:collapse;font-size:14px'>"
                     "<tr style='background:#f2f2f2'><th align='left'>Instrumentas</th><th align='right'>Kaina</th>"
                     "<th align='right'>Per dieną</th><th align='right'>Per 5 d.</th></tr>")
        for q in quotes:
            if q.error:
                parts.append(f"<tr><td>{e(q.name)}</td><td colspan='3' style='color:#999'>{e(q.error)}</td></tr>")
                continue
            parts.append(f"<tr><td>{e(q.name)}</td><td align='right'>{fmt_num(q.last, _decimals(q))}</td>"
                         f"<td align='right' style='color:{color(q.change_1d_pct)}'>{fmt_change(q, '1d')}</td>"
                         f"<td align='right' style='color:{color(q.change_5d_pct)}'>{fmt_change(q, '5d')}</td></tr>")
        parts.append("</table>")

    parts.append("<h3>Antraštės</h3>")
    for f in feeds:
        if f.error or not f.items:
            continue
        parts.append(f"<p><b>{e(f.name)}</b></p><ul>")
        parts += [f"<li><a href='{e(h.link)}'>{e(h.title)}</a></li>" for h in f.items]
        parts.append("</ul>")
    parts.append("<p style='color:#666;font-size:12px'>Kainos: Yahoo Finance. Antraštės: RSS srautai.</p>")
    return "<html><body style='font-family:Arial,sans-serif'>" + "".join(parts) + "</body></html>"
