"""Epizodas 2027-01-01 (apie gruodžio 31 d.). Kiekviena sc_ funkcija – viena scena."""
import math
from datetime import date

from render import (BLUE, CARD, DATA, GOLD, GREEN, GRID, INK, MONTHS, MUTE, RED, Plot, back, clamp, cut,
                    ease, lerp, num, pill, series, text, title)

# ---------- scenos ----------
def sc_hook(c):
    """Kabliukas: skaičius ir 26 metų grafikas nuo pirmo kadro."""
    d = c.d
    rows = [(int(y), v) for y, v in DATA["US10Y_EOY"]]
    text(d, 80, 220, "JAV 10 m. obligacijų pajamingumas", 40, MUTE, "SemiBold")
    upto = lerp(2007, 2026, ease(c.t / max(1.0, c.length(0) * .9)))
    pl = Plot(c.im, d, (130, 640, 990, 1270), (2000, 2026), (0, 5.8))
    pl.grid(1, 0, " %")
    for y in (2000, 2008, 2020, 2026):
        text(d, pl.X(y), 1316, str(y), 28, MUTE, anchor="ms")
    head = pl.line(rows, GOLD, upto)
    text(d, 80, 450, num(rows[-1][1]) + " %", 200, style="Bold")  # kabliukas matomas nuo pirmo kadro
    text(d, 80, 530, "2026 m. pabaiga", 38, GOLD, "SemiBold")
    if head[0] < 2025.9:  # skaitiklis keliauja kartu su linija
        pill(d, pl.X(head[0]), pl.Y(head[1]) - 60, f"{int(round(head[0]))}: {num(head[1])} %", 36, bg=INK)
    a = c.b(1)
    if a > 0:  # 5 % kartelė ir paskutinis kartas, kai ji buvo viršyta
        y = pl.Y(5)
        d.line((130, y, 130 + 860 * ease(a * 2), y), fill=RED, width=4)
        pill(d, pl.X(2001.5), y - 52, "2000–2001: virš 5 %", 34, bg=INK, grow=clamp(a * 3 - .6))
        pill(d, pl.X(2020), pl.Y(.93) - 55, "2020: 0,9 %", 34, bg=BLUE, grow=clamp(a * 3 - 1.4))


def sc_oil(c):
    d = c.d
    pts = series("BRENT")
    end = pts[-1][0]
    title(d, "Naftą išjudino žinia apie Iraną", c.t)
    zoom = ease(c.b(1) * 1.6)
    x0 = lerp(pts[0][0], end - 24, zoom)
    pl = Plot(c.im, d, (140, 500, 930, 1180), (x0, end + .5),
              (lerp(50, 75, zoom), lerp(145, 105, zoom)))
    pl.grid(20 if zoom < .5 else 10, 0, " $")
    if zoom < .5:
        pl.months()
    else:
        for k in (21, 14, 7, 0):
            g = date.fromordinal(end - k)
            text(d, pl.X(end - k), 1224, f"gruod. {g.day}", 28, MUTE, anchor="ms")
    head = pl.line(pts, GOLD, lerp(pts[0][0], end + .5, ease(c.t / (c.length(0) * .95))))
    text(d, 80, 460, f"„Brent“ {num(head[1], 0)} $ už barelį", 44, GOLD, "SemiBold")
    a = clamp(c.b(1) * 2 - .7)
    if a > 0:  # tas pats (kovo) sandoris: 84,32 $ -> dabartinė kaina
        ax, ay, bx, by = pl.X(end - 1), pl.Y(84.32), pl.X(end), pl.Y(pts[-1][1])
        for k in range(0, int(10 * a), 2):
            d.line((lerp(ax, bx, k / 10), lerp(ay, by, k / 10), lerp(ax, bx, (k + 1) / 10),
                    lerp(ay, by, (k + 1) / 10)), fill=RED, width=9)
        d.ellipse((ax - 11, ay - 11, ax + 11, ay + 11), fill=RED)
        pill(d, pl.X(end) - 180, pl.Y(pts[-1][1]) - 110, "kovo sandoris: 84 → 90 $, +7 %", 36, bg=RED, grow=a)
    # grandinė, kuria „teka“ priežastis
    a = c.b(2)
    for k, name in enumerate(("Nafta", "Infliacija", "Palūkanos", "Obligacijos")):
        x, g = 150 + k * 260, clamp(a * 5 - k)
        if k and g > 0:
            d.line((x - 260 + 105, 1340, lerp(x - 155, x - 105, ease(g)), 1340), fill=MUTE, width=5)
            dot = x - 155 + 50 * ((c.t * 1.6) % 1)
            d.ellipse((dot - 7, 1333, dot + 7, 1347), fill=GOLD)
        pill(d, x, 1340, name, 31, bg=GOLD if g >= 1 else INK, grow=g)
        if g > .8:
            text(d, x, 1415, ("↑", "↑", "↑", "↓")[k], 60, RED, "Bold", "ms")


