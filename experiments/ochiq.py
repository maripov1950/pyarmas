"""ochiq.py: ochiq loyihalar funksiyalarida PyARMAS / ARMAS-MF (6.2 jadvali uslubida)."""
import ast, glob, os, sys, time, json, statistics as st
import pycov2
from tekshir_mf import lp_min
roots = sys.argv[1:] or ['src/%s' % p for p in ['requests', 'flask', 'click', 'jinja2', 'rich', 'tqdm']]
res = {}
for root in roots:
    name = os.path.basename(root); rows = []; err = 0; tot = 0; t0 = time.perf_counter()
    for f in sorted(glob.glob(root + '/**/*.py', recursive=True)):
        try: tree = ast.parse(open(f, encoding='utf-8').read())
        except Exception: continue
        for fn in ast.walk(tree):
            if not isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef)): continue
            tot += 1
            try:
                info = {}; lab, E, a, b = pycov2.build(fn, info); N, Es, L, tg = pycov2.normalise(lab, E, a, b, info)
                V = len(Es) - N + 2
                if V <= 1: rows.append(dict(N=N, V=V, skip=True)); continue
                p0 = [list(p) for p, _ in pycov2.armas(Es, N)]; mf, S = pycov2.minoqim(Es, N, p0)
                cov = pycov2.covers([tuple(p) for p in mf], Es); cert = pycov2.sertifikat(Es, N, S, len(mf))
                row = dict(N=N, V=V, k0=len(p0), k=len(mf), cov=cov, cert=cert, skip=False, Es=Es)
                rows.append(row)
            except Exception as e:
                err += 1
    dt = time.perf_counter() - t0
    br = [r for r in rows if not r['skip']]
    # LP: har beshinchi funksiya + ARMAS != MF bo'lganlar
    lp_n = lp_ok = 0
    for i, r in enumerate(br):
        if i % 5 == 0 or r['k0'] != r['k']:
            lp_n += 1; lp_ok += (lp_min(r['Es'], r['N']) == r['k'])
    out = dict(proyekt=name, jami=tot, xato=err, v1=sum(r['skip'] for r in rows), tahlil=len(br),
               Nmin=min(r['N'] for r in br), Nmax=max(r['N'] for r in br), Nmed=st.median(r['N'] for r in br),
               cov=sum(r['cov'] for r in br), kleV=sum(r['k'] <= r['V'] for r in br), cert=sum(r['cert'] for r in br),
               armas_ne_mf=sum(r['k0'] != r['k'] for r in br), medV=st.median(r['V'] for r in br), maxV=max(r['V'] for r in br),
               kV=sum(r['k'] / r['V'] for r in br) / len(br), lp_n=lp_n, lp_ok=lp_ok, vaqt=dt)
    res[name] = out; print(json.dumps(out))
json.dump(res, open('ochiq_natija.json', 'w'), indent=1)
