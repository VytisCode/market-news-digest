---
name: rinku-video
description: Kuriant ar taisant kasdienį trumpą lietuvišką rinkų apžvalgos video (reels formatas) šioje repozitorijoje.
---

# Rinkų apžvalgos video

Vizija ir reikalavimai: `video/IDEJA.md` (perskaityk prieš pradėdamas).

## Eiga
1. Duomenys: `reports/latest.md` (kainos, antraštės). Kiekvieną skaičių, kuris pateks į video, patikrink naujienų redakcijos ar oficialiame šaltinyje. Yahoo datas su ⚠ nenaudok kaip šios dienos.
2. Parašyk `video/episodes/YYYY-MM-DD.json` (pavyzdys – naujausias epizodas). Scenų tipai: title, bars, table, line, chain.
3. Patikra: `python video/render.py FAILAS --sheet kadrai.png` ir peržiūrėk, ar niekas neišlenda iš kortelių.
4. Push. Darbo eiga `video.yml` sugeneruoja MP4 su balsu; jis yra Actions paleidimo „Artifacts“ dalyje. Patikrink, kad paleidimas pavyko.

## Taisyklės
- Iki 3 min.; vienas nuoseklus pasakojimas, ne skaidrių komentarai; antraštės – teiginiai.
- Lentelėje: diena, mėnuo, nuo metų pradžios. Būtinai ir Europa, ne tik JAV.
- Priežastį nurodyk tik tada, kai ją įvardija šaltinis.
- Paskutinis sakinys nebaigtas ir jungiasi su pirmuoju (video eina ratu).
- Jokių klausimų ar užduočių žiūrovui.
