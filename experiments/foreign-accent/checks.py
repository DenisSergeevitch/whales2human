"""Looks after the score, none planned. checks.py FILE"""
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import score as s


def specific(calls, found):
    """Each day's lean towards the neighbour minus its mean lean towards clans never recorded at that place in that year."""
    here = defaultdict(set)
    for k in calls.days:
        here[k[0].year, k[2]].add(k[1])
    keep, value, target = [], [], []
    for c in found:
        absent = [z for z in calls.clans if z not in here[c[3]]]
        own, mine, theirs = calls.profile(c[0][1], c[3]), calls.count[c[0]], sum(calls.count[y] for y in c[4])
        if absent and own is not None and calls.profile(c[1], c[3]) is not None:
            ratio = np.log(calls.profile(c[1], c[3]) / own) - np.mean([np.log(calls.profile(z, c[3]) / own) for z in absent], 0)
            keep.append(c)
            value.append(mine @ ratio / mine.sum())
            target.append(theirs @ ratio / theirs.sum())
    return keep, np.array(value), np.array(target)


def main():
    calls = s.Calls(s.read(sys.argv[1]))
    keep, value, target = s.lean(calls, s.cases(calls))
    print("smallest day", min(map(len, calls.days.values())), "codas")
    # 1. The same day's lean towards clans absent that year, taken off its lean towards the neighbour
    for days in (7, 3, 14):
        got = specific(calls, s.cases(calls, days))
        s.show(f"neighbour minus absent clans, {days} days", s.result(*got))
        if days == 7:
            print("   without one place-year:", {f"{b} {a}": f"{v:+.0%}" for (a, b), v in s.leave_out(*got).items()})
            for lo, hi in ((1, 2), (3, 4), (5, 7)):
                part = [i for i, c in enumerate(got[0]) if lo <= min(abs((c[0][0] - y[0]).days) for y in c[4]) <= hi]
                s.show(f"   nearest neighbour day {lo}-{hi} days away", s.result([got[0][i] for i in part], got[1][part], got[2][part]))
    # 2. Without the largest place-year, and one case for each day
    part = [i for i, c in enumerate(keep) if c[3] != (1985, "GAL")]
    s.show("without the Galapagos 1985", s.result([keep[i] for i in part], value[part], target[part]))
    # 3. Only the clicks count as the form, so the authors' types play no part
    rows = [r[:5] + ((r[5][0],),) for r in s.read(sys.argv[1])]
    short = s.Calls(rows)
    s.show("form is the number of clicks alone", s.result(*s.lean(short, s.cases(short))))
    # 4. Days of twenty codas (the smallest day has twelve)
    for n in (20,):
        s.CODAS = n
        some = s.Calls(s.read(sys.argv[1]))
        s.show(f"days with {n} or more codas", s.result(*s.lean(some, s.cases(some))))
    s.CODAS = 10
    # 5. The days that lean most
    order = np.argsort(-(value / target))
    print("largest leans, share of the way to the neighbour's own codas:")
    for i in list(order[:6]):
        c = keep[i]
        print(f"   {c[0][0]} {c[0][2]} {c[0][1]} towards {c[1]}, {'after' if c[2] > 0 else 'before'}, {int(calls.count[c[0]].sum())} codas, lean {value[i]:+.2f} (neighbour {target[i]:+.2f})")


if __name__ == "__main__":
    main()
