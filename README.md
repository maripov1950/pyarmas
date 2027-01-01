# PyARMAS

Python dasturlarining boshqaruv oqimi grafidan (CFG) tarmoqlar (yoylar) qoplamasi uchun
minimal sondagi test yo‘llarini hosil qiluvchi vosita (ARMAS evristikasi + minimal oqim
bosqichi ARMAS-MF, minimallik sertifikati bilan).

Tegishli maqola: *PyARMAS: Python dasturlari uchun graf asosidagi optimal test yo‘llarini
generatsiya qiluvchi vosita* (qo‘lyozma).

## Tarkibi
- `src/pycov2.py` — vosita yadrosi: `build`, `armas`, `minoqim`, `sertifikat`, `analyse`.
- `experiments/` — maqoladagi tajribalar skriptlari:
  - `bisect_misol.py` — siklli misol (CPython `bisect_right`); `namuna.py` uni tahlil qiladi
    (graf SVG, minimal yo‘llar, jipslashtirilgan matritsa, test qolipi); `matritsa.py` — bitta funksiya uchun
    jipslashtirilgan matritsa va graf rasmi;
  - `cov_etalon.py` — tarmoqlanish qatorlarini `coverage.py` statik tahlili bilan solishtirish (6.1);
  - `dinamik.py` — bajarilish izlari (`sys.settrace`) bilan grafni tekshirish (6.1);
  - `ochiq.py`, `tekshir_mf.py` — ochiq loyihalarda ARMAS / ARMAS-MF va LP bilan mustaqil tekshiruv (6.2);
  - `mutatsiya.py`, `pyn_cmp.py` — mutatsion tahlil va Pynguin bilan taqqoslash (6.3);
  - `real_olchov.py`, `armas_ell.py`, `k_olchov.py` — jipslashtirilgan matritsa va ELLPACK o‘lchovlari.
- `results/` — skriptlar chiqargan JSON natijalar.
- `figures/` — maqoladagi 12 va 13 tugunli misol rasmlari.

## Ishga tushirish
```
pip install -r requirements.txt
python src/pycov2.py fayl.py        # funksiyalar bo‘yicha yo‘llar va sertifikat
```
Tajriba skriptlari `src/` papkasidagi `pycov2.py` ni import qiladi:
`PYTHONPATH=src:experiments python experiments/mutatsiya.py`.
Misollar: `cd experiments && PYTHONPATH=../src:. python namuna.py`, `python dinamik.py`,
`python cov_etalon.py <papka>`, `python ochiq.py <papka>`.

Python 3.10+ (CPython 3.13 da sinalgan). `scipy` faqat LP orqali minimallikni
tekshirish uchun, `coverage` esa `cov_etalon.py` uchun kerak; Pynguin taqqoslashi uchun `pynguin==0.48.0`.

## Litsenziya
MIT (LICENSE). `experiments/bisect_misol.py` — CPython `bisect` modulidan olingan misol
(PSF litsenziyasi); muallif tomonidan yuborishdan oldin tekshirilsin.

## Iqtibos
`CITATION.cff` ga qarang.
