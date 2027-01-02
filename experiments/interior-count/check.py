"""Independent reader. Integrate each four-bin sum over its inverse time interval."""
import calendar
import csv
import time
from collections import Counter
from pathlib import Path

import numpy as np

E = Path(__file__).resolve().parents[1]


def records(relative):
    with (E / relative).open() as file:
        return list(csv.DictReader(file))


def control(weights, shift, duration, upward):
    # Index i of the first bin in each possible four-bin block.
    end = 5 * np.arange(len(weights)) - shift + (0 if upward else 5)
    widths = np.maximum(0, np.minimum(end, duration - 60) - np.maximum(end-5, 60))
    assert abs(widths.sum() - duration + 120) < 1e-8
    return weights @ widths / widths.sum()


def main():
    lookup = {(v["recording"], v["begin"]): v["gap"] for v in records("near-quiet/rows.csv")}
    weeks = Counter()
    minute = 0
    for r in records("slow-listeners-gulf/cases.csv"):
        if r["who"] == "caller":
            continue
        t = float(r["begin"])
        g = float(lookup[r["recording"], r["begin"]])
        duration = int(r["seconds"])
        assert 60 <= t <= duration - 60
        x = np.array(["0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ".index(c) for c in r["clicks_in_5s"]])
        center = round(t / 5)
        active = x >= 2
        minute += active[center:center+12].sum() - active[center-12:center].sum()
        w = np.convolve(x, [1]*4, "valid")
        a = int(np.ceil(round(t + g + 2.7, 2) / 5))
        b = int(t/5)
        k = calendar.timegm(time.strptime(r["recording"][-16:], "%Y%m%dT%H%M%SZ")) // 604800
        weeks[k] += np.array([w[a], w[b-4], w[b-8],
                              control(w, g + 2.7, duration, True),
                              control(w, -20, duration, False),
                              control(w, -40, duration, False), 1])
    array = np.stack([weeks[k] for k in sorted(weeks)])
    observed = array.sum(axis=0)
    assert len(weeks) == 81 and observed[-1] == 386
    print("Sum P F O cP cF cO n", observed)
    print("Minute change, percentage points", minute * 100 / (12 * observed[-1]))
    # Bootstrap week multiplicities, independently of drawing duplicate rows.
    rng = np.random.default_rng(0)
    copies = np.array([np.bincount(rng.choice(len(array), len(array)), minlength=len(array))
                       for _ in range(50000)])
    p, f, o, cp, cf, co, n = np.vstack([observed, copies @ array]).T
    for label, y in zip(("P/O", "P/F", "F/O"), (p/o/(cp/co), p/f/(cp/cf), f/o/(cf/co))):
        print(label, "percent", np.round(100 * (y[0]-1), 6),
              np.round(100 * (np.quantile(y[1:], [.025, .975])-1), 6))


if __name__ == "__main__":
    main()
