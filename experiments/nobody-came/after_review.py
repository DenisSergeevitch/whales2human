#!/usr/bin/env python3
"""Checks asked for by @siriusfreak in the review of the plan, run after the score. bench.py is unchanged.

  python3 -I after_review.py PROGRAMS INPUTS results/tables quick     1 to 3
  python3 -I after_review.py PROGRAMS INPUTS results/tables slow      4

1. Holm's correction by program   2. T-2777 without its hand-set factor of 3.5%   3. The planted loss with moved arrivals marked as visits (T-2752, T-2706)
4. Made-up whales with a much longer memory: the good and poor times last about seven weeks instead of ten days, and bouts are three times as long
"""
import csv, math, os, sys, types
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); b = types.ModuleType('bench'); b.__file__ = os.path.join(here, 'bench.py'); exec(compile(open(b.__file__).read(), b.__file__, 'exec'), b.__dict__)
P, T = sys.argv[1], sys.argv[3]; I = dict(l.rstrip('\n').split(' ', 1) for l in open(sys.argv[2])); S = lambda p, f, i: np.random.default_rng(b.seed(p, f, i))


def far(p, fam):
    q = list(csv.DictReader(open(os.path.join(T, f'{p}-{fam}.csv')))); n = float(next(r for r in csv.DictReader(open(os.path.join(T, f'{p}-days.csv'))) if r['family'] == 'real')['n']); q = [r for r in q if r['family'] == fam]
    x = np.array([float(r['x']) for r in q]); d = (x - x.mean()) * math.sqrt(np.mean([float(r['n']) for r in q]) / n); return (1 + np.sum(abs(d) >= abs(b.PRINTED[p] - x.mean()))) / (1 + len(d))


if sys.argv[4] == 'quick':
    print('1. Larger share of the sets, and after Holm over seven pages'); s = sorted((max(far(p, f) for f in b.PAGES[p].family), p) for p in b.PAGES); top = 0
    for i, (v, p) in enumerate(s): top = max(top, min(1, v * (7 - i))); print(f'   {p}: {v:.4f} -> {top:.3f}')
    print('2. T-2777 with its factor set to 1'); g = b.Azores(P, I); g.m.ZERO = 1.; r = g.real(np.random.default_rng(1)); print(f"   real arrivals: {r['word']}, missing {r['x']:+.3f} ({r['lo']:+.3f} to {r['hi']:+.3f}), mirror {r['mir']:+.3f}")
    for fam in ('days', 'year'): print(f'   {fam}:', b.line('T-2777', [g.world(S('T-2777', fam, i), fam)[0] for i in range(400)], r['x'], r['n']), flush=True)
    print('3. One tenth taken away, moved arrivals marked as visits, 100 tables')
    g = b.Pilot(P, I); m = g.m; Z = []
    for i in range(100):
        rng = S('T-2752', 'plant', i); t = g.place(rng, 'days'); c, v = g.c.copy(), g.v.copy()
        for _, x, y in t: k = np.arange(x, min(g.n, y + 1 + m.W1)); c[k] *= rng.random(len(k)) >= .10; v[[x, y]] = 1
        A = m.table({'MC': dict(c=c, dep=g.q['dep'], v={g.kind: v}, vis=(t[:, 1], t[:, 2]))}, g.kind)[0]; w = m.verdict(A, rng, 1000); Z.append(g.res((A[:, 2] == 1).sum(), (A[:, 2] == -1).sum(), w[1], w[2], w[3], w[4], g.words[w[0]]))
    print('   T-2752', b.line('T-2752', Z), flush=True)
    g = b.Ships(P, I); plain = g.m.table; g.m.table = lambda D, *a, **k: plain({s: dict(q, new=q['mids']) for s, q in D.items()}, *a, **k); print('   T-2706', b.line('T-2706', [g.world(S('T-2706', 'plant', i), 'plant')[0] for i in range(100)]), flush=True)
else:
    def slow(rng, n, per_day, on=2., off=5.):
        k = n // per_day + 2; z = np.zeros(k); e = rng.standard_normal(k); z[0] = e[0]
        for i in range(1, k): z[i] = .98 * z[i - 1] + .199 * e[i]
        out = np.zeros(n, bool); t = 0; s = False
        while t < n: f = math.exp(.8 * z[t // per_day]); d = max(1, int(rng.exponential((3 * on * f if s else 3 * off / f) * per_day / 24))); out[t:t + d] = s; t += d; s = not s
        return out
    b.bouts = slow; G = {}
    for name, C in b.PAGES.items():
        g = C(P, I)
        for z in range(6):
            g.made(np.random.default_rng([15, z]))
            for fam in g.family:
                q = [g.world(np.random.default_rng([16, z, i]), fam)[0] for i in range(40)]; x = np.array([r['x'] for r in q]); w = np.array([r['word'] for r in q]); G[name, z, fam] = b.grade(name, x, w)
                print(f'{name} {fam:4s} record {z}: missing {x.mean():+.3f} sd {x.std():.3f}, loss {np.mean(w == "loss"):.3f} gain {np.mean(w == "gain"):.3f}, range leaves out 0 {np.mean([(r["lo"] > 0) or (r["hi"] < 0) for r in q]):.3f}, {G[name, z, fam]}', flush=True)
    for z in range(6):
        bad = {p for (p, y, _), v in G.items() if y == z and v == 'biased'}; clean = [p for p in b.PAGES if all(v == 'clean' for (q, y, _), v in G.items() if q == p and y == z)]
        print(f'record {z}: biased {sorted(bad)}, clean {len(clean)}:', 'the design misleads' if len(bad) >= 2 else 'sound' if not bad and len(clean) >= 5 else 'mixed')
