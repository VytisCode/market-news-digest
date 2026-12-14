# Kasdienė pasaulio akcijų rinkų suvestinė (be DI)

Kiekvieną darbo dieną apie 07:30 Vilniaus laiku (vasarą 08:30) GitHub Actions paleidžia Python skriptą, kuris:

1. Iš **Yahoo Finance** (per `yfinance`) paima paskutines uždarymo kainas: JAV, Europos ir Azijos indeksus, JAV 10 m. obligacijų pajamingumą, EUR/USD, USD/JPY, naftą, auksą, bitkoiną. Apskaičiuoja pokytį per dieną ir per 5 prekybos dienas.
2. Iš **RSS srautų** (Investing.com, CNBC, MarketWatch, Yahoo Finance, ECB, Fed) surenka paskutinių 36 val. antraštes su nuorodomis.
3. Įrašo suvestinę į `reports/YYYY-MM-DD.md` ir `reports/latest.md` ir išsaugo repozitorijoje.
4. Jei nustatytas el. paštas, išsiunčia ją laišku (HTML lentelė su spalvotais pokyčiais).

Naujausia suvestinė: [reports/latest.md](reports/latest.md)

## Ko šis įrankis nedaro
- **Neapibendrina ir neverčia naujienų.** Antraštės lieka originalo kalba, nes vertimui ar santraukai reikėtų DI arba mokamos vertimo API.
- **Nėra realaus laiko duomenų.** Kainos yra paskutinės prieinamos (dažniausiai vakarykščio uždarymo; Azijos rinkoms 07:30 tai gali būti jau šios dienos kaina).
- **`yfinance` nėra oficiali Yahoo API.** Ji kartais lūžta, kai Yahoo pakeičia savo svetainę. Tada lentelėse matysite „nėra duomenų“, o paleidimas nenulūš, jei veikia bent RSS. Pataisymas dažniausiai yra `pip install -U yfinance`.
- **RSS srautai gali dingti ar sustoti.** Pasenę įrašai atmetami, todėl sustojęs srautas tiesiog rodys „naujų įrašų nėra“.

## El. laiško įjungimas (nebūtina)
1. Google paskyroje įjunkite dviejų veiksnių patvirtinimą ir sukurkite **programos slaptažodį**: https://myaccount.google.com/apppasswords
2. Repozitorijoje: *Settings → Secrets and variables → Actions → New repository secret* ir sukurkite:
   - `SMTP_USER` – jūsų Gmail adresas
   - `SMTP_PASSWORD` – programos slaptažodis (16 simbolių)
   - `MAIL_TO` – kam siųsti (galima keli, atskirti kableliais)

Be šių paslapčių suvestinė vis tiek kuriama ir saugoma `reports/` kataloge.

## Paleidimas rankiniu būdu
- GitHub: *Actions → Kasdienė suvestinė → Run workflow*.
- Savo kompiuteryje:
  ```bash
  pip install -r requirements-dev.txt
  python -m pytest -q
  python -m digest.main --no-email
  ```

## Keitimas
Instrumentai, RSS srautai, naujienų senumo riba ir laiko juosta yra faile [digest/config.py](digest/config.py). Laikas keičiamas `.github/workflows/daily.yml` (`cron` nurodomas UTC laiku).

Duomenys skirti informacijai ir mokymui, ne investavimo rekomendacijoms.
