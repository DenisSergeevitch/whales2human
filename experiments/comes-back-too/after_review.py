"""Checks made AFTER the score and after two reviews, with the planned program.  python3 -I after_review.py FILE   (needs numpy, uses comeback.py)"""
import sys, os, importlib.util, collections as C
import numpy as np
sp = importlib.util.spec_from_file_location('comeback', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'comeback.py'))
c = importlib.util.module_from_spec(sp); sp.loader.exec_module(c)
W2 = {k: c.WINDOWS[k] for k in ('days', 'years')}
code_order = c.source
def plan_order(s):                       # rule 3 as listed in the plan: a remark that names DBUAC and a person counts as DBUAC, unless the person is Steiner
    t = s.lower(); return 'steiner' if 'steiner' in t else 'dbuac' if 'dbuac' in t else code_order(s)

def compare(X, lo, hi, kind, share, sign=1):
    """near and far share with the plan's weights; share(a, b, d, days) gives a number or None"""
    out = []
    for d in sorted(X.day):
        v = X.day[d]; L = {a: c.inwin(X.arr[a], d, lo, hi, sign) for a in sorted(v)}; V = sum(bool(l) for l in L.values())
        for a in sorted(v):
            if not L[a]: continue
            sh = {'near': [], 'far': []}
            for b in sorted(v):
                q = kind(a, b, d) if b != a else None
                if q in sh: sh[q].append(share(a, b, d, L[a]))
            sh = {q: [x for x in u if x is not None] for q, u in sh.items()}
            if sh['near'] and sh['far']: out.append((d, a, np.mean(sh['near']), np.mean(sh['far']), 1/V))
    return out

for lab, order in (('A. sources read in the order of the program (DBUAC last), the planned score', code_order), ('B. sources read in the order of the plan (DBUAC second)', plan_order)):
    c.source = order; rows = c.read(sys.argv[1]); X = c.Data(rows); fam = c.families(X); rng = np.random.default_rng(6)
    print('=====', lab); print('rows by source', dict(sorted(C.Counter(r[4] for r in rows).items())))
    c.show(c.rule(X, 10000, 4999))
    def line(t, r, digits=1):
        s, n, f = c.estimate(r); q = c.interval(r, fam, 10000, rng, c.LEVEL)
        print(f'{t}: {len(r)} cases, {len({x[0] for x in r})} dates, near {100*n:.1f}, far {100*f:.1f}, {100*s:+.1f} ({100*q[0]:+.1f} to {100*q[1]:+.1f})')
    K = {}; near = C.defaultdict(set)
    for d, v in X.day.items():
        for a in v:
            for b in v:
                if a != b:
                    k = X.kind(v[a], v[b]); K[a, b, d] = k
                    if k == 'near': near[a, b].add(d)
    kind = lambda a, b, d: K[a, b, d]; same = lambda a, b, d, L: np.mean([e in X.dates[b] for e in L])
    def side(a, b, e):                   # True side by side, False not, None if one of them has no place and time that day
        u, w = X.day.get(e, {}).get(a), X.day.get(e, {}).get(b)
        return None if not u or not w else any(abs(x[0]-y[0]) <= c.NEAR_H and c.km(x[1], y[1]) <= c.NEAR_KM for x in u for y in w)
    print('--- all figures below in points, ranges 97.5%')
    for k, (lo, hi) in W2.items():
        print('==', k); r = compare(X, lo, hi, kind, same); line('photographed on the same date (planned)', r)
        def own(a, b, d, L):             # rule 11 to the letter: no later day of A is dropped, no days without A counts as zero
            s, i = X.day[d][a][0][2:4]; O = [e for e in c.inwin(X.eff[s, i], d, lo, hi, 1) if e not in X.dates[a]]
            return same(a, b, d, L)-(np.mean([e in X.dates[b] for e in O]) if O else 0)
        line('beyond own rate, no later day dropped', compare(X, lo, hi, kind, own))
        line('photographed SIDE BY SIDE again', compare(X, lo, hi, kind, lambda a, b, d, L: np.mean([side(a, b, e) is True for e in L])))
        def given(a, b, d, L):
            q = [side(a, b, e) for e in L if e in X.dates[b]]; return (sum(x is True for x in q), sum(x is not None for x in q))
        z = []                           # pooled over the near (far) whales of a case: of the days on which both have a place, how many side by side
        for d in sorted(X.day):
            v = X.day[d]; L = {a: c.inwin(X.arr[a], d, lo, hi, 1) for a in sorted(v)}; V = sum(bool(l) for l in L.values())
            for a in sorted(v):
                t = {q: np.sum([given(a, b, d, L[a]) for b in v if b != a and K[a, b, d] == q] or [(0, 0)], 0) for q in ('near', 'far')}
                if t['near'][1] and t['far'][1]: z.append((d, a, t['near'][0]/t['near'][1], t['far'][0]/t['far'][1], 1/V))
        line('days on which both have a place: side by side', z)
        hit = {q: 0 for q in ('near', 'far')}
        for x in r:
            for q, j in (('near', 2), ('far', 3)): hit[q] += x[j] > 0
        print('cases in which any near whale comes again', hit['near'], ', any far whale', hit['far'], 'of', len(r))
        cf = C.Counter(fam(x[1]) for x in r); print('cases in the three largest families', sum(n for _, n in cf.most_common(3)), 'of', len(r), '| least difference with one family left out %+.1f' % (100*min(c.estimate([x for x in r if fam(x[1]) != f])[0] for f in cf)))
        # how much of the mirror in time is the same meetings counted from the other end
        n = b4 = 0
        for d, v in X.day.items():
            for a in v:
                ks = {K[a, b, d] for b in v if b != a}
                if not {'near', 'far'} <= ks: continue
                for b in v:
                    if b != a and K[a, b, d] == 'near':
                        for e in c.inwin(X.arr[a], d, lo, hi, -1):
                            if e in X.dates[b]: n += 1; b4 += min(near[a, b]) <= e
        print('mirror: earlier days with A and a near whale', n, ', of them on or after a day on which the two had been near each other', b4)
        def first(a, b, d):              # a pair counts as near only on its first day on record as near, as far only if never near up to then
            q = K[a, b, d]; m = min(near[a, b]) if near.get((a, b)) else 10**9
            return q if (q == 'near' and m == d) or (q == 'far' and m > d) else None
        line('first recorded meeting only, later days', compare(X, lo, hi, first, same)); line('first recorded meeting only, earlier days', compare(X, lo, hi, first, same, -1))
        N = F = 0
        for x in r:
            for b in X.day[x[0]]:
                if b != x[1] and K[x[1], b, x[0]] == 'far': N += 1; F += fam(b) == fam(x[1])
        print('far whales of the same family as A', F, 'of', N)
        line('without far whales of the family of A (families use later days too)', compare(X, lo, hi, lambda a, b, d: None if K[a, b, d] == 'far' and fam(a) == fam(b) else K[a, b, d], same))
