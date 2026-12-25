"""The one score. Usage: birth.py Haifa_annotations.csv DominicaCodas.csv REMOTE_DIR"""
import collections
import csv
import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from common import AFTER, LINE, SURFACE, UNIT_A, UNSEEN, birth, boats, check, quick_five, quick_opening, reading, rows_of, share

NAMES = (("quick even five", quick_five), ("quick opening", quick_opening))


def line(name, v):
    n, k, m, lo, hi = v
    return f"{name}: {k} of {n} calls ({m:.1%}, {lo:.1%} to {hi:.1%})"


def unit_a_before(path):
    """calls of unit A from boats, 2005 to 2010. No times, so no blocks."""
    v = collections.defaultdict(list)
    for r in csv.DictReader(open(check(path), encoding="utf-8-sig")):
        if r["Unit"] == "A" and int(r["Date"][-4:]) <= 2010:
            v[r["Date"]].append([float(r[f"ICI{k}"] or 0) for k in range(1, 10)][:int(r["nClicks"]) - 1])
    return v


if __name__ == "__main__":
    rng = np.random.default_rng(20261224)
    recs, broken = birth(sys.argv[1])
    print(sum(map(len, recs.values())), "calls in", len(recs), "recordings;", broken, "rows left out for a gap missing in the middle")
    pick = lambda keys: {k: recs[k] for k in keys}
    control = {}
    old, new = unit_a_before(sys.argv[2]), boats(sys.argv[3], UNIT_A)
    for name, test in NAMES:
        a = [test(g) for v in old.values() for g in v if len(g) >= 4]
        b = {d: [test(g) for n, v in new.items() if UNIT_A[n] == d for _, g in v if len(g) >= 4] for d in sorted(set(UNIT_A.values()))}
        c = [x for v in b.values() for x in v]
        control[name] = np.mean(a + c)
        print(f"unit A on other days, {name}: 2005 to 2010 {sum(a)} of {len(a)} on {len(old)} dates; March 2023 {sum(c)} of {len(c)}, by date " + " ".join(f"{d}:{sum(v)}/{len(v)}" for d, v in b.items()) + f"; together {control[name]:.1%}")
    for name, test in NAMES:
        rows = rows_of(pick(SURFACE), test)
        say, (every, alone) = reading(rows, rng)
        if say == "BELOW" and control[name] < LINE:
            say = "UNDECIDED (unit A hardly makes the call on other days)"
        print(f"\nVOTE, {name}, before the first feeding dive: {say}")
        print("  " + line("all calls", every))
        print("  " + line("calls alone", alone))
        print("  by recording: " + " ".join(f"{k}:{sum(r[0] for r in v)}/{len(v)}" for k in SURFACE if (v := [r for r in rows if r[2] == str(k) or r[2] == k])))
        u = [r for r in rows if r[2] in UNSEEN]
        print("  recordings not among the forecasts of T-237: " + line(name, (len(u), sum(r[0] for r in u), *share([r[0] for r in u], [r[1] for r in u], rng))))
        for word, keys in (("287, may reach into the last 20 min", (287,)), ("288 and 289, may lie on either side", (288, 289)), ("after the first feeding dive", AFTER)):
            w = rows_of(pick(keys), test)
            print(f"  {word}: " + line(name, (len(w), sum(r[0] for r in w), *share([r[0] for r in w], [r[1] for r in w], rng))))
    rows = [(len(g), quick_opening(g)) for k in SURFACE for _, g in recs[k] if len(g) >= 4]
    print("\nquick openings before the first feeding dive by number of clicks:", dict(sorted(collections.Counter(n + 1 for n, q in rows if q).items())))
