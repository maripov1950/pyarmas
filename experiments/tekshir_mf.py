import random, ast, glob, os, sysconfig, time
import numpy as np
from scipy.optimize import linprog
import pycov2

def lp_min(E, n):
    """Mustaqil etalon: f(e) >= 1, saqlanish, min |f| (butun son beradi: incidence matritsa TU)."""
    E = list(E); m = len(E)
    A = np.zeros((n, m))
    for j, (u, v) in enumerate(E): A[u-1, j] -= 1; A[v-1, j] += 1
    rows = [i for i in range(n) if i not in (0, n-1)]
    c = np.zeros(m)
    for j, (u, v) in enumerate(E):
        if u == 1: c[j] = 1
    res = linprog(c, A_eq=A[rows], b_eq=np.zeros(len(rows)), bounds=[(1, None)] * m, method='highs')
    return round(res.fun)

def random_dag(n, rnd, jump=0.35):
    E = set((i, i+1) for i in range(1, n))
    for i in range(1, n-1):
        if rnd.random() < jump: E.add((i, min(n, i + 2 + int(rnd.expovariate(1/6)))))
    return sorted(E)

def tekshir(E, n):
    p0 = [list(p) for p, _ in pycov2.armas(E, n)]
    res, S = pycov2.minoqim(E, n, p0)
    ok_cover = pycov2.covers([tuple(p) for p in res], E) and all(p[0] == 1 and p[-1] == n and all((a, b) in set(E) for a, b in zip(p, p[1:])) for p in res)
    return len(p0), len(res), ok_cover, pycov2.sertifikat(E, n, S, len(res))

if __name__ == '__main__':
    rnd = random.Random(2029); jami = yaxshi = tuzaldi = 0; xato = 0
    for n in [8, 12, 20, 40, 60, 120] * 60:
        E = random_dag(n, rnd, jump=rnd.choice([0.15, 0.35, 0.5]))
        # har bir tugun 1..n yo'lda emas bo'lishi mumkin: faqat s-t yo'lidagi tugunlarni qoldiramiz
        from collections import defaultdict
        adj = defaultdict(list); radj = defaultdict(list)
        for u, v in E: adj[u].append(v); radj[v].append(u)
        def reach(s, g):
            seen = {s}; st = [s]
            while st:
                x = st.pop()
                for y in g[x]:
                    if y not in seen: seen.add(y); st.append(y)
            return seen
        keep = reach(1, adj) & reach(n, radj); E = [(u, v) for u, v in E if u in keep and v in keep]
        ids = sorted(keep); mp = {x: i+1 for i, x in enumerate(ids)}; E = sorted((mp[u], mp[v]) for u, v in E); nn = len(ids)
        k0, k1, c, sert = tekshir(E, nn); kl = lp_min(E, nn)
        jami += 1; yaxshi += (k0 == kl); tuzaldi += (k0 > kl and k1 == kl)
        xato += not (c and sert and k1 == kl)
    print('tasodifiy graflar:', jami, '| ARMAS = LP:', yaxshi, '| ARMAS > LP, MF tuzatdi:', tuzaldi, '| MF xato:', xato)
