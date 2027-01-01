"""namuna.py: siklli real dastur uchun: manba, sikllari bor va siklsiz graf (SVG), minimal yo'llar,
jipslashtirilgan matritsalar va yo'llarga mos test funksiyalari (kirish qiymatlari avtomatik topiladi)."""
import sys, itertools, importlib, bisect
from pycov2 import analyse

FAYL, FUNKSIYA = 'bisect_misol.py', 'bisect_right'
ARGLAR = ['a', 'x', 'lo', 'hi', 'key']
# nomzod qiymatlar (kichigidan kattasiga); vosita shularni sinab, har bir yo'lga mos kirishni topadi
NOMZOD = {'a': ['[]', '[1]', '[1, 3, 5]'], 'x': ['0', '1', '2', '6'], 'lo': ['0', '-1', '1'],
          'hi': ['None', '0', '1', '3'], 'key': ['None', 'abs']}

def jips(E, N):
    a = {i: [] for i in range(1, N + 1)}
    for u, v in E: a[u].append(v)
    return {i: sorted(a[i]) for i in a}

def svg(lay, chiz, orqaga, tag, fayl, sarlavha, yollar=None):
    N = len(lay); lvl = {1: 0}
    for u in range(1, N + 1):
        for v in lay[u]: lvl[v] = max(lvl.get(v, 0), lvl.get(u, 0) + 1)
    qat = {}
    for v in range(1, N + 1): qat.setdefault(lvl[v], []).append(v)
    DX, DY, R = 80, 62, 16; H = max(map(len, qat.values())); pos = {}
    TOP = 150
    for L, vs in qat.items():
        for k, v in enumerate(vs): pos[v] = (45 + L * DX, TOP + (H - len(vs)) * DY / 2 + k * DY)
    yollar = yollar or []
    BOT = TOP + (H - 1) * DY + 110
    W = 90 + max(qat) * DX; Ht = BOT + (24 * (len(yollar) + 1) if yollar else 0)
    s = ['<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" font-family="Arial">' % (W, Ht),
         '<defs><marker id="ok" markerWidth="9" markerHeight="9" refX="8" refY="4.5" markerUnits="userSpaceOnUse" orient="auto"><path d="M0,0 L9,4.5 L0,9 z" fill="#444"/></marker>'
         '<marker id="ob" markerWidth="9" markerHeight="9" refX="8" refY="4.5" markerUnits="userSpaceOnUse" orient="auto"><path d="M0,0 L9,4.5 L0,9 z" fill="#1a56b0"/></marker></defs>',
         '<rect width="100%" height="100%" fill="white"/>',
         '<text x="14" y="22" font-size="15" font-weight="bold">%s</text>' % sarlavha]
    sanagich = [0]
    def egri(u, v, up, col, mk, dash=''):
        sanagich[0] += 1
        (x1, y1), (x2, y2) = pos[u], pos[v]
        lo_, hi_ = sorted((lvl[u], lvl[v]))
        ys = [pos[w][1] for w in pos if lo_ < lvl[w] < hi_] + [y1, y2]
        h_ = 34 + 13 * abs(lvl[u] - lvl[v]) + 7 * (sanagich[0] % 3)
        cy = (min(ys) - h_) if up else (max(ys) + h_)
        cx = (x1 + x2) / 2
        t1 = (cx - x1, cy - y1); t2 = (x2 - cx, y2 - cy)
        d1 = (t1[0] ** 2 + t1[1] ** 2) ** .5; d2 = (t2[0] ** 2 + t2[1] ** 2) ** .5
        sx, sy = x1 + t1[0] / d1 * R, y1 + t1[1] / d1 * R
        ex, ey = x2 - t2[0] / d2 * (R + 2), y2 - t2[1] / d2 * (R + 2)
        qy = 2 * cy - (sy + ey) / 2
        s.append('<path d="M%.1f,%.1f Q%.1f,%.1f %.1f,%.1f" fill="none" stroke="%s" stroke-width="1.5" %s marker-end="url(#%s)"/>' % (sx, sy, cx, qy, ex, ey, col, dash, mk))
        return cx, (cy - 5 if up else cy + 14)
    for u in sorted(chiz):
        for v in chiz[u]:
            (x1, y1), (x2, y2) = pos[u], pos[v]
            if lvl[v] - lvl[u] > 1:
                lx, ly = egri(u, v, True, '#444', 'ok')
            else:
                dx, dy = x2 - x1, y2 - y1; d = (dx * dx + dy * dy) ** .5
                s.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#444" stroke-width="1.5" marker-end="url(#ok)"/>' % (x1 + dx / d * R, y1 + dy / d * R, x2 - dx / d * (R + 2), y2 - dy / d * (R + 2)))
                lx, ly = (x1 + x2) / 2, (y1 + y2) / 2 - 5
            t = tag.get((u, v), '')
            if t in 'TF' and t:
                s.append('<text x="%.1f" y="%.1f" font-size="10" fill="#b00" text-anchor="middle">%s</text>' % (lx, ly, 'T' if t == 'T' else 'F'))
    for (u, h) in orqaga:
        lx, ly = egri(u, h, False, '#1a56b0', 'ob', 'stroke-dasharray="5,3"')
    for v, (x, y) in pos.items():
        s.append('<circle cx="%.1f" cy="%.1f" r="%d" fill="%s" stroke="#222" stroke-width="1.5"/>' % (x, y, R, '#dce9f9' if len(lay[v]) > 1 else '#fff'))
        s.append('<text x="%.1f" y="%.1f" font-size="12" text-anchor="middle">%d</text>' % (x, y + 4.2, v))
    if yollar:
        y0 = BOT - 10
        s.append('<text x="14" y="%d" font-size="13" font-weight="bold">Minimal yo\'llar to\'plami (k = %d):</text>' % (y0, len(yollar)))
        for k, p in enumerate(yollar, 1):
            s.append('<text x="14" y="%d" font-size="13">yol_%d: %s</text>' % (y0 + 24 * k, k, ' \u2192 '.join(map(str, p))))
    s.append('</svg>'); open(fayl, 'w', encoding='utf8').write('\n'.join(s))