def sc_seesaw(c):
    d = c.d
    title(d, "Palūkanos kyla, obligacijų kainos leidžiasi", c.t)
    p = back(c.b(1) * 1.4) if c.b(1) > 0 else 0
    wob = math.sin(c.t * 3) * .012
    ang = -0.24 * p + wob
    cx, cy, arm = 540, 860, 390
    dx, dy = math.cos(ang) * arm, math.sin(ang) * arm
    d.polygon([(cx, cy + 8), (cx - 80, cy + 150), (cx + 80, cy + 150)], fill=CARD)
    d.line((cx - dx, cy - dy, cx + dx, cy + dy), fill=INK, width=18)
    # kairėje kaina (leidžiasi), dešinėje pajamingumas (kyla)
    for sx, name, val, col in ((-1, "Kaina", f"{num(-1.2 * clamp(c.b(1) * 1.4), 1)} %", RED),
                               (1, "Pajamingumas", f"{num(5.06 + .14 * ease(c.b(1) * 1.4), 2)} %", GOLD)):
        x, y = cx + sx * dx, cy + sx * dy
        d.rounded_rectangle((x - 150, y - 230, x + 150, y - 22), 30, fill=CARD, outline=col, width=5)
        text(d, x, y - 165, name, 36, MUTE, "SemiBold", "ms")
        text(d, x, y - 65, val, 72, col, "Bold", "ms")
    a = c.b(2)
    if a > 0:
        text(d, 540, 1160, "Trukmė × pajamingumo pokytis", 38, MUTE, "SemiBold", "ms")
        for k, (s, col) in enumerate((("8 m.", INK), ("×", MUTE), ("0,15", GOLD), ("≈", MUTE), ("−1,2 %", RED))):
            g = clamp(a * 7 - k)
            if g > 0:
                text(d, (170, 340, 500, 690, 870)[k], 1290, s, 80 * back(g) + 1, col, "Bold", "ms")


def sc_bonds(c):
    d = c.d
    us, eu = series("TNX"), series("EU10Y")
    title(d, "Europos skolinimosi kaina kilo lėčiau", c.t)
    pl = Plot(c.im, d, (140, 560, 930, 1200), (us[0][0], us[-1][0]), (2.5, 5.6))
    pl.grid(1, 0, " %")
    pl.months()
    upto = lerp(us[0][0], us[-1][0], ease((c.t - .2) / (c.length(0) + c.length(1) * .6)))
    gap = clamp(c.b(2) * 2)
    if gap > 0:  # skirtumo juosta
        x = lerp(us[0][0], us[-1][0], ease(gap))
        top = [(pl.X(a), pl.Y(b)) for a, b in cut(us, x)]
        bot = [(pl.X(a), pl.Y(b)) for a, b in cut(eu, x)]
        if len(top) > 1 and len(bot) > 1:
            d.polygon(top + bot[::-1], fill="#4d3a24")
            pl.grid(1, 0, " %")
    for pts, col, name, y in ((us, GOLD, "JAV", 430), (eu, BLUE, "Euro zona (AAA)", 490)):
        head = pl.line(pts, col, upto)
        d.ellipse((80, y - 22, 102, y), fill=col)
        text(d, 120, y, name, 38, col, "SemiBold")
        text(d, 1000, y + 4, num(head[1], 2) + " %", 54, col, "Bold", "rs")
    if gap > 0:
        diff = us[-1][1] - eu[-1][1]
        pill(d, pl.X(us[-1][0]) - 170, (pl.Y(us[-1][1]) + pl.Y(eu[-1][1])) / 2,
             f"skirtumas {num(diff * ease(gap), 2)} p. p.", 38, grow=gap)
    a = c.b(3)
    if a > 0:  # ECB laiptai
        text(d, 80, 1330, "ECB indėlių palūkanos", 34, MUTE, "SemiBold")
        for k, v in enumerate((2.00, 2.25, 2.50, 2.75)):
            g = back(a * 4.5 - k)
            if g > 0:
                x, h = 90 + k * 235, (60 + k * 30) * g
                d.rounded_rectangle((x, 1480 - h, x + 200, 1480), 12, fill=BLUE if k == 3 else GRID)
                text(d, x + 100, 1480 - h - 14, num(v, 2) + " %", 40, INK, "Bold", "ms")


