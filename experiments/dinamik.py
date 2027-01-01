"""dinamik.py: BOG to'g'riligini bajarilish izlari bilan tekshirish: kuzatilgan har bir o'tish sikllari bor grafda bormi."""
import ast, inspect, textwrap, sys
import pycov2
from mutatsiya import SPEC
def prep(fn):
    t0 = ast.parse(textwrap.dedent(inspect.getsource(fn)))
    for f_ in ast.walk(t0):
        if isinstance(f_, (ast.FunctionDef, ast.AsyncFunctionDef)) and f_.body and isinstance(f_.body[0], ast.Expr) and isinstance(getattr(f_.body[0], 'value', None), ast.Constant) and isinstance(f_.body[0].value.value, str):
            f_.body = f_.body[1:] or [ast.Pass()]
    t0.body[0].decorator_list = []
    src = ast.unparse(t0); ns = dict(fn.__globals__); exec(compile(src, '<o>', 'exec'), ns)
    return src, ns[fn.__name__]
tot = dict(f=0, runs=0, trans=0, bad=0, edges=0, seen=0)
for name, (fn0, pool) in SPEC.items():
    if name == 'quopri.quote': continue          # nomzod kirishlar boshqa imzo uchun tuzilgan edi
    try: src, fn = prep(fn0)
    except Exception as e: print('XATO', name, e); continue
    r = pycov2.analyse(src, fn.__name__)
    N = r['N']; cut = set(r['cut']); back = set(r['back'])
    cyc = (set(r['E']) - cut) | back                       # sikllari bor graf
    line2node = {}
    for n, items in r['lab'].items():
        for ln, tx in items:
            if tx != 'ajratgich' and ln < 10 ** 9 and tx != 'kirish': line2node.setdefault(ln, n)
    code = fn.__code__; seen = set(); bad = 0; trans = 0; runs = 0; badex = set()
    for args, kw in pool:
        seq = []
        def tr(frame, ev, arg):
            if frame.f_code is code:
                if ev == 'line': seq.append(line2node.get(frame.f_lineno))
                return tr
        sys.settrace(tr)
        try: fn(*args, **kw)
        except BaseException: pass
        finally: sys.settrace(None)
        runs += 1; path = [1] + seq + [N]
        for u, v in zip(path, path[1:]):
            if u == v: continue            # 3.13 da comprehension bir qatorda takror 'line' hodisasi beradi
            trans += 1; seen.add((u, v))
            if (u, v) not in cyc and not (v == N):       # istisno bilan chiqish: har qanday tugundan chiqishga o'tish
                bad += 1; badex.add((u, v))
    # chiqishga o'tishlar: raise/return yoki istisno; bu yerda faqat modeldagi yoylarni sanaymiz
    mod_seen = len(seen & cyc)
    print('%-26s N=%2d m(sikl)=%2d  ijrolar=%4d  o\'tishlar=%6d  grafda yo\'q=%d %s  kuzatilgan yoylar=%d/%d' % (name, N, len(cyc), runs, trans, bad, sorted(badex)[:4], mod_seen, len(cyc)))
    tot['f'] += 1; tot['runs'] += runs; tot['trans'] += trans; tot['bad'] += bad; tot['edges'] += len(cyc); tot['seen'] += mod_seen
print(tot)
