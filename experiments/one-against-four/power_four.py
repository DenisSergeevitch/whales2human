#!/usr/bin/env python3
"""How likely is each step of plan.md to hold, if the new recordings are like the known ones?

    python3 power_four.py known hours.csv > power.txt

RUNS times the days of each known recorder are drawn anew, as many recordings for each place as hours.csv has, and the rule of plan.md is asked. Ranges inside a run come from 300 draws. For step 4 also with half of the effect: half of the days get the weather of another day of the recorder.
"""
import csv, sys
from collections import Counter, defaultdict
import numpy as np
import count_four as c

RUNS, DRAWS = 400, 300


def main(folder, hours):
    d = c.Tables(folder); want = Counter(c.place(r) for r in csv.DictReader(open(hours))); by = defaultdict(lambda: defaultdict(list)); g = np.random.default_rng(3); passed = Counter()
    for r in d.recordings: by[c.place(r)][c.day(r)].append(c.rec(r))
    H, T, B, Q, F, W = (c.group(v, c.rec) for v in (c.halves(d, "2"), [r for r in c.true_lines(d) if c.place(r) in c.ASKED], [r for r in c.true_lines(d, late=True) if c.place(r) in c.ASKED], d.cleaned, d.four, [r for r in c.distances(d) if c.place(r) in c.ASKED])); sea = c.sea(d, "height"); S = defaultdict(list); [S[q[0]].append(q) for q in sea]; new_days = Counter()
    for r in csv.DictReader(open(hours)): new_days[c.place(r), r["stamp"][:8]] += 1
    per = {p: len({k[1] for k in new_days if k[0] == p}) for p in want}; old = {p: len(v) for p, v in by.items()}
    for run in range(RUNS):
        days = [(p, i, v) for p, V in by.items() for K in [list(V.values())] for i in range(per[p]) for v in [K[g.integers(len(K))]]]
        def take(X): return [dict(r, recorder=r["recorder"], stamp=f"{i:08d}{r['stamp'][8:]}") for p, i, v in days for k in v for r in X.get(k, [])]
        s = lambda X, hit, cases: c.share(take(X), hit, cases, DRAWS); of = c.of; one = lambda r: 1
        a, b, w = s(H, of("turned"), of("lines")), s(T, of("yes"), one), s(B, of("yes"), one); passed["1 false lines"] += a[0] <= c.FALSE and a[2] <= c.FALSE_HIGH; passed["1 true lines"] += b[0] >= c.TRUE and b[1] >= c.TRUE_LOW and w[0] <= c.WRONG
        L, late, more, lost, loud, faint = s(Q, of("lines_new"), of("lines")), s(Q, of("lines_late"), of("lines")), s(Q, lambda r: float(r["echoes_new"]) - float(r["echoes_faint"]), of("echoes")), s(Q, of("straight_new"), of("straight")), s(Q, of("loud_in_stay"), of("loud_in")), s(Q, of("faint_in_stay"), of("faint_in"))
        q = dict(lines=L[0] >= c.GONE and L[1] >= c.GONE_LOW and late[0] <= c.LATE, echoes=more[1] > 0, lost=lost[0] <= c.LOST and lost[2] <= c.LOST_HIGH, loud=loud[0] >= c.LOUD, faint=faint[0] >= c.FAINT)
        for k, v in q.items(): passed["2 " + k] += v
        passed["2 all"] += all(q.values()); e = c.far(take(W), DRAWS); passed["3 distance"] += e[1] > 0 and c.NEAR[0] <= e[3] <= c.NEAR[1]
        V = take(F); u, h = c.share(V, of("within_1"), of("straight_after"), 2), c.share(V, of("straight_after"), of("straight"), 2); passed["all four"] += u[0] >= c.SAME and h[0] >= c.HEARD
        for name, keep in (("4 waves", 1.), ("4 waves, half the effect", .5)):
            D = []
            for p, v in S.items():
                n = max(2, round(len(v) * per[p[:3]] / old[p[:3]])); i = g.integers(0, len(v), n); j = np.where(g.random(n) < keep, i, g.integers(0, len(v), n)); D += [(p, v[x][1], v[y][2]) for x, y in zip(i, j)]
            r, chance = c.waves(D, 1000); passed[name] += r > 0 and chance <= c.CHANCE
    print(f"{RUNS} draws from the known season, days of the new one: " + ", ".join(f"{p} {n}" for p, n in sorted(per.items())))
    for k, v in sorted(passed.items()): print(f"{k}: holds in {100 * v / RUNS:.0f} of 100")


if __name__ == "__main__": main(*sys.argv[1:])