def trace_nodes(fn, args, r):
    """funksiyani bajarib, tugunlar ketma-ketligini (sikl qaytishi ixchamlashtirilgan) qaytaradi"""
    line2node = {}
    for n, items in r['lab'].items():
        for ln, tx in items:
            if tx != 'ajratgich' and ln < 10 ** 9 and tx != 'kirish': line2node.setdefault(ln, n)
    code = fn.__code__; seq = []
    def tr(frame, ev, arg):
        if frame.f_code is code:
            if ev == 'line': seq.append(line2node.get(frame.f_lineno))
            return tr
    sys.settrace(tr)
    try:
        res = ('ok', fn(*args[:-1], key=args[-1]))
    except Exception as e:
        res = ('exc', e)
    finally:
        sys.settrace(None)
    back = set(r['back']); out = [1]
    for n in seq:
        if out and (out[-1], n) in back: continue          # sikl qaytishi (orqaga yoy) kesilgan modelda yo'q
        out.append(n)
    out.append(r['N'])
    return out, res

if __name__ == '__main__':
    src = open(FAYL, encoding='utf8').read()
    r = analyse(src, FUNKSIYA); N = r['N']
    print('=== 1. REAL PYTHON DASTUR ===')
    for i, ln in enumerate(src.splitlines(), 1): print('%2d  %s' % (i, ln))
    print('\n=== 2. TUGUNLAR ===')
    for n in range(1, N + 1): print('  %2d  qator %-10s %s' % (n, r['lab'][n][0][0] if r['lab'][n][0][0] < 10 ** 9 else '-', r['lab'][n][0][1]))
    cut = set(r['cut']); back = r['back']
    siklsiz = jips(r['E'], N)
    siklli = jips([e for e in r['E'] if e not in cut] + back, N)
    print('\n=== 3. JIPSLASHTIRILGAN MATRITSALAR ===\n-- siklsiz graf (m = %d):' % len(r['E']))
    for i, q in siklsiz.items(): print('  a[%d] = %s' % (i, q))
    print('-- sikllari bor graf (m = %d; orqaga yoylar: %s):' % (sum(map(len, siklli.values())), back))
    for i, q in siklli.items(): print('  a[%d] = %s' % (i, q))
    print('klassik matritsa katakchalari: %d x %d = %d; saqlangan yoylar: %d' % (N, N, N * N, len(r['E'])))
    print("\n=== 4. MINIMAL YO'LLAR TO'PLAMI (ARMAS): k = %d, V(G) = %d ===" % (len(r['paths']), r['V']))
    for k, p in enumerate(r['paths'], 1): print('  yol_%d: %s' % (k, ' -> '.join(map(str, p))))
    svg(siklsiz, {u: [v for v in siklsiz[u]] for u in siklsiz}, [], r['tag'], 'graf_siklsiz.svg',
        "Siklsiz graf (sikl 0 yoki 1 marta)", r['paths'])
    oldinga = jips([e for e in r['E'] if e not in cut], N)
    svg(siklsiz, oldinga, back, r['tag'], 'graf_siklli.svg', "Sikllari bor graf (punktir: orqaga yoylar)")
    # testlar
    sys.path.insert(0, '.')
    mod = importlib.import_module(FAYL[:-3]); fn = getattr(mod, FUNKSIYA)
    topildi = {}
    for vals in itertools.product(*[NOMZOD[a] for a in ARGLAR]):
        args = [eval(v) for v in vals]
        tn, res = trace_nodes(fn, args, r)
        for k, p in enumerate(r['paths'], 1):
            if k not in topildi and tn == p: topildi[k] = (vals, res)
    out = ['import pytest', 'import bisect', 'from %s import %s' % (FAYL[:-3], FUNKSIYA), '']
    for k, p in enumerate(r['paths'], 1):
        out.append('def test_%s_yol_%d():' % (FUNKSIYA, k))
        out.append("    # Yo'l: " + ' -> '.join(map(str, p)))
        for u, v in zip(p, p[1:]):
            t = r['tag'].get((u, v), '')
            tx = r['lab'][u][0][1]
            if t and tx.split()[0] in ('if', 'while', 'for'): out.append('    # %s  =>  %s' % (tx, 'TRUE' if t == 'T' else 'FALSE'))
        if k not in topildi: out += ["    # nomzodlar ichida kirish topilmadi", '']; continue
        vals, res = topildi[k]
        call = '%s(%s)' % (FUNKSIYA, ', '.join('%s=%s' % (a, v) if a in ('key',) else v for a, v in zip(ARGLAR, vals)))
        if res[0] == 'exc':
            out += ['    with pytest.raises(%s):' % type(res[1]).__name__, '        ' + call]
        else:
            ref = getattr(bisect, FUNKSIYA)(*[eval(v) for a, v in zip(ARGLAR, vals) if a != 'key'], key=eval(vals[-1]))
            out.append('    assert %s == %r  # kutilgan natija: bisect (C versiyasi) dan' % (call, ref))
        out.append('')
    open('test_%s.py' % FUNKSIYA, 'w', encoding='utf8').write('\n'.join(out))
    print("\n=== 5. YO'LLARGA MOS TEST FUNKSIYALARI (test_%s.py) ===" % FUNKSIYA)
    print('\n'.join(out))

    import webbrowser, os
    for f in ('graf_siklli.svg', 'graf_siklsiz.svg'):
        webbrowser.open('file://' + os.path.abspath(f))
