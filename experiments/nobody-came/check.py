#!/usr/bin/env python3
"""Second look at the bench. Needs numpy for the first command, the standard library for the second.

  python3 -I check.py PROGRAMS INPUTS clear      are moved arrivals clear of real ones, at the old hour of the day, and in bunches? Distances counted here, not by the pages' programs
  python3 -I check.py tables OUT.csv...          the planned table again, written apart from bench.py
"""
import csv, math, os, statistics as st, sys, types


def clear():
    import numpy as np
    here = os.path.dirname(os.path.abspath(__file__)); b = types.ModuleType('bench'); b.__file__ = os.path.join(here, 'bench.py'); exec(compile(open(b.__file__).read(), b.__file__, 'exec'), b.__dict__)
    I = dict(l.rstrip('\n').split(' ', 1) for l in open(sys.argv[2])); keep = {}; plain = b.convoy
    def spy(groups, *a, **k): T = plain(groups, *a, **k); keep.setdefault('T', (groups, T)); return T
    b.convoy = spy
    for name, C in b.PAGES.items():
        p = C(sys.argv[1], I)
        if name == 'T-2752': real, need = [np.flatnonzero(p.v > 0)], 36
        if name == 'T-2769': real, need = [np.flatnonzero(p.D['p'] > 0)], 15
        if name == 'T-2672': real, need = [np.flatnonzero(p.D.kw[k]) for k in p.sites], 12
        if name == 'T-2706': real, need = [p.D[k]['all'] for k in p.keys], 24
        if name == 'T-2757': real, need = [np.flatnonzero(p.H.boat | p.H.ua)], 4
        if name == 'T-2774': real, need = [np.flatnonzero(p.cal.inside[j]) for j in range(7)], 72
        if name == 'T-2777': real, need = [np.flatnonzero(v) for v in p.V], 0
        for fam in p.family:
            near, hours, rest, gap0, gap1 = [], set(), [], [], []
            for i in range(3):
                keep.clear(); p.world(np.random.default_rng([9, i]), fam); (groups, T) = keep['T']
                for (a, _), t, r in zip(groups, T, real):
                    if not len(t): continue
                    k = np.searchsorted(r, t[:, 1]); before = np.where(k > 0, t[:, 1] - r[np.maximum(k - 1, 0)], 10 ** 9); k2 = np.searchsorted(r, t[:, 2]); after = np.where(k2 < len(r), r[np.minimum(k2, len(r) - 1)] - t[:, 2], 10 ** 9)
                    near.append((before if name == 'T-2777' else np.minimum(before, after)).min()); hours |= set(((t[:, 1] - a[t[:, 0]]) % p.per).tolist()); gap0 += np.diff(np.sort(a)).tolist(); gap1 += np.diff(np.sort(t[:, 1])).tolist()
            week = 7 * p.per; print(f'{name} {fam:4s}: nearest real arrival {min(near)} steps away (more than {need} wanted), change of the hour of the day {sorted(hours)}; next arrival within a week, real {np.mean(np.array(gap0) < week):.2f}, moved {np.mean(np.array(gap1) < week):.2f}', flush=True)


def tables():
    R = [r for f in sys.argv[2:] for r in csv.DictReader(open(f))]; keys = sorted({(r['page'], r['family']) for r in R if r['family'] != 'real'})
    for p, f in keys:
        q = [r for r in R if (r['page'], r['family']) == (p, f)]; x = [float(r['x']) for r in q]; m = st.fmean(x); real = [r for r in R if r['page'] == p and r['family'] == 'real'][0]; o = float(real['x'])
        k = math.sqrt(st.fmean(float(r['n']) for r in q) / float(real['n'])); far = sum(abs(v - m) * k >= abs(o - m) for v in x)
        print(p, f, len(q), f'mean {100 * m:+.1f} sd {100 * st.pstdev(x):.1f} median {100 * st.median(x):+.1f}; false loss {sum(r["word"] == "loss" for r in q)}, gain {sum(r["word"] == "gain" for r in q)}; range off 0 {sum(float(r["lo"]) > 0 for r in q)} above, {sum(float(r["hi"]) < 0 for r in q)} below; '
              f'mirror {100 * st.fmean(float(r["mir"]) for r in q if r["mir"] != "nan"):+.1f}; as far as the page {(far + 1) / (len(q) + 1):.3f}; loss at least as large {sum(v >= o for v in x)}')


clear() if sys.argv[-1] == 'clear' else tables()