RACE = (("SPX", "S&P 500", GOLD), ("STOXX", "STOXX 600", BLUE), ("VILNIUS", "Vilnius", GREEN),
        ("N225", "Nikkei", RED))
REPORTED = {"SPX": 6.1, "STOXX": 11.9, "VILNIUS": 14.1, "N225": 21.3}


def sc_race(c):
    d = c.d
    title(d, "100 eurų kelionė per 2026 metus", c.t)
    lines = {}
    for key, *_ in RACE:
        pts = series(key)
        lines[key] = [(a, b / pts[0][1] * 100) for a, b in pts]
    start, end = date(2025, 12, 31).toordinal(), date(2026, 12, 31).toordinal()
    total = c.length(0) + c.length(1) + c.length(2) * .5
    upto = lerp(start + 5, end, clamp(c.t / total))
    seen = [v for pts in lines.values() for a, v in pts if a <= upto]
    lo, hi = min(seen + [96]) - 2, max(seen + [106]) + 3
    pl = Plot(c.im, d, (130, 560, 860, 1300), (start, upto + 2), (lo, hi))
    pl.grid(10 if hi - lo > 25 else 5)
    text(d, 80, 480, date.fromordinal(int(upto)).strftime("2026 m. ") + MONTHS[date.fromordinal(int(upto)).month - 1],
         54, GOLD, "Bold")
    y100 = pl.Y(100)
    d.line((130, y100, 860, y100), fill=MUTE, width=3)
    focus = {1: ("SPX", "STOXX"), 2: ("VILNIUS",)}.get(c.i)
    heads = []
    for key, name, col in RACE:
        dim = focus and key not in focus
        head = pl.line(lines[key], GRID if dim else col, upto, 6 if dim else 9)
        heads.append([pl.Y(head[1]), name, col if not dim else MUTE, head[1]])
    heads.sort()
    for k in range(1, len(heads)):
        heads[k][0] = max(heads[k][0], heads[k - 1][0] + 82)
    for y, name, col, v in heads:
        text(d, 885, y - 4, name, 28, col, "SemiBold")
        text(d, 885, y + 36, num(v, 0) + " €", 40, col, "Bold")
    if c.i == 1:
        pill(d, 300, 1420, f"STOXX +{num(REPORTED['STOXX'])} %", 40, bg=BLUE, grow=c.b(1) * 3)
        pill(d, 760, 1420, f"S&P +{num(REPORTED['SPX'])} %", 40, grow=c.b(1) * 3 - .8)
    if c.i == 2:
        pill(d, 540, 1420, f"Vilnius +{num(REPORTED['VILNIUS'])} % (iki 12-30)", 40, bg=GREEN, grow=c.b(2) * 3)


