"""mutatsiya.py: PyARMAS minimal testlari va tasodifiy testlarni mutatsion ball bo'yicha solishtiradi.
Har bir funksiya uchun: (1) PyARMAS yo'llari -> nomzod kirishlar ichidan yo'lni bajaruvchisi (qolipni to'ldirish),
(2) shuncha tasodifiy kirish (nomzodlardan), (3) AST mutantlar; kutilgan natija = asl funksiya natijasi."""
import ast, copy, inspect, itertools, random, signal, sys, textwrap, statistics as st
import bisect, calendar, genericpath, colorsys, string, html, _pydatetime, ntpath, posixpath
import pycov2

# ---------- funksiyalar va nomzod kirishlar ----------
def P(*lists, kw=None):
    """nomzod kirishlar: ro'yxatlar dekart ko'paytmasi; kw = oxirgi argumentlar kalit so'z sifatida"""
    out = []
    for vals in itertools.product(*lists):
        if kw:
            n = len(vals) - len(kw); out.append((tuple(vals[:n]), dict(zip(kw, vals[n:]))))
        else: out.append((tuple(vals), {}))
    return out

L5 = [[], [1], [1, 3, 5], [2, 2, 2], [1, 2, 3, 4, 5, 6]]
SPEC = {
 'bisect_right': (bisect.bisect_right, P(L5, [0, 1, 2, 3, 6], [0, -1, 1], [None, 0, 1, 3], [None, abs], kw=['hi'][:0] or ['key'][:0]) if False else None),
}
import getopt, urllib.parse, http.cookiejar, shlex, quopri, bisect_misol
def bis_pool():
    out = []
    for a in L5:
        for x in [0, 1, 2, 3, 6]:
            for lo in [0, -1, 1]:
                for hi in [None, 0, 1, 3]:
                    for key in [None, abs]:
                        out.append(((a, x, lo, hi), {'key': key}))
    return out
strs = ['', 'a', 'ab', 'a.b', '.a', 'a.b.c', '/a/b', 'x/y.z', '..', 'a b', 'AB cd', '  a  b ', 'hello world', '<a&b>', '"q"', "it's", '/', 'a/b.c/d', 'abc/abd', 'abc']
urls = ['', 'a', '//h', '//h/p', '//h?q', '//h#f', 'http://h/p', '//u@h:80/p?q#f', '///p', '//', 'x//y', '//h/p?q', '//h?q#f']
SPEC = {
 'bisect_right': (bisect_misol.bisect_right, bis_pool()),
 'calendar.monthrange': (calendar.monthrange, P([1900, 2000, 2023, 2024, 1, 9999, 0], list(range(0, 14)))),
 'colorsys.rgb_to_hsv': (colorsys.rgb_to_hsv, P([0.0, 0.25, 0.5, 1.0], [0.0, 0.25, 0.5, 1.0], [0.0, 0.25, 0.5, 1.0])),
 'colorsys.hls_to_rgb': (colorsys.hls_to_rgb, P([0.0, 0.1, 0.3, 0.5, 0.7, 0.9, 1.0], [0.0, 0.2, 0.5, 0.8, 1.0], [0.0, 0.5, 1.0])),
 'html.escape': (html.escape, P(strs, [True, False])),
 '_pydatetime._ord2ymd': (_pydatetime._ord2ymd, P([1, 59, 60, 365, 366, 400, 731, 36524, 36525, 146097, 146098, 146100, 693596, 730120, 3652059])),
 '_pydatetime._format_time': (_pydatetime._format_time, P([0, 1, 12], [0, 5], [0, 7], [0, 123456], ['auto', 'hours', 'minutes', 'seconds', 'milliseconds', 'microseconds', 'bad'])),
 'getopt.short_has_arg': (getopt.short_has_arg, P(['a', 'b', 'x', ':'], ['', 'a', 'a:', 'ab:', 'b:a', ':a'])),
 'urllib.parse._splitnetloc': (urllib.parse._splitnetloc, P(urls, [0, 1, 2])),
 'http.cookiejar.time2isoz': (http.cookiejar.time2isoz, P([None, 0, 1, 86400, 1e9, 2e9, -1])),
 'shlex.quote': (shlex.quote, P(strs + ['a_b-c', 'x=y', '$HOME', 'a\'b'])),
 'quopri.quote': (quopri.quote, P([b'a', b'=', b' ', b'\t', b'_', b'\x80', b'~'], [True, False], [True, False])),
 'ntpath.splitdrive': (ntpath.splitdrive, P(['', 'a', 'a\\b', 'c:', 'c:a', 'c:\\a', '\\\\h\\s\\p', '//h/s/p', 'c:/a/b'])),
 'colorsys.hsv_to_rgb': (colorsys.hsv_to_rgb, P([0.0, 0.1, 0.2, 0.4, 0.5, 0.7, 0.9, 1.0], [0.0, 0.5, 1.0], [0.0, 0.5, 1.0])),
 'colorsys.rgb_to_hls': (colorsys.rgb_to_hls, P([0.0, 0.25, 0.5, 1.0], [0.0, 0.25, 0.5, 1.0], [0.0, 0.25, 0.5, 1.0])),
 'getopt.long_has_args': (getopt.long_has_args, P(['a', 'ab', 'abc', 'x', ''], [['abc'], ['abc='], ['ab', 'abc'], ['ab=', 'abc'], ['x'], [], ['a=', 'ab=', 'abc='], ['abc', 'abd']])),
 'string.capwords': (string.capwords, P(strs, [None, ' ', '.'])),
}

