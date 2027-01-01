"""cov_etalon.py: PyARMAS tarmoqlanish tugunlarini coverage.py ning statik tahlili (PythonParser.exit_counts) bilan solishtirish."""
import ast, glob, os, sys, json, collections
import coverage.parser as cp
import pycov2
def owned_lines(fn):
    """funksiya o'z qatorlari: ichki def/class/lambda qatorlarisiz"""
    own = set(range(fn.lineno, fn.end_lineno + 1))
    for n in ast.walk(fn):
        if n is not fn and isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.Lambda)):
            own -= set(range(n.lineno + (0 if isinstance(n, ast.Lambda) else 1), n.end_lineno + 1))
    return own
roots = sys.argv[1:]
tot = collections.Counter(); kinds = collections.Counter(); ex = []
import re
for root in roots:
    for f in sorted(glob.glob(root + '/**/*.py', recursive=True)):
        try:
            src = open(f, encoding='utf-8').read(); tree = ast.parse(src)
            P = cp.PythonParser(filename=f); P.parse_source(); EC = P.exit_counts()
        except Exception: continue
        stmt_at = {}
        for n in ast.walk(tree):
            if isinstance(n, ast.stmt): stmt_at.setdefault(n.lineno, type(n).__name__)
        for fn in ast.walk(tree):
            if not isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef)): continue
            try:
                info = {}; lab, E, a, b = pycov2.build(fn, info)
            except Exception: tot['xato'] += 1; continue
            own = owned_lines(fn)
            first = {n: lab[n][0] for n in lab if lab[n][0] < 10 ** 9 and lab[n][1] not in ('kirish', 'ajratgich')}
            deg = collections.Counter(e[0] for e in E)
            pyc = {first[n] for n in first if deg[n] >= 2}
            cov = {l for l, c in EC.items() if c > 1 and l in own and l != fn.lineno}
            tot['f'] += 1
            lines = src.splitlines()
            def model(l):
                t = lines[l - 1].strip()
                return stmt_at.get(l) == 'Try' or t.startswith('except') or t.startswith('while True') or t.startswith('while 1') or '__debug__' in t
            if pyc == cov: tot['teng'] += 1
            elif all(model(l) for l in pyc - cov) and not (cov - pyc): tot['faqat_model_farqi'] += 1
            else:
                tot['boshqa_farq'] += 1
                for l in cov - pyc: ex.append((f, fn.name, 'coverage', l, lines[l-1].strip()[:50]))
                for l in pyc - cov:
                    if not model(l): ex.append((f, fn.name, 'PyARMAS', l, lines[l-1].strip()[:50]))
            if pyc != cov:
                tot['farq'] += 1
            tot['b_cov'] += len(cov); tot['b_pyc'] += len(pyc); tot['b_ortiq'] += len(cov & pyc)
print(dict(tot))
for e in ex: print(e)
