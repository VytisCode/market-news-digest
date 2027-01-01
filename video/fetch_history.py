"""Istorinės uždarymo kainos video grafikams -> video/data/history.json."""
import json, sys
from pathlib import Path
import yfinance as yf
import csv, io, urllib.request

DAILY = {"SPX": "^GSPC", "IXIC": "^IXIC", "STOXX": "^STOXX", "N225": "^N225", "VILNIUS": "^OMXVGI",
         "BRENT": "BZ=F", "EURUSD": "EURUSD=X", "BTC": "BTC-USD", "TNX": "^TNX"}
MONTHLY = {"DXY_M": "DX-Y.NYB", "SPX_M": "^GSPC"}


def grab(symbol, **kw):
    try:
        close = yf.Ticker(symbol).history(auto_adjust=False, **kw)["Close"].dropna()
        return [[d.date().isoformat(), round(float(v), 4)] for d, v in close.items()]
    except Exception as e:  # viena nepavykusi eilutė neturi sustabdyti kitų
        print(symbol, e, file=sys.stderr)
        return []


out = {k: grab(s, start="2025-12-20") for k, s in DAILY.items()}
out |= {k: grab(s, start="2014-12-01", interval="1mo") for k, s in MONTHLY.items()}
# 10 m. euro zonos AAA vyriausybių obligacijų pajamingumas (ECB pajamingumų kreivė)
try:
    url = ("https://data-api.ecb.europa.eu/service/data/YC/B.U2.EUR.4F.G_N_A.SV_C_YM.SR_10Y"
           "?format=csvdata&startPeriod=2025-12-20")
    rows = csv.DictReader(io.StringIO(urllib.request.urlopen(url, timeout=60).read().decode()))
    out["EU10Y"] = [[r["TIME_PERIOD"], round(float(r["OBS_VALUE"]), 4)] for r in rows]
except Exception as e:
    print("EU10Y", e, file=sys.stderr)
    out["EU10Y"] = []
# JAV 10 m. metų pabaigos reikšmės 2000–2025 (FRED DGS10); 2026 m. – 2026-12-31 uždarymas
out["US10Y_EOY"] = [[str(2000 + i), v] for i, v in enumerate(
    [5.12, 5.07, 3.83, 4.27, 4.24, 4.39, 4.71, 4.04, 2.25, 3.85, 3.30, 1.89, 1.78, 3.04, 2.17, 2.27, 2.45,
     2.40, 2.69, 1.92, 0.93, 1.52, 3.88, 3.88, 4.58, 4.18])] + [["2026", 5.20]]
Path("video/data").mkdir(parents=True, exist_ok=True)
Path("video/data/history.json").write_text(json.dumps(out, separators=(",", ":")))
print({k: len(v) for k, v in out.items()})