# ---------- mutatsiya operatorlari ----------
CMP = {ast.Lt: ast.LtE, ast.LtE: ast.Lt, ast.Gt: ast.GtE, ast.GtE: ast.Gt, ast.Eq: ast.NotEq, ast.NotEq: ast.Eq,
       ast.Is: ast.IsNot, ast.IsNot: ast.Is, ast.In: ast.NotIn, ast.NotIn: ast.In}
ARI = {ast.Add: ast.Sub, ast.Sub: ast.Add, ast.Mult: ast.FloorDiv, ast.FloorDiv: ast.Mult, ast.Mod: ast.Mult}

def mutants(tree):
    """har bir birinchi tartibli mutant: (tavsif, mutatsiyalangan daraxt)"""
    out = []
    nodes = [n for n in ast.walk(tree)]
    for i, n in enumerate(nodes):
        def make(fn_mut):
            t = copy.deepcopy(tree); m = list(ast.walk(t))[i]; fn_mut(m); ast.fix_missing_locations(t); return t
        ln = getattr(n, 'lineno', 0)
        if isinstance(n, ast.Compare):
            for k, op in enumerate(n.ops):
                if type(op) in CMP:
                    def f(m, k=k): m.ops[k] = CMP[type(m.ops[k])]()
                    out.append(('cmp', ln, make(f)))
        elif isinstance(n, ast.BinOp) and type(n.op) in ARI:
            def f(m): m.op = ARI[type(m.op)]()
            out.append(('ari', ln, make(f)))
        elif isinstance(n, ast.BoolOp):
            def f(m): m.op = ast.Or() if isinstance(m.op, ast.And) else ast.And()
            out.append(('bool', ln, make(f)))
        elif isinstance(n, ast.Constant) and type(n.value) is int and not isinstance(n.value, bool):
            def f(m): m.value = m.value + 1
            out.append(('const', ln, make(f)))
        elif isinstance(n, ast.Constant) and isinstance(n.value, bool):
            def f(m): m.value = not m.value
            out.append(('const', ln, make(f)))
        elif isinstance(n, ast.UnaryOp) and isinstance(n.op, ast.Not):
            def f(m): pass
            t = copy.deepcopy(tree); mm = list(ast.walk(t))[i]
            # 'not x' -> 'x': ota tugunni topish uchun butun daraxtni aylanib chiqamiz
            for par in ast.walk(t):
                for fld, val in ast.iter_fields(par):
                    if val is mm: setattr(par, fld, mm.operand)
                    elif isinstance(val, list):
                        for j, v in enumerate(val):
                            if v is mm: val[j] = mm.operand
            ast.fix_missing_locations(t); out.append(('not', ln, t))
        if isinstance(n, (ast.If, ast.While)):
            def f(m): m.test = ast.UnaryOp(op=ast.Not(), operand=m.test)
            out.append(('neg', ln, make(f)))
    return out

class TO(Exception): pass
def _al(*a): raise TO()
signal.signal(signal.SIGALRM, _al)

def call(fn, a):
    args, kw = a
    signal.setitimer(signal.ITIMER_REAL, 0.2)
    try:
        r = ('ok', repr(fn(*args, **kw)))
    except TO: r = ('timeout',)
    except RecursionError: r = ('rec',)
    except BaseException as e: r = ('exc', type(e).__name__)
    finally: signal.setitimer(signal.ITIMER_REAL, 0)
    return r

def trace_path(fn, a, r, off):
    line2node = {}
    for n, items in r['lab'].items():
        for ln, tx in items:
            if tx != 'ajratgich' and ln < 10 ** 9 and tx != 'kirish': line2node.setdefault(ln, n)
    code = fn.__code__; seq = []
    def tr(frame, ev, arg):
        if frame.f_code is code:
            if ev == 'line': seq.append(line2node.get(frame.f_lineno - off))
            return tr
    args, kw = a
    sys.settrace(tr)
    try: fn(*args, **kw)
    except BaseException: pass
    finally: sys.settrace(None)
    back = set(r['back']); out = [1]
    for n in seq:
        if out and (out[-1], n) in back: continue
        out.append(n)
    out.append(r['N']); return out

