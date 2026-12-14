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


def _decimals(q: Quote) -> int:
    return 4 if q.symbol.endswith("=X") and "JPY" not in q.symbol else 2


def title_line(now: datetime, tz: str) -> str:
    local = now.astimezone(ZoneInfo(tz))
    return f"Pasaulio akcijų rinkų suvestinė, {local:%Y-%m-%d} ({WEEKDAYS[local.weekday()]})"


def top_movers(groups: dict[str, list[Quote]], n: int = 3) -> tuple[list[Quote], list[Quote]]:
    """Didžiausi akcijų indeksų pokyčiai per dieną (be obligacijų, valiutų, žaliavų ir VIX)."""
    pool = [q for g, qs in groups.items() if g != "Obligacijos, valiutos ir žaliavos"
            for q in qs if q.change_1d_pct is not None and q.symbol != "^VIX"]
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

    for group, quotes in groups.items():
        out += [f"## {group}", "", "| Instrumentas | Kaina | Data | Per dieną | Per 5 d. |", "|---|---:|---|---:|---:|"]
        for q in quotes:
            if q.error:
                out.append(f"| {q.name} | – | – | {q.error} | |")
            else:
                out.append(f"| {q.name} | {fmt_num(q.last, _decimals(q))} | {q.last_date:%m-%d} | "
                           f"{fmt_pct(q.change_1d_pct)} | {fmt_pct(q.change_5d_pct)} |")
        out.append("")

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
                         f"<td align='right' style='color:{color(q.change_1d_pct)}'>{fmt_pct(q.change_1d_pct)}</td>"
                         f"<td align='right' style='color:{color(q.change_5d_pct)}'>{fmt_pct(q.change_5d_pct)}</td></tr>")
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
