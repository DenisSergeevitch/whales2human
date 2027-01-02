"""Checks chosen AFTER the score. python3 -I after.py FILE   (needs numpy, uses comeback.py beside it)"""
import sys, os, importlib.util, collections as C, datetime as D
import numpy as np
sp = importlib.util.spec_from_file_location('comeback', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'comeback.py'))
c = importlib.util.module_from_spec(sp); sp.loader.exec_module(c)
rows = c.read(sys.argv[1]); X = c.Data(rows); fam = c.families(X); rng = np.random.default_rng(5)
W2 = {k: c.WINDOWS[k] for k in ('days', 'years')}
def line(lab, r):
    if len(r) < 5: print(f'{lab}: only {len(r)} cases'); return
    s, n, f = c.estimate(r); q = c.interval(r, fam, 4000, rng, .05)
    print(f'{lab}: {len(r)} cases, {len({x[0] for x in r})} dates, near {n:.3f}, far {f:.3f}, {s:+.3f} ({q[0]:+.3f} to {q[1]:+.3f})')
src = C.defaultdict(set)
for w, d, h, p, s in rows: src[w, d].add(s)
T = c.build(X, W2)
for k in W2:
    r = c.focal(T, k); print(f'\n== {k}'); line('planned', r)
    F = C.Counter(fam(x[1]) for x in r); size = C.Counter(fam(w) for w in X.dates)
    print('families among the cases', len(F), '; cases in the five largest', [v for _, v in F.most_common(5)], '; whales in them', [size[f] for f, _ in F.most_common(5)])
    for i, (f, _) in enumerate(F.most_common(3)): line(f'without family {i+1}', [x for x in r if fam(x[1]) != f])
    top = {f for f, _ in F.most_common(3)}; line('without the three largest', [x for x in r if fam(x[1]) not in top])
    up = dn = eq = 0
    for f in F:
        s = c.estimate([x for x in r if fam(x[1]) == f])[0]; up += s > 0; dn += s < 0; eq += s == 0
    print(f'families with near above far {up}, below {dn}, equal {eq}')
    many = {w for w, v in X.dates.items() if len(v) >= 20}; line('A seen on fewer than 20 dates', [x for x in r if x[1] not in many])
    perA = C.defaultdict(list)
    for x in r: perA[x[1]].append(x)
    print('each whale A counts once: whales %d, near %.3f, far %.3f' % (len(perA), np.mean([np.mean([y[2] for y in v]) for v in perA.values()]), np.mean([np.mean([y[3] for y in v]) for v in perA.values()])))
    for lab, ok in (('Steiner', lambda s: 'steiner' in s), ('DBUAC', lambda s: 'dbuac' in s), ('other sources', lambda s: not s & {'steiner', 'dbuac'})): line('first day from '+lab, [x for x in r if ok(src[x[1], x[0]])])
    for lab, a, b in (('first day to 2013', 0, 2013), ('2014 on', 2014, 3000)): line(lab, [x for x in r if a <= D.date.fromordinal(x[0]).year <= b])
    lo, hi = W2[k]
    # later days on which A was named only by sources other than those of the first day
    def custom(keep, B=lambda b, e: e in X.dates[b], kind=X.kind):
        out = []
        for d in sorted(X.day):
            v = X.day[d]; L = {a: [e for e in c.inwin(X.arr[a], d, lo, hi, 1) if keep(a, d, e)] for a in v}; V = sum(bool(l) for l in L.values())
            for a in sorted(v):
                if not L[a]: continue
                sh = {'near': [], 'far': []}
                for b in v:
                    q = kind(v[a], v[b]) if b != a else None
                    if q in sh: sh[q].append(np.mean([B(b, e) for e in L[a]]))
                if sh['near'] and sh['far']: out.append((d, a, np.mean(sh['near']), np.mean(sh['far']), 1/V))
        return out
    line('later day from another source', custom(lambda a, d, e: not src[a, d] & src[a, e]))
    def dist(a, d, e, km):
        P, Q = X.pos.get((a, d)), X.pos.get((a, e)); return bool(P and Q) and min(c.km(p, q) for p in P for q in Q) >= km
    for z in (15, 25): line(f'A {z} km or more away', custom(lambda a, d, e: dist(a, d, e, z)))
    def kindgap(g0, g1):
        def f(u, v):
            q = X.kind(u, v)
            if q != 'far': return q
            g = min(abs(x[0]-y[0]) for x in u for y in v); return 'far' if g0 <= g < g1 else None
        return f
    for a, b in ((0, 1), (1, 4), (4, 24)): line(f'far whale photographed {a} to {b} h apart', custom(lambda *_: True, kind=kindgap(a, b)))
    # where the two are on the later day, if both have a place then
    n = {'near': C.Counter(), 'far': C.Counter()}
    for d in X.day:
        v = X.day[d]
        for a in v:
            for b in v:
                q = X.kind(v[a], v[b]) if a != b else None
                if q:
                    for e in c.inwin(X.arr[a], d, lo, hi, 1):
                        if e in X.day and a in X.day[e] and b in X.day[e]:
                            u, w = X.day[e][a], X.day[e][b]; near = any(abs(x[0]-y[0]) <= .5 and c.km(x[1], y[1]) <= 3 for x in u for y in w); m = min(c.km(x[1], y[1]) for x in u for y in w)
                            n[q]['side by side' if near else 'under 8 km' if m < 8 else '8 km or more'] += 1
    for q in n: t = sum(n[q].values()); print(f'both seen on the later day with a place, {q} on the first:', {a: f'{b} ({100*b/t:.0f}%)' for a, b in n[q].items()})
    # whales of the same island and season that were not there on the first day
    S = N = 0.0; isl = C.defaultdict(lambda: C.defaultdict(set))
    for w, d, h, p, s in rows: isl[c.island(p[1])][d].add(w)
    for x in r:
        d, a = x[0], x[1]; i = X.day[d][a][0][3]; L = c.inwin(X.arr[a], d, lo, hi, 1)
        O = set().union(*(isl[i].get(d+g, set()) for g in range(-30, 31)))-isl[i][d] if k == 'years' else set().union(*(isl[i].get(d-g, set()) for g in range(1, 31)))-isl[i][d]
        if O: S += x[4]*np.mean([np.mean([e in X.dates[o] for e in L]) for o in O]); N += x[4]
    print('whales named there within 30 days', 'before or after' if k == 'years' else 'before', f'but not on the first day: share seen with A later {S/N:.3f}')
