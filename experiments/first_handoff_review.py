"""T-589. Descriptive checks specified in first-handoff-review.md."""
import argparse
from collections import Counter
from pathlib import Path
import sys

import numpy as np
from scipy.stats import binomtest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from first_handoff import EARLIER, cases, report, shape_score


def confusion(rows):
    counts = []
    for y in (1, 0):
        group = [r for r in rows if r[4] == y]
        counts.append([len(group), sum(r[5] == y for r in group),
                       sum(r[6] == y for r in group)])
    return np.array(counts)


def uncertainty(rows, files, day):
    table = np.stack([confusion([r for r in rows if r[0] == name]) for name in files])
    totals = table.sum(axis=0)
    for method in (1, 2):
        k, n = map(int, totals[1, [method, 0]])
        ci = binomtest(k, n).proportion_ci(method="exact")
        print("repeat iid illustration", method, k, n, round(ci.low, 6), round(ci.high, 6))
    rng = np.random.default_rng(589+day)
    idx = rng.integers(len(files), size=(50000, len(files)))
    counts = table[idx].sum(axis=1)
    valid = counts[(counts[:, :, 0] > 0).all(axis=1)]
    ba = (valid[:, :, 1:]/valid[:, :, :1]).mean(axis=1)
    print("bootstrap files", len(files), "valid", len(valid), "invalid", len(counts)-len(valid))
    for label, v in zip(("shape", "level", "shape-level"), (ba[:, 0], ba[:, 1], ba[:, 0]-ba[:, 1])):
        print(label, "percentiles", np.percentile(100*v, [2.5, 97.5]))
    for name, block in zip(files, table):
        leave = totals-block
        print("omit", name, "removed switches repeats", *block[:, 0],
              "remaining BA %", 100*(leave[:, 1:]/leave[:, :1]).mean(axis=0))


def diagnostics(rows, files, audit):
    slots = Counter((r[0], i) for r in rows for i in r[1:4])
    print("slots distinct used>=3", sum(slots.values()), len(slots),
          sum(n >= 3 for n in slots.values()))
    for label, cols in (("slots", (1, 2, 3)), ("targets", (1,))):
        z = [audit[r[0], r[i]] for r in rows for i in cols]
        print(label, "median log peak gap", np.median([true-early for _, true, early, _ in z]),
              "near displaced", sum(v[3] for v in z), len(z))
    affected = [(r[0], r[1], [i for i in r[1:4] if audit[r[0], i][3]]) for r in rows]
    print("displaced triples near marks", [r for r in affected if r[2]])
    swap = {}
    for name in files:
        order = sorted((audit[key][1], key) for key in slots if key[0] == name)
        i = 0
        while i+1 < len(order):
            a, left = order[i]
            b, right = order[i+1]
            if b-a <= np.log(1.25):
                swap[left], swap[right] = right, left
                i += 2
            else:
                i += 1
    assert all(k != v and swap[v] == k for k, v in swap.items())
    print("distinct shapes moved", len(swap), "of", len(slots))
    flags, louder = [], 0
    for r in rows:
        keys = [(r[0], j) for j in r[1:4]]
        t, zero, one = [audit[k][1] for k in keys]
        louder += int(one > zero)
        previous = r[11] ^ r[4]
        middle = (zero+one)/2
        midpoint = previous if t == middle else int(t > middle)
        x, a, b = [audit[swap.get(k, k)][0] for k in keys]
        d = shape_score(x, b)-shape_score(x, a)
        decoy = previous if d == 0 else int(d > 0)
        flags.append((r[4], midpoint ^ previous, decoy ^ previous, r[5], r[6],
                      int(all(k in swap for k in keys))))
    print("louder reference 1", louder, len(rows))
    for label, subset in (("all", flags), ("all slots moved", [r for r in flags if r[-1]])):
        den = [sum(r[0] == y for r in subset) for y in (1, 0)]
        if min(den):
            ok = [[sum(r[0] == y and r[j] == y for r in subset) for j in range(1, 5)]
                  for y in (1, 0)]
            print(label, "midpoint decoy shape level", den, ok,
                  "BA %", 100*(np.array(ok)/np.array(den)[:, None]).mean(axis=0))
        else:
            print(label, "undefined", den)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    args = parser.parse_args()
    original = set()
    for mode in ("focal", "intensity", "masked"):
        flow, audit = Counter(), {}
        records = list(cases(args.root, flow, mode, audit))
        print(mode, dict(flow))
        for tag, day in (("sw140", 20), ("sw143", 23)):
            rows = [r for r in records if r[0].startswith(tag)]
            files = sorted({r[0] for r in rows})
            report(f"{mode} May {day}", rows)
            if mode == "focal":
                original.update(r[:2] for r in rows)
                outside = [r for r in rows if EARLIER.get(r[0], set()).isdisjoint(r[1:4])]
                table = confusion(outside)
                print("outside #587 shape level %", 100*(table[:, 1:]/table[:, :1]).mean(axis=0))
                uncertainty(rows, files, day)
                diagnostics(rows, files, audit)
            else:
                print("files", len(files), "targets also in original",
                      sum(r[:2] in original for r in rows))


if __name__ == "__main__":
    main()
