"""pycov2 (ARMAS + MF): STVR (7.2-bo'lim) qoidalari: har operator/shart = bitta tugun; sikllar 0 yoki 1 marta;
try/except, match, parallel yoylar, topologik raqamlash (manba tartibi tengliklarda)."""
import ast, heapq, sys, textwrap


def covers(paths, edges):
    """Yo'llar to'plami barcha yoylarni qoplaydimi?"""
    cov = set()
    for p in paths:
        cov |= {(p[i], p[i + 1]) for i in range(len(p) - 1)}
    return cov == set(edges)


def build(fn, info=None):
    info = {} if info is None else info
    BACK, CUT, CUTE = [], set(), []      # orqaga yoylar; kesilgan yoylar (tana oxiri -> sikldan keyingi)
    lab, E = {}, []                      # lab: id -> (qator, matn, tartib kaliti)
    cnt = [0]
    def node(line, col, text):
        cnt[0] += 1; lab[cnt[0]] = (line, text, (line, col, cnt[0])); return cnt[0]
    def link(preds, v):
        for u, t in preds:
            E.append((u, v, t))
            if (u, t) in CUT: CUTE.append((u, v))
    ENTRY = node(fn.lineno, fn.col_offset, 'kirish'); EXIT = node(10**9, 0, 'chiqish')

    def seq(stmts, preds, lp):
        for s in stmts:
            if not preds: break
            preds = one(s, preds, lp)
        return preds

    def one(s, preds, lp):
        txt = ast.unparse(s).split('\n')[0]; ln, co = s.lineno, s.col_offset
        if isinstance(s, ast.If):
            c = node(ln, co, 'if ' + ast.unparse(s.test)); link(preds, c)
            a = seq(s.body, [(c, 'T')], lp)
            b = seq(s.orelse, [(c, 'F')], lp) if s.orelse else [(c, 'F')]
            return a + b
        if isinstance(s, (ast.For, ast.AsyncFor, ast.While)):
            head = ('while ' + ast.unparse(s.test)) if isinstance(s, ast.While) else \
                   'for %s in %s' % (ast.unparse(s.target), ast.unparse(s.iter))
            h = node(ln, co, head); link(preds, h)
            me = {'breaks': [], 'ends': []}
            body = seq(s.body, [(h, 'T')], me)
            for u, t in body + me['ends']: BACK.append((u, h)); CUT.add((u, t))
            normal = [(h, 'F')] + body + me['ends']               # tana oxiri / continue / 0 iteratsiya
            if s.orelse: normal = seq(s.orelse, normal, lp)       # else-blok
            return normal + me['breaks']                          # break else-blokdan keyin sakraydi
        if isinstance(s, (ast.Return, ast.Raise)):
            n = node(ln, co, txt); link(preds, n); E.append((n, EXIT, '')); return []
        if isinstance(s, ast.Break):
            n = node(ln, co, 'break'); link(preds, n); lp['breaks'].append((n, '')); return []
        if isinstance(s, ast.Continue):
            n = node(ln, co, 'continue'); link(preds, n); lp['ends'].append((n, '')); return []
        if isinstance(s, ast.Try) or s.__class__.__name__ == 'TryStar':
            t = node(ln, co, 'try'); link(preds, t)
            ends = seq(s.body, [(t, '')], lp)
            ends = seq(s.orelse, ends, lp) if s.orelse else ends
            hs = s.handlers; src = [(t, '')]
            for i, h in enumerate(hs):
                if i < len(hs) - 1:
                    d = node(h.lineno, h.col_offset, 'except?'); link(src, d); entry = [(d, 'T')]; src = [(d, 'F')]
                else:
                    entry = src
                hn = node(h.lineno, h.col_offset, 'except ' + (ast.unparse(h.type) if h.type else ''))
                link(entry, hn); ends += seq(h.body, [(hn, '')], lp)
            return seq(s.finalbody, ends, lp) if s.finalbody else ends
        if isinstance(s, ast.Match):
            n = node(ln, co, 'match ' + ast.unparse(s.subject)); link(preds, n); cur = [(n, '')]; ends = []
            for k, c in enumerate(s.cases):
                wild = isinstance(c.pattern, ast.MatchAs) and c.pattern.pattern is None and c.guard is None
                if wild:
                    ends += seq(c.body, cur, lp); cur = []; break
                tn = node(c.pattern.lineno, c.pattern.col_offset, 'case ' + ast.unparse(c.pattern))
                link(cur, tn); ends += seq(c.body, [(tn, 'T')], lp); cur = [(tn, 'F')]
            return ends + cur
        if isinstance(s, (ast.With, ast.AsyncWith)):
            n = node(ln, co, 'with ' + ', '.join(ast.unparse(i) for i in s.items)); link(preds, n)
            return seq(s.body, [(n, '')], lp)
        if isinstance(s, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            n = node(ln, co, 'def ' + s.name); link(preds, n); return [(n, '')]     # ichki funksiya = bitta operator
        n = node(ln, co, txt); link(preds, n); return [(n, '')]

    ends = seq(fn.body, [(ENTRY, '')], {'breaks': [], 'ends': []})
    link(ends, EXIT)
    info['back'], info['cut'] = BACK, CUTE
    return lab, E, ENTRY, EXIT


def normalise(lab, E, ENTRY, EXIT, info=None):
    out = {}
    for u, v, t in E: out.setdefault(u, []).append((v, t))
    seen, st = set(), [ENTRY]
    while st:
        u = st.pop()
        if u in seen: continue
        seen.add(u); st += [v for v, _ in out.get(u, [])]
    # yo'q chiqishga yetmaydigan tugunlar bo'lsa (masalan, cheksiz sikl) -> chiqishni olib tashlamaymiz
    E2, k = [], max(lab) + 1; tag = {}; have = {}
    for u, v, t in E:
        if u not in seen: continue
        if (u, v) in have:                                   # parallel yoy: qo'shimcha tugun bilan ajratamiz
            lab[k] = (lab[u][0], 'ajratgich', (lab[u][2][0], lab[u][2][1], k)); E2 += [(u, k), (k, v)]
            tag[(u, k)] = t; tag[(k, v)] = ''; k += 1; seen.add(k - 1)
        else:
            have[(u, v)] = 1; E2.append((u, v)); tag[(u, v)] = t
    nodes = set(seen) | {EXIT}
    # topologik tartib: Kahn, tengliklarda manba tartibi
    indeg = {x: 0 for x in nodes}; adj = {x: [] for x in nodes}
    for u, v in E2: indeg[v] += 1; adj[u].append(v)
    h = [(lab[x][2], x) for x in nodes if indeg[x] == 0]; heapq.heapify(h); order = []
    while h:
        _, u = heapq.heappop(h); order.append(u)
        for v in adj[u]:
            indeg[v] -= 1
            if indeg[v] == 0: heapq.heappush(h, (lab[v][2], v))
    assert len(order) == len(nodes)
    num = {x: i + 1 for i, x in enumerate(order)}
    N = len(order); assert num[ENTRY] == 1 and num[EXIT] == N
    Es = sorted((num[u], num[v]) for u, v in E2)
    if info is not None:
        info['back_n'] = sorted({(num[u], num[v]) for u, v in info['back'] if u in num and v in num})
        info['cut_n'] = sorted({(num[u], num[v]) for u, v in info['cut'] if u in num and v in num})
    return N, Es, {num[x]: [(lab[x][0], lab[x][1])] for x in nodes}, {(num[u], num[v]): t for (u, v), t in tag.items()}


def armas(E, n):
    """STVR Algorithm 1 (safe h-qoidasi bilan)."""
    adj = {v: [] for v in range(1, n + 1)}; w = {v: 0 for v in adj}
    for a, b in E: adj[a].append(b); w[b] += 1
    vix = {v: len(adj[v]) for v in adj}; out = []; g = 1
    while g != 0:
        g = 0; P = [1]; i = 1; c = None
        while i != n:
            j = max(adj[i]); P.append(j); b = vix[i] > 1
            if b and w[j] > 1:
                adj[i].remove(j); vix[i] -= 1; w[j] -= 1; g = 1; c = None
            elif b and w[j] == 1:
                c = (i, j)
            elif c is not None and w[j] > 1:
                ci, cj = c; adj[ci].remove(cj); vix[ci] -= 1; w[cj] -= 1; w[j] -= 1; g = 1; c = None
            i = j
        out.append((tuple(P), None))
    return out


def minoqim(E, n, paths):
    """STVR Algorithm 2 (ARMAS-MF). ARMAS yo'llari qoplovchi oqim f beradi (f(e) = e dan o'tgan yo'llar soni).
    t dan s ga qarab kamaytiruvchi yo'l qidiriladi: yoy bo'ylab (f oshadi) yoki f>1 bo'lgan yoyga qarshi (f kamayadi).
    Topilsa bir birlik yuboriladi (|f| bir taga kamayadi); topilmaguncha takrorlanadi. So'ng oqim |f| ta yo'lga ajratiladi.
    Qaytaradi: (minimal yo'llar, sertifikat S): 1 in S, n not in S, S ga yoy kirmaydi, chiqqan yoylar soni = k*."""
    f = {e: 0 for e in E}
    for p in paths:
        for u, v in zip(p, p[1:]): f[(u, v)] += 1
    out = {v: [] for v in range(1, n + 1)}; inn = {v: [] for v in range(1, n + 1)}
    for u, v in E: out[u].append(v); inn[v].append(u)
    while True:
        prev = {n: None}; q = [n]
        for x in q:
            for y in out[x]:
                if y not in prev: prev[y] = (x, 'oldin'); q.append(y)
            for y in inn[x]:
                if f[(y, x)] > 1 and y not in prev: prev[y] = (x, 'orqaga'); q.append(y)
        if 1 not in prev: break
        v = 1
        while v != n:
            x, kind = prev[v]
            if kind == 'oldin': f[(x, v)] += 1
            else: f[(v, x)] -= 1
            v = x
    S = sorted(set(range(1, n + 1)) - set(prev))
    rem = dict(f); res = []
    for _ in range(sum(f[(1, w)] for w in out[1])):
        P = [1]; v = 1
        while v != n:
            w = next(w for w in out[v] if rem[(v, w)] > 0)
            rem[(v, w)] -= 1; P.append(w); v = w
        res.append(P)
    return res, S


def sertifikat(E, n, S, k):
    """Sertifikatni O(m) da tekshirish: 1 in S, n not in S, S ga yoy kirmaydi, chiqayotganlar soni = k."""
    S = set(S)
    kirish = sum(1 for u, v in E if u not in S and v in S)
    chiqish = sum(1 for u, v in E if u in S and v not in S)
    return 1 in S and n not in S and kirish == 0 and chiqish == k


def analyse(src, name=None, node=None):
    if node is None:
        tree = ast.parse(textwrap.dedent(src))
        node = next(f for f in ast.walk(tree) if isinstance(f, (ast.FunctionDef, ast.AsyncFunctionDef)) and name in (None, f.name))
    info = {}
    lab, E, a, b = build(node, info)
    N, Es, L, tg = normalise(lab, E, a, b, info)
    V = len(Es) - N + 2
    p0 = [list(p) for p, _ in armas(Es, N)]                 # ARMAS (Algorithm 1)
    paths, S = minoqim(Es, N, p0)                           # ARMAS-MF (Algorithm 2): minimal yo'llar
    return dict(fn=node, N=N, E=Es, lab=L, tag=tg, paths=paths, V=V, armas=p0, S=S,
                ok=covers([tuple(p) for p in paths], Es) and sertifikat(Es, N, S, len(paths)),
                back=info['back_n'], cut=info['cut_n'])


def skeleton(r):
    fn = r['fn']; args = [a.arg for a in fn.args.args]
    out = ['import pytest', 'from MODUL import %s  # modul nomini almashtiring' % fn.name, '']
    for i, p in enumerate(r['paths'], 1):
        out.append('def test_%s_yol_%d():' % (fn.name, i))
        out.append("    # Yo'l (qatorlar): " + ' -> '.join(str(r['lab'][u][0][0]) for u in p if r['lab'][u][0][0] < 10**9))
        for u, v in zip(p, p[1:]):
            t = r['tag'].get((u, v), '')
            ln, tx = r['lab'][u][0]
            if t and tx.split()[0] in ('if', 'for', 'while', 'case', 'except?'):
                out.append('    # qator %d: %s  =>  %s' % (ln, tx, 'TRUE' if t == 'T' else 'FALSE'))
        out.append("    %s = ...  # shu yo'lni bajaruvchi kirish qiymatlarini toping" % (', '.join(args) or '_'))
        out.append('    assert %s(%s) == ...  # kutilgan natija' % (fn.name, ', '.join(args)))
        out.append('')
    return '\n'.join(out)


if __name__ == '__main__':
    r = analyse(open(sys.argv[1]).read(), sys.argv[2] if len(sys.argv) > 2 else None)
    print('N=%d m=%d V(G)=%d ARMAS=%d ARMAS-MF(minimal)=%d qoplash va sertifikat=%s' % (r['N'], len(r['E']), r['V'], len(r['armas']), len(r['paths']), r['ok']))
    print(skeleton(r))
