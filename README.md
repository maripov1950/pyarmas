# PyARMAS

Python dasturlarining boshqaruv oqimi grafidan (CFG) tarmoqlar (yoylar) qoplamasi uchun
minimal sondagi test yo‘llarini hosil qiluvchi vosita (ARMAS evristikasi + minimal oqim
bosqichi ARMAS-MF, minimallik sertifikati bilan).

Tegishli maqola: *PyARMAS: Python dasturlari uchun graf asosidagi optimal test yo‘llarini
generatsiya qiluvchi vosita* (qo‘lyozma).

## Tarkibi
- `src/pycov2.py` — vosita yadrosi: `build`, `armas`, `minoqim`, `sertifikat`, `analyse`.
- `experiments/` — maqoladagi tajribalar skriptlari (mutatsion tahlil, Pynguin bilan taqqoslash,
  haqiqiy kod bo‘yicha o‘lchovlar, ELLPACK taqqoslash).
- `results/` — skriptlar chiqargan JSON natijalar.
- `figures/` — maqoladagi 12 va 13 tugunli misol rasmlari.

## Ishga tushirish
```
pip install -r requirements.txt
python src/pycov2.py fayl.py        # funksiyalar bo‘yicha yo‘llar va sertifikat
```
Tajriba skriptlari `src/` papkasidagi `pycov2.py` ni import qiladi:
`PYTHONPATH=src python experiments/mutatsiya.py`.

Python 3.10+ (CPython 3.13 da sinalgan). `scipy` faqat LP orqali minimallikni
tekshirish uchun kerak; Pynguin taqqoslashi uchun `pynguin==0.48.0`.

## Litsenziya
MIT (LICENSE). `experiments/bisect_misol.py` — CPython `bisect` modulidan olingan misol
(PSF litsenziyasi); muallif tomonidan yuborishdan oldin tekshirilsin.

## Iqtibos
`CITATION.cff` ga qarang.
