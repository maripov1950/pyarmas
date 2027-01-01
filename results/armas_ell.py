"""armas_ell.py: ARMAS-H ikki joylashuvda: (A) jipslashtirilgan matritsa (qo'shnilar kamayish tartibida),
(B) ELLPACK ustun indekslari massivi (qo'shnilar o'sish tartibida). Qatorlar 1..n, 0 = bo'sh katak."""
import time, random, json, sys

def sample_arcs(c):
    """Maqoladagi 12 tugunli graf, c nusxa ketma-ket (G_c): n = 11c+1, m = 14c."""
    base = [(1,2),(2,3),(2,12),(3,4),(4,5),(4,9),(5,6),(6,7),(6,8),(7,9),(8,12),(9,10),(10,11),(11,12)]
    arcs = []
    for t in range(c):
        o = 11 * t
        arcs += [(u + o, v + o) for u, v in base]
    return 11 * c + 1, arcs

def build(n, arcs, decreasing):
    out = [[] for _ in range(n + 1)]
    for u, v in arcs: out[u].append(v)
    k = max(len(x) for x in out)
    Z = [[0] * k for _ in range(n + 1)]
    for i in range(1, n + 1):
        s = sorted(out[i], reverse=decreasing)
        Z[i][:len(s)] = s
    return Z, k

def armas_A(n, Z, k):          # kamayish tartibi: eng katta qo'shni = birinchi nolmas element
    P_all = []
    while True:
        v = [0] * (n + 1); w = [0] * (n + 1)
        for i in range(1, n + 1):
            for x in Z[i]:
                if x: v[i] += 1; w[x] += 1
        i = 1; P = [1]; g = False; h = None
        while i != n:
            row = Z[i]; t = 0
            while row[t] == 0: t += 1          # birinchi nolmas
            j = row[t]
            if v[i] > 1 and w[j] > 1: row[t] = 0; g = True
            if v[i] > 1 and w[j] == 1: h = (i, t)
            P.append(j); i = j
        P_all.append(P)
        if h and not g: Z[h[0]][h[1]] = 0
        if not g and h is None: return P_all

def armas_B(n, Z, k):          # o'sish tartibi (ELLPACK): eng katta qo'shni = oxirgi nolmas element
    P_all = []
    while True:
        v = [0] * (n + 1); w = [0] * (n + 1)
        for i in range(1, n + 1):
            for x in Z[i]:
                if x: v[i] += 1; w[x] += 1
        i = 1; P = [1]; g = False; h = None
        while i != n:
            row = Z[i]; t = k - 1
            while row[t] == 0: t -= 1          # oxirgi nolmas
            j = row[t]
            if v[i] > 1 and w[j] > 1: row[t] = 0; g = True
            if v[i] > 1 and w[j] == 1: h = (i, t)
            P.append(j); i = j
        P_all.append(P)
        if h and not g: Z[h[0]][h[1]] = 0
        if not g and h is None: return P_all

def timeit(f, n, arcs, dec, rep=3):
    best = 1e9
    for _ in range(rep):
        Z, k = build(n, arcs, dec)
        t0 = time.perf_counter(); P = f(n, Z, k); best = min(best, time.perf_counter() - t0)
    return best, P

if __name__ == '__main__':
    n, arcs = sample_arcs(1)
    PA = armas_A(n, *build(n, arcs, True)); PB = armas_B(n, *build(n, arcs, False))
    print('12 tugun, A:', PA); print('12 tugun, B:', PB, '| teng:', PA == PB)
    res = []
    for c in [1, 2, 5, 10, 20, 50, 100, 200, 400]:
        n, arcs = sample_arcs(c)
        ta, PA = timeit(armas_A, n, arcs, True); tb, PB = timeit(armas_B, n, arcs, False)
        res.append(dict(c=c, n=n, m=len(arcs), paths=len(PA), tA=ta, tB=tb, same=PA == PB))
        print(res[-1], flush=True)
    json.dump(res, open('vaqt.json', 'w'), indent=1)
