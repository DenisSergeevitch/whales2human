"""T-4410. Exploratory after a negative control on the largest date.

Remove each date in turn, refit on the remaining sample at fixed
assignments. These are perturbations, not independent data.
"""
from pathlib import Path
from statistics import mean
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
import direct
import search
import sample as s


def summary(values):
    print("nonpositive, total, min, max",
          sum(v <= 0 for v in values), len(values),
          f"{float(min(values)):+.9f}", f"{float(max(values)):+.9f}")


def delete(rows, names):
    days = sorted({r.day for r in rows})
    changes = []
    for d in days:
        subset = [r for r in rows if r.day != d]
        sub = [v for r, v in zip(rows, names) if r.day != d]
        s.valid(subset, sub, False)
        _, point, _ = s.score(subset, sub)
        changes.append(mean(point.values()))
    summary(changes)


if __name__ == "__main__":
    for key, rows in s.inputs():
        print(key, "original")
        delete(rows, [v.name for v in rows])
        print("pooled")
        _, old = direct.replay(rows, [r.name for r in rows])
        _, new = direct.replay(rows, [0]*len(rows))
        common = set(old) & set(new)
        print("original, pooled gain on common", len(common),
              *(f"{float(direct.average(rows, v, common)[1]):+.9f}" for v in (old, new)))
        for rule in (True, False):
            print(key, "fixed type counts", rule)
            names = search.swaps(rows, rule, original=not rule)
            delete(rows, names)
