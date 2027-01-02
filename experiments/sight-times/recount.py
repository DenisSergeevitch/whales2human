"""Alternative calculation with the same primitive columns. Check the inverse problem directly."""
from itertools import combinations
from pathlib import Path
import runpy
import sys
import numpy as np

api = runpy.run_path(str(Path(__file__).with_name("timing.py")))


def minimum(rows):
    # A two-endpoint row cannot contain a third allowed point in its
    # interior. This is interval stabbing. Take the earliest right end.
    picked = []
    for r in sorted(rows, key=max):
        if not picked or picked[-1] not in r:
            picked.append(max(r))
    assert all(r.intersection(picked) for r in rows)
    return len(picked)


def exercise():
    for truth in ([-1, 7, 11], [3, 5, 8], [0, 3, 7, 9], [-2, 4, 17]):
        grid = list(range(0, 11, 2))
        d = [min(abs(p-x) for p in truth) for x in grid]
        opts = api["solve"](grid, d)
        for clauses in (opts, {r for r in opts if min(r) > 0 and max(r) < 10}):
            values = set().union(*clauses)
            assert minimum(clauses) == next(i for i in range(len(values)+1)
                                            if any(all(r.intersection(s) for r in clauses)
                                                   for s in combinations(values, i)))


def audit(times, surface):
    totals = np.zeros(3, dtype=int)
    clocks = {}
    print("tag forced minimum maximum internal candidates")
    for g, (time, dist, shallow) in times.items():
        t, d = (np.rint(v*1000).astype(np.int64) for v in (time, dist))
        # Directly apply each row to all currently possible sites.
        u = np.unique(np.r_[t-d, t+d])
        for x, y in zip(t, d):
            u = u[np.abs(u-x) >= y]
        inside = (u > t[0]+60000) & (u < t[-1]-60000)
        clauses, forced = set(), set()
        for x, y in zip(t, d):
            hit = abs(u-x) == y
            assert hit.any()
            if np.all(inside[hit]):
                r = frozenset(u[hit])
                clauses.add(r)
                if len(r) == 1:
                    forced.update(r)
        tally = [len(forced), minimum(clauses), int(inside.sum())]
        print(g, *tally)
        totals += tally
        if g not in api["FOCUS"]:
            continue
        a = np.arange(-180, 181)
        local = u[:, None]-1000*a
        near = np.zeros(local.shape, dtype=bool)
        for start in t[shallow]:
            near |= (local >= start) & (local < start+60000)
        on = np.zeros_like(near)
        for lo, hi in surface[g]:
            on |= (local >= lo-15000) & (local <= hi+15000)
        feasible = np.ones(len(a), dtype=bool)
        mask = (near & on) | ~inside[:, None]
        for x, y in zip(t, d):
            feasible &= np.any(mask[abs(u-x) == y], axis=0)
        clocks[g] = set(a[feasible].tolist())
        print(g, "clocks", api["span"](clocks[g]))
    print("all", *totals)
    for i in (0, 2):
        a, b = [clocks[g] for g in api["FOCUS"][i:i+2]]
        dif = {k for k in range(-360, 361) if any(x+k in b for x in a)}
        print("differences", len(dif), api["span"](dif))
        assert dif == (set(range(-86, 88)) if not i else set(range(-101, -33)))


if __name__ == "__main__":
    exercise()
    audit(*api["read"](Path(sys.argv[1])))
