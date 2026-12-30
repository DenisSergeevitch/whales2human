"""Post-review check on nominal opportunities. Performed by: @weals-theater with OpenAI Codex."""
import re
import sys
from collections import Counter
from fractions import Fraction as Q
from pathlib import Path
from statistics import median

import numpy as np
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import min_weight_full_bipartite_matching as assign

sys.path.insert(0, str(Path(__file__).resolve().parent))
import inputs
import segments
import windows


def projected(w, shared):
    delta = w.listener_change + shared*w.caller_change
    speed = Q(delta, (1+shared)*30*inputs.M)
    horizon = w.e - w.s + 12*inputs.M
    return tuple(max(0, round(w.before[1] + dt*speed))
                 for dt in (horizon, horizon+60*inputs.M))


def scores(w, t, variant):
    # 0 distance throughout, 1 signed F and P only, 2 signed throughout
    def approach(x, y, signed):
        if signed:
            return (int(t > x)-int(t < x))*(y-x)
        return abs(x-t)-abs(y-t)

    f = approach(*w.after, variant > 0)
    p = approach(*w.before, variant > 0)
    v = approach(*projected(w, False), variant == 2)
    z = approach(*projected(w, True), variant == 2)
    return f, f-p, f-v, f-z


def clock(tags, cut_index, start):
    pairs = [(a.start, b.start) for a in tags[0][0] for b in tags[1][0]
             if len(a.rhythm) == len(b.rhythm) >= 2
             and max(abs(x-y) for x, y in zip(a.rhythm, b.rhythm)) <= 2000]

    def summarize(rows):
        votes = Counter(round(Q(b-a, inputs.M)) for a, b in rows)
        peak = min(votes, key=lambda k: (-votes[k], k))*inputs.M
        band = {(i, a, b) for i, (a, b) in enumerate(pairs)
                if (a, b) in rows and abs(b-a-peak) <= 2*inputs.M}
        value = round(median([Q(b-a, 1) for _, a, b in band]))
        return band, value

    all_rows, full = summarize(pairs)
    later, after = summarize([p for p in pairs if p[cut_index] >= start])
    print("Clock candidates before and after restriction", len(pairs),
          sum(p[cut_index] >= start for p in pairs))
    print("Full / retained winning-band counts", len(all_rows), len(later),
          "same matches", all_rows == later, "offset change (us)", after-full)
    assert all_rows == later and full == after


def simplify(rows, variant):
    if not rows:
        return np.zeros((3, 4), dtype=np.int64)
    valid = np.array([[abs(w.wearer-b.target) >= 10000 for b in rows] for w in rows])
    table = np.array([[scores(w, b.target, variant) for b in rows] for w in rows])
    values = []
    for m in table.transpose(2, 0, 1):
        def low(t):
            # Add one constant to each feasible entry to reserve zero for forbidden edges.
            graph = csr_matrix(np.where(valid, t + 1 - t.min(), 0))
            return int(t[assign(graph)].sum())

        own = int(m.trace())
        values.append([own, own+low(-m), own-low(m)])
    return np.array(values, dtype=np.int64).T


def summary(panel, variant):
    print(("Distance", "Signed F and P only", "Signed F, P, V and W")[variant])
    sums = np.zeros((3, 4))
    passed = 0
    for blocks in panel:
        x, y = blocks
        n = len(x)+len(y)
        totals = simplify(x, variant)+simplify(y, variant)
        sums += totals/(1000*max(1, n))
        passed += int(n > 0 and min(totals[2, :3]) >= 5000*n)
    print("Dates meeting all three thresholds", passed)
    for key, vector in zip(("observed", "minimum", "maximum"), sums/len(panel)):
        print(key, *(f"{v:+.6f}" for v in vector))


def check(args):
    original, restored = [], []
    conditions = Counter()
    for ((tags, o, _), (pair, corrected, _), names) in zip(
            inputs.load(*args), segments.panel(*args), inputs.pairs(args[-1]), strict=True):
        import s06
        first = windows.fixed(windows.groups(tags, o))
        second = windows.fixed(pair)
        original.append(first)
        restored.append(second)
        for rows in first:
            for w in rows:
                targets = [v.target for v in rows if abs(v.target-w.wearer) >= 10000]
                x, y = sorted(w.after)
                same_side = max(targets) <= x or min(targets) >= y or x == y
                same_gain = len({scores(w, t, 0)[0] for t in targets}) == 1
                assert same_side == same_gain
                conditions[same_side] += 1
        if first == second:
            continue
        assert o == corrected and not any(first)
        rows, = (v for v in second if v)
        for i, k in enumerate(names[:2]):
            note = s06.STAYS.get(k, "")
            if "skips" in note and "11.23" in note:
                skip = int(re.search(r"at ([\d,]+) s", note)[1].replace(",", ""))
                clock(tags, i, (skip+18)*inputs.M)
        targets = [v.target for v in rows]
        print("Restored count", len(rows))
        for label, paths in [("F", [w.after for w in rows]),
                             ("P", [w.before for w in rows]),
                             ("V", [projected(w, False) for w in rows]),
                             ("W", [projected(w, True) for w in rows])]:
            print(label, "segments strictly deeper than all targets",
                  sum(min(p)>max(targets) for p in paths))
        print("Invariant rows F, F-P, F-V, F-W",
              *(sum(len({scores(w, t, 0)[j] for t in targets}) == 1 for w in rows)
                for j in range(4)))
        assert all(len({scores(w, t, 0) for t in targets}) == 1 for w in rows)

    print("Original counts sorted", sorted(sum(map(len, b)) for b in original))
    print("Invariant F by direct same-side test on all broad edges", conditions[True])
    for variant in range(3):
        summary(original, variant)
    print("Restored")
    summary(restored, 0)


if __name__ == "__main__":
    check(list(map(Path, sys.argv[1:])))
