"""An opening has two intervals. Train time guesses on dialogue rows only."""

from collections import Counter
import csv
from decimal import Decimal
from fractions import Fraction

import numpy as np

TAGS = "106a 114b 119a 078a 085a 090a 091b 097a 100b 115b 133b 134a".split()
METHODS = "OUMCLR"
GRID = np.arange(50, 451, dtype=np.int64)


def read_dictionary(path, tags=TAGS):
    seen = set()
    rows = []
    audit = Counter()
    with path.open(newline="") as fh:
        for i, row in enumerate(csv.DictReader(fh), 2):
            tag = row["REC"][2:6]
            audit["total"] += 1
            if tag not in tags:
                audit["other"] += 1
                continue
            a, b, d = (round(Decimal(row[f"ICI{j}"] or "0") * 1_000_000) for j in (1, 2, 3))
            key = tag, Decimal(row["TsTo"]), a, b
            if key in seen:
                audit["duplicate"] += 1
                continue
            seen.add(key)
            if min(a, b) < 25000 or max(a, b) > 500000:
                audit["opening"] += 1
                continue
            audit["retained"] += 1
            audit["voting" if 38000 <= d <= 462000 else "nonvoting"] += 1
            rows.append((i, tag, a, b, d))
    return rows, audit


def coarse(a, b):
    return np.where(10 * a < 9 * b, -1, np.where(9 * a > 10 * b, 1, 0))


def centres(third_us):
    """Row i votes for all centres within 12 ms of its third interval."""
    ok = np.abs(third_us[:, None] - GRID * 1000) <= 12000
    return ok, ok * third_us[:, None]


def rounded(numerator, divisor):
    return max(50, min(450, round(Fraction(int(numerator), int(divisor)))))


class Dictionary:
    def __init__(self, rows):
        self.rows = rows
        self.line = np.array([r[0] for r in rows])
        assert len(rows) and np.all(np.diff(self.line) > 0)
        a, b, d = np.array([r[2:] for r in rows], dtype=np.int64).T
        self.logs = np.log(np.column_stack((a, b, a + b)) / 1000)
        self.classes = coarse(a, b)
        self.sorted = np.sort(self.logs[:, :2], axis=1)
        self.votes, self.mass = centres(d)

    def distances(self, a, b, rate):
        x, y, s = np.log(np.array([a, b, a + b]) / rate)
        i, j, m = self.logs.T
        u, v = self.sorted.T
        span = (m - s) ** 2
        return {
            "O": (i - x) ** 2 + (j - y) ** 2,
            "U": (u - min(x, y)) ** 2 + (v - max(x, y)) ** 2,
            "M": span,
            "C": np.where(self.classes == coarse(a, b), span, np.inf),
            "L": (j - y) ** 2,
        }

    def guess(self, distance, fallback):
        idx = np.argsort(distance, kind="stable")[:40]
        idx = idx[np.isfinite(distance[idx])]
        count = self.votes[idx].sum(axis=0)
        best = int(count.max())
        if not best:
            return fallback, 0
        total = self.mass[idx].sum(axis=0)
        winners = np.flatnonzero(count == best)
        err = np.abs(GRID[winners] * (1000 * best) - total[winners])
        return int(GRID[winners[np.argmin(err)]]), best

    def forecast(self, a, b, rate):
        """a, b in samples. rate in samples per ms. Nothing from the future."""
        fallback = rounded(a + b, 2 * rate)
        ds = self.distances(a, b, rate)
        f = {m: self.guess(d, fallback) for m, d in ds.items()}
        f["R"] = rounded(b, rate), -1
        return f
