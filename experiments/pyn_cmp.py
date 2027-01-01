"""pyn_cmp.py: PyARMAS (minimal yo'llar) va Pynguin (DynaMOSA) testlarini bir xil mutantlarda solishtiradi.
Pynguin testlaridagi chaqiruv kirishlari yig'iladi (funksiya o'rniga yozuvchi qo'yiladi), so'ng mutatsion ball hisoblanadi."""
import ast, importlib, importlib.util, inspect, json, os, random, subprocess, sys, tempfile, textwrap, statistics as st
import mutatsiya as M, pycov2
os.environ['PYNGUIN_DANGER_AWARE'] = '1'
TARGET = ['bisect_right', 'colorsys.rgb_to_hsv', 'colorsys.hls_to_rgb', 'colorsys.rgb_to_hls', 'getopt.short_has_arg', 'http.cookiejar.time2isoz', 'shlex.quote']
SEEDS = [1, 2, 3]; TIME = int(os.environ.get('PTIME', 30))

def pynguin_inputs(modname, fname, seed):
    d = tempfile.mkdtemp(dir='/tmp/out/pyn')
    subprocess.run(['pynguin', '--project-path', '/tmp/out', '--module-name', modname, '--output-path', d, '--maximum-search-time', str(TIME),
                    '--seed', str(seed), '--assertion-generation', 'NONE', '--report-dir', d + '/rep'], capture_output=True, text=True, timeout=TIME * 6 + 60)
    tf = [f for f in os.listdir(d) if f.startswith('test_') and f.endswith('.py')]
    if not tf: return []
    rec = []
    mod = importlib.import_module(modname); orig = getattr(mod, fname)
    def wrap(*a, **k): rec.append((a, k)); return orig(*a, **k)
    setattr(mod, fname, wrap)
    spec = importlib.util.spec_from_file_location('gen_%d' % seed, os.path.join(d, tf[0])); g = importlib.util.module_from_spec(spec)
    try: spec.loader.exec_module(g)
    except Exception: pass
    for n in dir(g):
        if n.startswith('test_'):
            try: getattr(g, n)()
            except BaseException: pass
    setattr(mod, fname, orig)
    out = []; seen = set()
    for a, k in rec:
        key = repr((a, sorted(k.items())))
        if key not in seen: seen.add(key); out.append((a, k))
    return out

def analyse(name, fn, pool, rnd):
    t0 = ast.parse(textwrap.dedent(inspect.getsource(fn)))
    for f_ in ast.walk(t0):
        if isinstance(f_, (ast.FunctionDef, ast.AsyncFunctionDef)) and f_.body and isinstance(f_.body[0], ast.Expr) and isinstance(getattr(f_.body[0], 'value', None), ast.Constant) and isinstance(f_.body[0].value.value, str):
            f_.body = f_.body[1:] or [ast.Pass()]
    t0.body[0].decorator_list = []; src = ast.unparse(t0)
    ns0 = dict(fn.__globals__); exec(compile(src, '<orig>', 'exec'), ns0); f0 = ns0[fn.__name__]
    r = pycov2.analyse(src, fn.__name__)
    found = {}
    for idx, a in enumerate(pool):
        tn = M.trace_path(f0, a, r, 0)
        for k, p in enumerate(r['paths']):
            if tn == p: found.setdefault(k, idx)
    suite = sorted(set(found.values()))
    mod = importlib.import_module(fn.__module__)
    ms = M.mutants(ast.parse(src)); masks_fn = []
    for kind, ln, t in ms:
        ns = dict(ns0)
        try: exec(compile(t, '<m>', 'exec'), ns)
        except Exception: continue
        masks_fn.append(ns[fn.__name__])
    def killed(inputs):
        ex = [M.call(f0, a) for a in inputs]
        return sum(1 for fm in masks_fn if any(M.call(fm, a) != e for a, e in zip(inputs, ex)))
    kill_all = killed(pool)           # killable (by the pool)
    arcs = set(r['E'])
    def arc_cov(inputs):
        cov = set()
        for a in inputs:
            p = M.trace_path(f0, a, r, 0)
            cov |= set(zip(p, p[1:]))
        return len(cov & arcs) / len(arcs)
    row = dict(name=name, V=r['V'], k=len(suite), killable=kill_all, pyarmas=killed([pool[i] for i in suite]), pyarmas_arc=arc_cov([pool[i] for i in suite]), pyn=[])
    for s in SEEDS:
        inp = pynguin_inputs(fn.__module__, fn.__name__, s)
        row['pyn'].append(dict(seed=s, tests=len(inp), kill=killed(inp) if inp else 0, arc=arc_cov(inp) if inp else 0.0))
    print(json.dumps(row), flush=True); return row

if __name__ == '__main__':
    os.makedirs('/tmp/out/pyn', exist_ok=True); rnd = random.Random(7); rows = []
    for n in TARGET:
        fn, pool = M.SPEC[n]
        try: rows.append(analyse(n, fn, pool, rnd))
        except Exception as e: print('XATO', n, type(e).__name__, e, flush=True)
    json.dump(rows, open('/tmp/out/pyn_natija.json', 'w'), indent=1)
