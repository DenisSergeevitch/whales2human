"""Made-up births. Only the start times and which rows have five clicks or more are taken from the real table; the gaps are never read here into a result.
Usage: made_up.py Haifa_annotations.csv S19A.csv [trials]"""
import collections
import csv
import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from common import SURFACE, birth, check, quick_five, quick_opening, reading, rows_of

rng = np.random.default_rng(7)
recs, _ = birth(sys.argv[1])
START = {k: [(s, len(g) >= 4) for s, g in recs[k]] for k in SURFACE}
del recs
pool = collections.defaultdict(list)
for r in csv.DictReader(open(check(sys.argv[2]))):
    g = [float(r[f"ICI{k}"] or 0) for k in range(1, 40)][:int(float(r["nClicks"])) - 1]
    if r["Focal"] == "1.0" and len(g) >= 3 and min(g) > 0:
        pool["five" if quick_five(g) else "quick" if quick_opening(g) else "slow" if len(g) >= 4 else "four"].append(g)
one = lambda k: list(pool[k][rng.integers(len(pool[k]))])


def world(p, mix=0.0, broken=0.0):
    """p: true share of quick even fives, in runs. mix: chance that a click of a call is written down in an overlapping call.
    broken: share of calls that are long quick calls cut in two after the fifth click"""
    out = {}
    for k, v in START.items():
        on, calls = rng.random() < p / .6, []
        for s, long in v:
            if rng.random() < .075:                       # runs last 13 calls in the mean, 8 of them quick
                on = rng.random() < p / .6
            if not long:
                calls.append((s, one("four")))
            elif on and rng.random() < .6:
                calls.append((s, one("five")))
            elif rng.random() < broken:
                g = next(g for g in iter(lambda: one("quick"), None) if len(g) >= 9)
                g[:4] = [x * .45 / max(.45, sum(g[:4])) for x in g[:4]]
                calls += [(s, g[:4]), (s + sum(g[:5]), g[5:])]
            else:
                calls.append((s, one("quick" if rng.random() < .15 else "slow")))
        if mix:
            t = [list(s + np.r_[0, np.cumsum(g)]) for s, g in calls]
            new = [list(x) for x in t]
            for i in range(len(t)):
                for j in range(i + 1, min(i + 6, len(t))):
                    for a, b in ((i, j), (j, i)):
                        for x in t[a]:
                            if t[b][0] < x < t[b][-1] and x in new[a] and rng.random() < mix:
                                new[a].remove(x)
                                new[b].append(x)
            calls = [(min(x), list(np.diff(sorted(x)))) for x in new if len(x) >= 2]
        out[k] = sorted(calls, key=lambda c: c[0])
    return out


if __name__ == "__main__":
    trials = int(sys.argv[3]) if len(sys.argv) > 3 else 200
    print({k: len(v) for k, v in pool.items()}, "calls of tagged whales as patterns;", trials, "made-up births a row")
    for name, kw in (("as on tags when not going down, 1.4%", dict(p=.014)), ("the same, 10% of overlapping clicks written to the wrong call", dict(p=.014, mix=.1)),
                     ("the same, 25%", dict(p=.014, mix=.25)), ("the same, 10% long quick calls cut in two", dict(p=.014, broken=.1)),
                     ("on the line, 5%", dict(p=.05)), ("half the share over all calls on tags, 9%", dict(p=.09)), ("the share over all calls on tags, 18%", dict(p=.18)),
                     ("18% and 10% wrong clicks", dict(p=.18, mix=.1))):
        c, m = collections.Counter(), []
        for _ in range(trials):
            say, shown = reading(rows_of(world(**kw), quick_five), rng)
            c[say] += 1
            m.append((shown[0][2], shown[1][2], shown[1][0]))
        a = np.mean(m, 0)
        print(f"{name}: ABOVE {c['ABOVE'] / trials:.0%}, BELOW {c['BELOW'] / trials:.0%}, UNDECIDED {c['UNDECIDED'] / trials:.0%}; mean share {a[0]:.1%} of all, {a[1]:.1%} of {a[2]:.0f} alone", flush=True)