def run(name, fn, pool, nrand=2000, rnd=None):
    t0 = ast.parse(textwrap.dedent(inspect.getsource(fn)))
    for f_ in ast.walk(t0):
        if isinstance(f_, (ast.FunctionDef, ast.AsyncFunctionDef)) and f_.body and isinstance(f_.body[0], ast.Expr) and isinstance(getattr(f_.body[0], 'value', None), ast.Constant) and isinstance(f_.body[0].value.value, str):
            f_.body = f_.body[1:] or [ast.Pass()]
    t0.body[0].decorator_list = []
    src = ast.unparse(t0); off = 0
    ns0 = dict(fn.__globals__); exec(compile(src, '<orig>', 'exec'), ns0); fn = ns0[fn.__name__]
    r = pycov2.analyse(src, fn.__name__)
    # PyARMAS testlari: har bir yo'l uchun nomzodlardan birinchi mos kirish
    found = {}; match = {}
    for idx, a in enumerate(pool):
        tn = trace_path(fn, a, r, off)
        for k, p in enumerate(r['paths']):
            if tn == p:
                match.setdefault(k, []).append(idx); found.setdefault(k, idx)
    suite = sorted(set(found.values()))
    # mutantlar
    tree = ast.parse(src); ms = mutants(tree); exp = [call(fn, a) for a in pool]
    masks = []
    for kind, ln, t in ms:
        ns = dict(ns0)
        try: exec(compile(t, '<m>', 'exec'), ns)
        except Exception: continue
        fm = ns[fn.__name__]; m = 0
        for j, a in enumerate(pool):
            if call(fm, a) != exp[j]: m |= 1 << j
        masks.append(m)
    killable = [m for m in masks if m]
    K = len(killable)
    def score(idxs):
        s = 0
        for i in idxs: s |= 1 << i
        return sum(1 for m in killable if m & s)
    k = len(suite); sc = []; pa = []; sv = []
    okidx = [j for j in range(len(pool)) if exp[j][0] == 'ok']
    for _ in range(nrand):
        if len(okidx) >= k: sv.append(score(rnd.sample(okidx, k)))
        sc.append(score(rnd.sample(range(len(pool)), k)))
        pa.append(score([rnd.choice(v) for v in match.values()]))   # har yo'l uchun tasodifiy mos kirish
    sa = st.mean(pa)
    return dict(name=name, N=r['N'], V=r['V'], paths=len(r['paths']), found=len(found), k=k, pool=len(pool),
                mut=len(masks), killable=K, pyarmas=sa, rnd_mean=st.mean(sc), rnd_valid=(st.mean(sv) if sv else None),
                rnd_ge=sum(1 for x in sc if x >= sa) / nrand, first=score(suite))

if __name__ == '__main__':
    rnd = random.Random(20261229); rows = []
    for name, (fn, pool) in SPEC.items():
        try: row = run(name, fn, pool, rnd=rnd)
        except Exception as e:
            print('XATO', name, type(e).__name__, e); continue
        rows.append(row)
        print('%-26s N=%3d V=%2d yo\'l=%2d topildi=%2d testlar=%2d mut=%3d killable=%3d  PyARMAS=%5.1f%%  tasodifiy=%5.1f%%  P(rnd>=)=%.2f' % (
            name, row['N'], row['V'], row['paths'], row['found'], row['k'], row['mut'], row['killable'],
            100 * row['pyarmas'] / max(1, row['killable']), 100 * row['rnd_mean'] / max(1, row['killable']), row['rnd_ge']))
    ok = [r for r in rows if r['V'] >= 2 and r['found'] == r['paths'] and r['killable'] >= 3]
    print('\nTANLANGAN (V>=2, barcha yo\'llar topilgan, killable>=3):', len(ok), 'funksiya')
    K = sum(r['killable'] for r in ok)
    print('mutantlar jami', sum(r['mut'] for r in ok), 'killable', K, 'testlar jami', sum(r['k'] for r in ok))
    print('PyARMAS  %.1f%%  tasodifiy %.1f%%' % (100 * sum(r['pyarmas'] for r in ok) / K, 100 * sum(r['rnd_mean'] for r in ok) / K))
    print('funksiyalar: PyARMAS>tasodifiy', sum(r['pyarmas'] > r['rnd_mean'] + 1e-9 for r in ok), ' =', sum(abs(r['pyarmas'] - r['rnd_mean']) <= 1e-9 for r in ok), ' <', sum(r['pyarmas'] < r['rnd_mean'] - 1e-9 for r in ok))
    import json; json.dump(rows, open('natija.json', 'w'), indent=1)
