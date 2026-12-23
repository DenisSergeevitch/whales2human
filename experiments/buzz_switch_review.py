"""T-578 post hoc support checks. The original analysis stays unchanged."""
from collections import Counter, defaultdict
from math import isfinite
from pathlib import Path
import runpy
import sys

import numpy as np
from scipy.stats import binom, hypergeom

base = runpy.run_path(str(Path(__file__).with_name("buzz_switch.py")))


def coverage(tags, drops):
    stage = defaultdict(list)
    timing = Counter()
    for who, b in tags.items():
        for i, t in enumerate(b.time):
            if not isfinite(b.mark[i]):
                continue
            quiet = i >= 3 and b.mark[i-3:i].sum() == 0
            if quiet:
                early = late = False
                for a, other in tags.items():
                    if a != who:
                        # Both complete 60 s bins have to exist on this grid.
                        early |= t < other.time[1]+1200
                        late |= t >= other.time[-1]+1800
                if early or late:
                    timing["both" if early and late else "early" if early else "late"] += 1
            if who == "255d" or not isfinite(b.depth[i]):
                continue
            if b.depth[i] <= 10:
                stage["covered <=10 m"].append(int(b.mark[i]))
            if i >= 3 and np.isfinite(b.depth[i-3:i+1]).all():
                low = int(b.depth[i] < 100 or b.depth[i-3]-b.depth[i] >= 50)
                stage[".10 state before history"].append(low)
                if quiet:
                    stage[".10 state after history"].append(low)
    assert timing.total() == drops["donor timing"]
    print("donor timing", dict(timing))
    for label, values in sorted(stage.items()):
        print(label, sum(values), "/", len(values))


def violations(a, b):
    return [abs(a.z-b.z) > 100, abs(a.rise-b.rise) > 50,
            abs(a.index-b.index) > 60, a.p != b.p]


def audit(tags):
    rows, drops = base["trials"](tags, False)
    coverage(tags, drops)
    # Denominator audit only. Sensor failure disqualifies 255d as B.
    if "255d" in tags:
        b = tags["255d"]
        observed = b.mark[(b.depth <= 10) & np.isfinite(b.depth) & np.isfinite(b.mark)]
        eligible = [r.y for r in rows if r.b == "255d" and isfinite(r.z) and r.z <= 10]
        print("excluded 255d <=10 m covered, eligible",
              int(observed.sum()), len(observed), sum(eligible), len(eligible))
    pairs = list(base["match"](rows, False))
    shallow = [r.y for r in rows if isfinite(r.p) and r.z <= 10]
    print("eligible <=10 m", sum(shallow), "/", len(shallow))
    print("changes <=5, 5.4, 10 m",
          *(sum(int(a.z <= d) for a, _ in pairs) for d in (5, 5.4, 10)))
    print("failed limits depth rise time state",
          *map(sum, zip(*(violations(a, b) for a, b in pairs))))
    retained, rematched = [], []
    for a, b in pairs:
        if not any(violations(a, b)):
            retained.append((a, b))
        else:
            print("outside", a.b, a.row, b.row, round(abs(a.z-b.z), 3),
                  round(abs(a.rise-b.rise), 3), abs(a.index-b.index), a.p, b.p)
        options = [q for q in rows if not q.changed() and q.b == a.b
                   and isfinite(q.p) and not any(violations(a, q))]
        if options:
            partner = min(options, key=lambda q: (base["distance"](a, q), q.index))
            rematched.append((a, partner))
    for label, subset in [("original", pairs), ("filter", retained), ("rematch", rematched)]:
        print(label, "lost", len(pairs)-len(subset), base["score"](rows, subset))
    print("same retained and rematched row keys",
          [(a.b,a.row,b.row) for a,b in retained] == [(a.b,a.row,b.row) for a,b in rematched])
    # Preserve the original offset grid, including unscored 255d histories.
    seq = defaultdict(list)
    position = {}
    for r in rows:
        position[r.b, r.row] = len(seq[r.b])
        seq[r.b].append(r.y)
    def shifted(q, j):
        return np.roll(seq[q.b], -j)[position[q.b, q.row]]
    differences = [sum(shifted(a, j)-shifted(b, j) for a,b in pairs)
                   for j in range(max(map(len,seq.values())))]
    print("alignment below tied above", *map(int, (
        sum(d < differences[0] for d in differences),
        differences.count(differences[0]), sum(d > differences[0] for d in differences))))


def sensitivity():
    # Illustrations with independent observations. No inference on these trials.
    rate = 4/263
    print("zero at 4/263 and .10, upper 95%", (1-rate)**20, .9**20, 1-.05**(1/20))
    # .20 vs .10 changes loss by .03 - .2*y on each changed row only.
    print("strict improvement and tie at 4/263+.10",
          binom.sf(3, 20, rate+.10), binom.pmf(3, 20, rate+.10))
    for n in (20, 80):
        a, b = np.ogrid[:n+1, :n+1]
        chance = binom.pmf(a, n, .115)*binom.pmf(b, n, .015)
        p = hypergeom.sf(a-1, 2*n, a+b, n)
        print("one-sided Fisher rejection probability at .05", n, chance[p <= .05].sum())


if __name__ == "__main__":
    for index, name in enumerate(("199", "255")):
        print(name)
        audit(base["norway"](Path(sys.argv[1]), index))
    sensitivity()
