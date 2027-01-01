"""matritsa.py: jipslashtirilgan qo'shnilik matritsasi va graf rasmi (SVG).
Faqat standart kutubxona. pycov2.py bilan bir papkada turishi kerak.
Ishga tushirish: IDLE da oching, FAYL va FUNKSIYA ni o'zgartiring, F5 bosing."""
FAYL = 'bisect_misol.py'
FUNKSIYA = 'bisect_right'

from pycov2 import analyse

def jips_matritsa(r):
    """a[i] = i-tugunning chiquvchi yoylari (o'sish tartibida). Faqat mavjud yoylar saqlanadi."""
    a = {i: [] for i in range(1, r['N'] + 1)}
    for u, v in r['E']:
        a[u].append(v)
    return {i: sorted(a[i]) for i in a}

def graf_svg(a, tag=None, fayl='graf.svg', yollar=None):
    """Grafni jipslashtirilgan matritsa a dan chizadi (tugunlar chapdan o'ngga, qatlam bo'yicha).
    tag: {(u, v): 'T' yoki 'F'} bo'lsa, shart yoylari belgilanadi.
    yollar: minimal yo'llar to'plami bo'lsa, rasm tagiga yozib qo'yiladi."""
    N = len(a)
    lvl = {1: 0}
    for u in range(1, N + 1):                  # tugunlar topologik tartibda raqamlangan
        for v in a[u]:
            lvl[v] = max(lvl.get(v, 0), lvl.get(u, 0) + 1)
    qatlam = {}
    for v in range(1, N + 1):
        qatlam.setdefault(lvl[v], []).append(v)
    DX, DY, R = 90, 70, 17
    H = max(len(x) for x in qatlam.values())
    pos = {}
    for L, vs in qatlam.items():
        for k, v in enumerate(vs):
            pos[v] = (50 + L * DX, 75 + (H - len(vs)) * DY / 2 + k * DY)
    yollar = yollar or []
    W = max(100 + max(qatlam) * DX, 260); Ht = 120 + (H - 1) * DY + (22 * (len(yollar) + 1) if yollar else 0)
    s = ['<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" font-family="Arial">' % (W, Ht),
         '<defs><marker id="ok" markerWidth="9" markerHeight="9" refX="8" refY="4.5" markerUnits="userSpaceOnUse" orient="auto">'
         '<path d="M0,0 L9,4.5 L0,9 z" fill="#444"/></marker></defs>',
         '<rect width="100%" height="100%" fill="white"/>']
    for u in a:
        for v in a[u]:
            (x1, y1), (x2, y2) = pos[u], pos[v]
            if lvl[v] - lvl[u] > 1:            # uzoq yoy: oraliq tugunlar ustidan egilgan chiziq
                oraliq = [pos[w][1] for w in pos if lvl[u] < lvl[w] < lvl[v]]
                cy = min([y1, y2] + oraliq) - 38
                cx = (x1 + x2) / 2
                tx1, ty1 = cx - x1, cy - y1; tx2, ty2 = x2 - cx, y2 - cy      # boshlang'ich va oxirgi yo'nalish
                d1 = (tx1 ** 2 + ty1 ** 2) ** 0.5; d2 = (tx2 ** 2 + ty2 ** 2) ** 0.5
                sx, sy = x1 + tx1 / d1 * R, y1 + ty1 / d1 * R
                ex, ey = x2 - tx2 / d2 * (R + 2), y2 - ty2 / d2 * (R + 2)
                qy = 2 * cy - (sy + ey) / 2                                   # egri chiziq cy dan o'tishi uchun
                s.append('<path d="M%.1f,%.1f Q%.1f,%.1f %.1f,%.1f" fill="none" stroke="#444" '
                         'stroke-width="1.4" marker-end="url(#ok)"/>' % (sx, sy, cx, qy, ex, ey))
                lx, ly = cx, cy - 5
            else:
                dx, dy = x2 - x1, y2 - y1; d = (dx * dx + dy * dy) ** 0.5
                sx, sy = x1 + dx / d * R, y1 + dy / d * R
                ex, ey = x2 - dx / d * (R + 2), y2 - dy / d * (R + 2)
                s.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#444" stroke-width="1.4" '
                         'marker-end="url(#ok)"/>' % (sx, sy, ex, ey))
                lx, ly = (x1 + x2) / 2, (y1 + y2) / 2 - 5
            t = (tag or {}).get((u, v), '')
            if t in ('T', 'F'):
                s.append('<text x="%.1f" y="%.1f" font-size="11" fill="#b00" text-anchor="middle">%s</text>'
                         % (lx, ly, 'TRUE' if t == 'T' else 'FALSE'))
    for v, (x, y) in pos.items():
        fill = '#dce9f9' if len(a[v]) > 1 else '#ffffff'      # tarmoqlanuvchi tugunlar bo'yalgan
        s.append('<circle cx="%.1f" cy="%.1f" r="%d" fill="%s" stroke="#222" stroke-width="1.5"/>' % (x, y, R, fill))
        s.append('<text x="%.1f" y="%.1f" font-size="13" text-anchor="middle">%d</text>' % (x, y + 4.5, v))
    if yollar:
        y0 = 120 + (H - 1) * DY
        s.append('<text x="20" y="%d" font-size="13" font-weight="bold">Minimal yo\'llar to\'plami (k = %d):</text>' % (y0, len(yollar)))
        for k, p in enumerate(yollar, 1):
            s.append('<text x="20" y="%d" font-size="13">yol_%d: %s</text>' % (y0 + 22 * k, k, ' \u2192 '.join(map(str, p))))
    s.append('</svg>')
    open(fayl, 'w', encoding='utf8').write('\n'.join(s))
    return fayl

if __name__ == '__main__':
    r = analyse(open(FAYL, encoding='utf8').read(), FUNKSIYA)
    a = jips_matritsa(r)
    print('Jipslashtirilgan matritsa (qator i = i-tugunning chiquvchi yoylari):')
    for i, qator in a.items():
        print('  a[%d] = %s' % (i, qator))
    print("Minimal yo'llar to'plami (ARMAS), k = %d, V(G) = %d:" % (len(r['paths']), r['V']))
    for k, p in enumerate(r['paths'], 1):
        print('  yol_%d: %s' % (k, ' -> '.join(map(str, p))))
    print('Rasm yaratildi:', graf_svg(a, r['tag'], 'graf_%s.svg' % FUNKSIYA, r['paths']),
          '(brauzerda oching: faylni ikki marta bosing)')

    from pycov2 import skeleton
    import os
    qolip = skeleton(r).replace('MODUL', FAYL[:-3])
    print("\nTest qolipi (har bir yo'l uchun bitta test funksiyasi):\n")
    print(qolip)
    tf = 'test_%s.py' % FUNKSIYA
    if os.path.exists(tf):
        print('Test fayli bor, ustiga yozilmadi:', tf)
    else:
        open(tf, 'w', encoding='utf8').write(qolip)
        print('Test qolipi yozildi:', tf, "(t = ... va == ... qismlarini to'ldiring)")
