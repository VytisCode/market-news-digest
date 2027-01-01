# Kasdienis rinkų video: idėja ir reikalavimai

## Tikslas
Kasdien per iki 3 minutes suprasti, kas vyko rinkose vakar ir pastaruoju metu, ir išmokti ką nors naujo. Pakeičia tekstinius brifingus, kurie buvo neįdomūs ir padriki.

## Turinys
- Pagrindiniai akcijų ir obligacijų indeksai, bitkoinas, nafta, EUR/USD: diena, mėnuo, nuo metų pradžios.
- Europa, ECB ir Europos obligacijos šalia JAV ir FED.
- Istorinis kontekstas ir ką tai reiškia skolininkams, įmonėms, investuotojams.
- Vienas trumpas paaiškinimas (trukmė, YTM, VIX ir pan.).
- DI ir IT naujienos, įmonių tarpusavio ryšiai, politika, kai aktualu, įdomūs faktai.
- Vienas sakinys apie Baltijos rinką.
- Artimiausi įvykiai su tiksliomis datomis.
- Įvardijamos redakcijos ir ataskaitos; kainų tiekėjų minėti nebūtina.

## Forma
- Vertikalus 1080×1920; tamsus šiltas fonas, aukso akcentas, šriftas Inter; dalykiška, ne šventinė.
- Nuoseklus pasakojimas kaip rašinėlis; taisyklinga, natūrali lietuvių kalba.
- Linijiniai grafikai, lentelės, schemos; sklandi animacija.
- Nemokamas sintetinis balsas ir subtitrai.
- Be mokamų įrankių.

## Kaip veikia
1. `daily.yml` renka kainas ir naujienas (jau veikė anksčiau).
2. Claude parašo dienos epizodą `video/episodes/DATA.py`.
3. `video.yml` sugeneruoja MP4 su balsu (edge-tts, balsas lt-LT-LeonasNeural).

edge-tts yra neoficiali prieiga prie Microsoft Edge skaitymo balsų: nemokama, bet gali nustoti veikti.

## Kiti žingsniai
- Suplanuota Claude užduotis, kuri kasdien parašytų epizodą.
- Garso efektai ir tikri vaizdai (nemokami šaltiniai) – tik jei neblaško.
- Duomenys šeštadienio epizodui (`daily.yml` šiuo metu veikia pirmadienį–penktadienį).
- Archyvas YouTube.
