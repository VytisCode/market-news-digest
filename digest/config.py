"""Ką renkame. Keiskite šį failą, kad pridėtumėte ar pašalintumėte instrumentus ir RSS šaltinius."""

# (Yahoo Finance simbolis, lietuviškas pavadinimas)
INSTRUMENTS: dict[str, list[tuple[str, str]]] = {
    "JAV": [
        ("^GSPC", "S&P 500"),
        ("^SPXEW", "S&P 500 Equal Weight"),
        ("^DJI", "Dow Jones"),
        ("^IXIC", "Nasdaq Composite"),
        ("^RUT", "Russell 2000"),
        ("^VIX", "VIX (nepastovumo indeksas)"),
    ],
    "Europa": [
        ("^STOXX", "STOXX Europe 600"),
        ("^GDAXI", "DAX (Vokietija)"),
        ("^FCHI", "CAC 40 (Prancūzija)"),
        ("^FTSE", "FTSE 100 (JK)"),
    ],
    "Azija ir Ramusis vandenynas": [
        ("^N225", "Nikkei 225 (Japonija)"),
        ("^HSI", "Hang Seng (Honkongas)"),
        ("000001.SS", "Shanghai Composite (Kinija)"),
        ("^KS11", "Kospi (P. Korėja)"),
        ("^AXJO", "S&P/ASX 200 (Australija)"),
    ],
    "Obligacijos, valiutos ir žaliavos": [
        ("^TNX", "JAV 10 m. obligacijų pajamingumas, %"),
        ("EURUSD=X", "EUR/USD"),
        ("JPY=X", "USD/JPY"),
        ("BZ=F", "Brent nafta, USD"),
        ("CL=F", "WTI nafta, USD"),
        ("GC=F", "Auksas, USD"),
        ("BTC-USD", "Bitcoin, USD"),
    ],
}

# (pavadinimas, RSS adresas). Senesni nei MAX_NEWS_AGE_HOURS įrašai atmetami.
FEEDS: list[tuple[str, str]] = [
    ("Investing.com – akcijų rinkos", "https://www.investing.com/rss/news_25.rss"),
    ("Investing.com – ekonomika", "https://www.investing.com/rss/news_14.rss"),
    ("CNBC – rinkos", "https://search.cnbc.com/rs/search/combinedcms/view.xml?partnerId=wrss01&id=20910258"),
    ("MarketWatch – svarbiausios", "https://feeds.content.dowjones.io/public/rss/mw_topstories"),
    ("ECB pranešimai", "https://www.ecb.europa.eu/rss/press.html"),
    ("Fed pranešimai", "https://www.federalreserve.gov/feeds/press_all.xml"),
]

MAX_NEWS_AGE_HOURS = 36
MAX_ITEMS_PER_FEED = 8
TIMEZONE = "Europe/Vilnius"

# Palyginimo grafikai dashboard'e: (pavadinimas, [simboliai]). Abu indeksuojami į 100 laikotarpio pradžioje.
COMPARISONS: list[tuple[str, list[str]]] = [
    ("S&P 500: lygiavertis vs kapitalizacija", ["^SPXEW", "^GSPC"]),
]
