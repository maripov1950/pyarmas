"""real_olchov.py: real Python funksiyalari boshqaruv oqimi graflarida jipslashtirilgan matritsa o'lchovlari."""
import ast, glob, os, sys, sysconfig, json, statistics as st
import pycov2
def compact(Es, n):
    out = {i: [] for i in range(1, n + 1)}
    for u, v in Es: out[u].append(v)
    k = max(len(x) for x in out.values())
    Z = [sorted(out[i], reverse=True) + [0] * (k - len(out[i])) for i in range(1, n + 1)]
    return Z, k
def dense(Es, n):
    A = [[0] * n for _ in range(n)]
    for u, v in Es: A[u - 1][v - 1] = 1
    return A
def back(Z, n):
    A = [[0] * n for _ in range(n)]
    for i, row in enumerate(Z):
        for x in row:
            if x: A[i][x - 1] = 1
    return A
def run(roots, label, rec=True):
    rows = []; err = tot = bad = 0
    for root in roots:
        for f in (sorted(glob.glob(os.path.join(root, '**/*.py'), recursive=True)) if rec else sorted(glob.glob(os.path.join(root, '*.py')))):
            try: tree = ast.parse(open(f, encoding='utf-8').read())
            except Exception: continue
            for fn in ast.walk(tree):
                if not isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef)): continue
                tot += 1
                try:
                    info = {}; lab, E, a, b = pycov2.build(fn, info); N, Es, L, tg = pycov2.normalise(lab, E, a, b, info)
                except Exception: err += 1; continue
                if N < 3: continue
                Z, k = compact(Es, N); m = len(Es)
                ok = (back(Z, N) == dense(Es, N)) and all(Z[i][j] > Z[i][j + 1] or Z[i][j + 1] == 0 for i in range(N) for j in range(k - 1))
                bad += (not ok)
                rows.append(dict(n=N, m=m, k=k, ok=ok))
    n = len(rows); K = [r['k'] for r in rows]
    comp = sum(r['n'] * r['k'] for r in rows); csr = sum(r['m'] + r['n'] + 1 for r in rows); dns = sum(r['n'] ** 2 for r in rows)
    smaller = sum(1 for r in rows if r['n'] * r['k'] < r['m'] + r['n'] + 1)
    res = dict(label=label, funksiyalar=tot, build_xato=err, graflar=n, round_trip_xato=bad, k_max=max(K), k_o_rtacha=round(st.mean(K), 3),
               k_le2=sum(1 for x in K if x <= 2), n_median=st.median(r['n'] for r in rows), n_max=max(r['n'] for r in rows),
               compact_cells=comp, csr_cells=csr, dense_cells=dns, compact_csr_nisbat=round(comp / csr, 3), compact_dense_nisbat=round(comp / dns, 5),
               compact_kichik_funksiya=smaller, k_taqsimot={x: K.count(x) for x in sorted(set(K))})
    print(json.dumps(res, ensure_ascii=False)); return res
if __name__ == '__main__':
    out = [run([sysconfig.get_paths()['stdlib']], 'stdlib')]
    json.dump(out, open('real_olchov.json', 'w'), indent=1)
