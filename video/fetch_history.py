"""Istorinės uždarymo kainos video grafikams -> video/data/history.json."""
import json, sys
from pathlib import Path
import yfinance as yf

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
Path("video/data").mkdir(parents=True, exist_ok=True)
Path("video/data/history.json").write_text(json.dumps(out, separators=(",", ":")))
print({k: len(v) for k, v in out.items()})