def sc_months(c):
    d = c.d
    title(d, "S&P 500 pigo keturis mėnesius iš eilės", c.t)
    m = DATA["SPX_M"]
    rets = [(int(b[0][5:7]), (b[1] / a[1] - 1) * 100) for a, b in zip(m, m[1:]) if b[0].startswith("2026")]
    zero, scale = 860, 300 / max(abs(v) for _, v in rets)
    d.line((70, zero, 1010, zero), fill=MUTE, width=3)
    lit = int(clamp(c.b(1) * 1.5) * 4.99)  # kiek raudonų mėnesių jau suskaičiuota
    for k, (month, v) in enumerate(rets):
        g = back(c.t * 5 - k * .8)
        if g <= 0:
            continue
        x, h = 80 + k * 78, v * scale * g
        streak = k - 8  # rugsėjis–gruodis
        col = GREEN if v > 0 else RED
        if c.i == 1 and streak < 0:
            col = GRID
        d.rounded_rectangle((x, min(zero, zero - h), x + 58, max(zero, zero - h) + 1), 6, fill=col)
        text(d, x + 29, zero + (46 if v > 0 else -22), "Sau Vas Kov Bal Geg Bir Lie Rgp Rgs Spa Lap Grd".split()[month - 1], 26, MUTE, anchor="ms")
        if c.i == 1 and 0 <= streak < lit:
            pill(d, x + 29, zero - h + 60, str(streak + 1), 34, bg=INK)
            text(d, x + 29, zero - h + 130, num(v), 26, RED, "Bold", "ms")
    text(d, 80, 460, "Mėnesio pokytis, %, 2026 m.", 36, MUTE, "SemiBold")
    pill(d, 540, 1360, "ilgiausia tokia serija nuo 2011 m.", 42, grow=c.b(1) * 2.5 - 1.4)


def sc_dollar(c):
    d = c.d
    title(d, "Doleris turėjo geriausius metus nuo 2015-ųjų", c.t)
    y = {r[0][:4]: r[1] for r in DATA["DXY_M"]}
    rets = [(int(k), (y[k] / y[str(int(k) - 1)] - 1) * 100) for k in sorted(y) if str(int(k) - 1) in y]
    text(d, 80, 500, "Dolerio indekso metinis pokytis", 36, MUTE, "SemiBold")
    zero = 900
    d.line((70, zero, 1010, zero), fill=MUTE, width=3)
    for k, (year, v) in enumerate(rets):
        g = back(c.t * 6 - k * .7)
        if g <= 0:
            continue
        x, h = 78 + k * 78, v * 30 * g
        col = GOLD if year in (2015, 2026) else GREEN if v > 0 else RED
        d.rounded_rectangle((x, min(zero, zero - h), x + 58, max(zero, zero - h) + 1), 6, fill=col)
        text(d, x + 29, zero + (46 if v > 0 else -20), "’" + str(year)[2:], 26, MUTE, anchor="ms")
        if year in (2015, 2026) and g > .9:
            text(d, x + 29, zero - h - 20, num(v, 1, True), 34, GOLD, "Bold", "ms")
    a = c.b(1)
    if a > 0:  # ką tai reiškia eurais
        v = lerp(1.1747, 1.0597, ease(a * 1.5))
        d.rounded_rectangle((80, 1215, 1000, 1500), 30, fill=CARD)
        text(d, 540, 1285, "1 euras =", 38, MUTE, "SemiBold", "ms")
        text(d, 540, 1400, num(v, 2) + " $", 110, GOLD, "Bold", "ms")
        pill(d, 540, 1460, "JAV turtas eurais brangsta", 34, bg=GREEN, grow=a * 2.5 - 1)


def sc_btc(c):
    d = c.d
    pts = series("BTC")
    title(d, "Bitkoinas prarado daugiau nei keturis dešimtadalius", c.t)
    pl = Plot(c.im, d, (170, 600, 950, 1260), (pts[0][0], pts[-1][0]), (40000, 100000))
    pl.grid(20000)
    pl.months()
    head = pl.line(pts, RED, lerp(pts[0][0], pts[-1][0], ease(c.t / (c.length(0) * .95))))
    text(d, 80, 520, num(head[1], 0) + " $", 90, style="Bold")
    pill(d, 860, 500, num((head[1] / pts[0][1] - 1) * 100, 0, True) + " %", 60, bg=RED, grow=c.t * 2)


