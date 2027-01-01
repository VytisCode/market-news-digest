---
name: rinku-video
description: Kuriant ar taisant kasdienį trumpą lietuvišką rinkų apžvalgos video (reels formatas) šioje repozitorijoje.
---

# Rinkų apžvalgos video

Pirma perskaityk `video/IDEJA.md` (vizija) ir `video/PRAKTIKA.md` (kodėl taip).

## Eiga
1. Duomenys: `reports/latest.md` ir `video/data/history.json`. Kiekvieną skaičių, kurį ištars balsas, patikrink redakcijos ar oficialiame šaltinyje. Skaičius tekste turi sutapti su grafiku (atkreipk dėmesį į ateities sandorių keitimą ir skirtingas paskutines datas).
2. Pasirink VIENĄ dienos klausimą. Visa kita rodoma tik tiek, kiek padeda į jį atsakyti arba yra privaloma dienos lenta (indeksai, Europa, obligacijos, bitkoinas, datos).
3. Parašyk tekstą: 200–260 žodžių (90–120 s), trumpi sakiniai.
4. Kiekvienam sakiniui priskirk vaizdo įvykį (lentelė „sakinys → kas pajuda“). Sakinys be įvykio – perrašyti arba išmesti.
5. Sukurk `video/episodes/YYYY-MM-DD.py` (pavyzdys – naujausias): `sc_` funkcijos ir `EPISODE`. Bendri primityvai – `video/render.py`.
6. `python video/render.py FAILAS --sheet kadrai.png` ir peržiūrėk KIEKVIENĄ kadrą.
7. Push į `main`: `daily.yml` sugeneruoja video su balsu ir įkelia į puslapį `video.html`. Patikrink, kad žingsnis „Sukurti naujausią rinkų video“ tikrai pavyko (jis neturi teisės tyliai lūžti).

## Struktūra
1. 0–3 s: didžiausias dienos faktas – skaičius ir jau judantis grafikas. Jokių įžangų.
2. Įrodymas istorija: „daugiausia nuo X“ visada parodoma grafiku nuo X.
3. Kodėl: priežasčių grandinė (tik šaltinio įvardytos priežastys).
4. Ką tai reiškia: vienas mechanizmas, parodytas kaip judantis modelis (ne formulė ant kortelės).
5. Platesnis vaizdas: Europa, indeksų lenktynės nuo 100, doleris, bitkoinas.
6. Kas toliau: datos; paskutinis sakinys nebaigtas ir jungiasi su pirmuoju.

## Vaizdo taisyklės
- Kas 2–4 s atsiranda ar pasikeičia kažkas, kas neša informaciją. Puošybinio judesio nedėti.
- Palyginimas = bendra skalė (lenktynės, juostos, du grafikai vienose ašyse), ne tik galutiniai skaičiai.
- Grafikas braižomas balso tempu; dabartinė reikšmė skaičiuojasi prie linijos galo.
- Priartinimas keičia ašis (pvz., iš metų į 3 savaites), ne paveikslėlį.
- Akcentas tada, kai ištariama: anotacija, paryškinimas, kitų linijų pritemdymas.
- Vienu metu – viena mintis ir vienas dėmesio taškas.
- Subtitrai: iki dviejų eilučių, paryškinamas tariamas žodis.
- Šaltinis ir duomenų data – scenos apačioje.

## Kalba
Taisyklinga, šnekamoji lietuvių kalba; antraštės – teiginiai; jokių klausimų ar užduočių žiūrovui; nepaaiškintų terminų nepalikti.

## Patikra prieš siunčiant
- [ ] Pirmas kadras suprantamas be garso.
- [ ] Nėra ilgiau nei 4 s nieko nekeičiančio vaizdo.
- [ ] Kiekvienas „daugiausia / pirmą kartą“ parodytas istorija.
- [ ] Europa ir Europos obligacijos yra.
- [ ] Niekas nesidengia ir neišlenda; skaičiai sutampa su balsu.
- [ ] Iki 3 min.; pabaiga jungiasi su pradžia.
