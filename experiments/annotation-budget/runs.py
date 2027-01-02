"""Count timestamp repeats within runs. Reuse the repository #3864 loader and pins."""

from collections import Counter, defaultdict
from pathlib import Path
import sys
import math

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "adriatic-labels"))
from check import inputs, verify_join  # noqa: E402


def pairs(n):
    return int(n) * (int(n) - 1) // 2


def stats(times, labels, gap, code):
    runs = np.r_[0, np.cumsum(np.diff(times) * 86400 > gap)]
    used = labels > 0
    day = times[used].astype(int)
    key = runs[used]
    selected = labels[used] == code
    k = Counter(key[selected])
    m = Counter(day[selected])
    companions = sum(v for v in k.values() if v >= 2)
    per_day = Counter(day)
    observed = Counter(zip(day[selected], key[selected]))
    possible = Counter(zip(day, key))
    expected = sum(
        pairs(count) * pairs(m[d]) / pairs(per_day[d])
        for (d, _), count in possible.items()
        if count >= 2
    )
    by_day = defaultdict(int)
    for (d, _), count in observed.items():
        by_day[d] += pairs(count)
    # Independent check. Test every pair of exact event indices for an
    # intervening long gap, ignoring the vectorized run identifiers.
    idx = np.flatnonzero(labels == code)
    edges = np.flatnonzero(np.diff(times) * 86400 > gap)
    sizes = np.ones(len(idx), int)
    check_count = 0
    for j, last in enumerate(idx):
        e = edges.searchsorted(last)
        for i, first in enumerate(idx[:j]):
            if e and first <= edges[e - 1]:
                continue
            sizes[j] += 1
            sizes[i] += 1
            check_count += int(math.floor(times[first]) == math.floor(times[last]))
    assert check_count == sum(by_day.values())
    assert sum(sizes > 1) == companions
    assert max(sizes, default=0) == max(k.values(), default=0)
    return [
        len(idx),
        len(k),
        companions,
        max(k.values(), default=0),
        check_count,
        expected,
        len(m),
        max(by_day.values(), default=0),
    ]


def main(root):
    root.mkdir(exist_ok=True, parents=True)
    total = defaultdict(list)
    for period in (1, 2):
        raw, annotations = inputs(root, period)
        times, _, labels, _ = verify_join(raw, annotations, period)
        for gap in (1.5, 0.5, 3.0):
            for code in (4, 6):
                total[gap, code].append(stats(times, labels, gap, code))
    print(
        "gap type period repeats runs companions share max_in_run pairs expected active_days max_day_pairs"
    )
    for (gap, code), values in total.items():
        pooled = [
            (max if i in (3, 7) else sum)(column)
            for i, column in enumerate(zip(*values))
        ]
        for name, (k, r, n, big, obs, e, days, peak) in zip(
            ("01", "02", "both"), values + [pooled]
        ):
            print(
                gap,
                {4: "conflict", 6: "double3"}[code],
                name,
                k,
                r,
                n,
                f"{n / k:.6f}" if k else "NA",
                big,
                obs,
                f"{e:.6f}",
                days,
                peak,
            )


if __name__ == "__main__":
    main(Path(sys.argv[1]))