def sc_dates(c):
    d = c.d
    title(d, "Toliau lems trys datos", c.t)
    items = (("Sausio 6 d.", "euro zonos infliacija"), ("Sausio 26–27 d.", "FED sprendimas"),
             ("Vasario 4 d.", "ECB sprendimas"))
    p = clamp(c.t / max(1, c.length(0)))
    d.line((150, 520, 150, 520 + 700 * ease(p)), fill=GRID, width=10)
    for k, (when, what) in enumerate(items):
        g = clamp(p * 3.4 - k)
        if g <= 0:
            continue
        y, r = 560 + k * 300, 24 + 4 * math.sin(c.t * 4 + k)
        d.ellipse((150 - r, y - r, 150 + r, y + r), fill=GOLD)
        x = 230 + (1 - back(g)) * 400
        text(d, x, y - 4, when, 58, GOLD, "Bold")
        text(d, x, y + 66, what, 46)
    if c.i == 1:
        text(d, 540, 1420, "?", 150 * back(c.b(1) * 2) + 1, GOLD, "Bold", "ms")


EPISODE = {"date": "2027-01-01", "scenes": [
    {"draw": sc_hook, "note": 'Metų pabaigos reikšmės. Šaltiniai: FRED, CNBC',
     "say": ['JAV skolinimosi kaina metus baigė aukščiausiai nuo 2000-ųjų.', 'Paskutinį kartą metų gale ji viršijo 5 procentus amžiaus pradžioje, o 2020-aisiais nesiekė nė vieno.']},
    {"draw": sc_oil, "note": 'Šaltiniai: CNBC, „The National“',
     "say": ['Paskutinį šuolį davė nafta, kuri per metus smarkiai pabrango.', ['„New York Times“ pranešimas apie galimus smūgius Iranui ją per dieną pakėlė apie 7 procentus.', 'Niujork Taims pranešimas apie galimus smūgius Iranui ją per dieną pakėlė apie 7 procentus.'], 'Brangi nafta didina infliacijos riziką, ši kelia palūkanas, o tada pinga obligacijos.']},
    {"draw": sc_seesaw, "note": 'Pavyzdys: obligacija, kurios trukmė 8 metai',
     "say": ['Obligacija veikia kaip sūpynės.', 'Per vieną dieną pajamingumas šoktelėjo iki 5,2 procento, ir kaina leidosi žemyn.', 'Kai trukmė aštuoneri metai, toks šuolis atima apie 1,2 procento vertės.']},
    {"draw": sc_bonds, "note": 'Šaltiniai: ECB (iki 12-29), rinkos uždarymo duomenys',
     "say": ['Europoje vaizdas ramesnis.', 'Euro zonos saugiausių valstybių dešimties metų pajamingumas siekia apie 3,3 procento.', 'Atotrūkis nuo JAV yra beveik du procentiniai punktai.', 'Europos centrinis bankas 2026-aisiais palūkanas kėlė tris kartus.']},
    {"draw": sc_race, "note": 'Vietos valiuta, be dividendų. Šaltiniai: Reuters, AP, biržų duomenys',
     "say": ['Jei metų pradžioje į kiekvieną indeksą būtum įdėjęs po 100 eurų, keliai būtų išsiskyrę.', 'Europa antrus metus iš eilės aplenkė JAV, nes pinigai traukėsi iš brangių technologijų bendrovių.', 'O Vilniaus birža augo dar sparčiau už Europą.']},
    {"draw": sc_months, "note": 'Šaltinis: AP',
     "say": ['JAV akcijoms ruduo buvo sunkus.', 'Rugsėjį, spalį, lapkritį ir gruodį S&P 500 baigė žemiau, nei pradėjo.']},
    {"draw": sc_dollar, "note": 'Šaltinis: „The National“',
     "say": ['Tuo metu doleris stiprėjo kaip retai kada.', 'Europos investuotojui tai padidino amerikietiško turto vertę eurais.']},
    {"draw": sc_btc, "note": 'Dienos uždarymo kainos, JAV doleriais',
     "say": ['Bitkoinas, priešingai, per metus atpigo maždaug 44 procentais ir svyruoja ties 49 tūkstančiais dolerių.']},
    {"draw": sc_dates, "note": '',
     "say": ['Dabar rinkos lauks infliacijos duomenų ir dviejų centrinių bankų sprendimų.', 'Iki tol visų akys kryps į vieną skaičių, nes…']},
]}
