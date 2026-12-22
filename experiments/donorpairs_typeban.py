"""Sensitivity of #690 to removing every donor of the target's annotated type."""
from decimal import Decimal
from math import comb, fsum, log2
from functools import lru_cache

from collections import Counter, defaultdict
from datetime import date
from hashlib import sha256
from pathlib import Path
import csv
import sys

import numpy as np


def read(path, pac):
    expected = ("96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf" if pac else
                "7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d")
    if sha256(path.read_bytes()).hexdigest() != expected:
        raise ValueError(path)
    keys = set()
    calls = []
    with path.open(encoding="utf-8-sig") as f:
        for line, r in enumerate(csv.DictReader(f), 2):
            try:
                d = date.fromisoformat(r["date"])
            except ValueError:
                continue
            key = (d, r["grpvar"], r["coda_number"]) if pac else (d, r["codanum"])
            if key in keys:
                raise ValueError(line)
            keys.add(key)
            n = min(30, int(r["nclicks"])-1) if pac else 25
            g = []
            for j in range(1, n+1):
                v = float(r[f"ICI{j}"] or "0")
                if not np.isfinite(v) or v <= 0:
                    break
                g.append(v)
            calls.append((d, np.asarray(g), r))
    return calls


def report(name, days, values, high=False):
    """The first two columns are the reference and proposed score."""
    matrix = np.asarray(values)
    groups = defaultdict(list)
    for i, d in enumerate(days):
        groups[d].append(i)
    a = np.array([matrix[ii].mean(axis=0) for d, ii in sorted(groups.items())])
    means = a.mean(axis=0)
    gain = (a[:, 1]-a[:, 0])*(1 if high else -1)
    n = len(gain)
    draws = np.random.default_rng(3300).choice(gain, size=(10000, n))
    left = (gain.sum()-gain)/(n-1)
    print(name, "n days", len(days), n, "averages", means, "gain", gain.mean(), "ratio",
          gain.mean()/means[0] if means[0] else "na", "CI", np.quantile(draws.mean(axis=1), [.025, .975]),
          "drop", min(left), max(left), "W/T/L", sum(gain>1e-12), sum(abs(gain)<=1e-12), sum(gain < -1e-12))
    return means


@lru_cache(None)
def loss(n, h, k):
    denom = comb(n, k)
    return fsum(comb(h, j)*comb(n-h, k-j)/denom * log2((k+13.5)/(j+.5))
                for j in range(max(0, k+h-n), min(h, k)+1))


def panels(source):
    cells = defaultdict(list)
    for d, g, r in source:
        a, c, label = r["loc"], r["clan_name"], r["coda_type"]
        if len(g) < 4 or c in ("", "#N/A") or not a:
            continue
        v = [Decimal(r["ICI"+str(i)]) for i in range(1, 5)]
        shape = tuple((10*y > 11*x)-(10*y < 9*x) for x, y in zip(v, v[1:]))
        cells[a, c, d.year].append((d, label, shape))
    cells = {k: v for k, v in cells.items() if len(v) >= 20}
    totals, bytype = defaultdict(Counter), defaultdict(Counter)
    for (b, z, t), calls in cells.items():
        for d, name, shape in calls:
            if name in ("", "#N/A"):
                continue
            totals[b, z, t][shape] += 1
            bytype[b, z, t, name][shape] += 1
    records = []
    for (a, c, y), rows in sorted(cells.items()):
        if not any(b == a and z != c and t < y for b, z, t in cells):
            continue
        for label in sorted(set(t for d, t, s in rows)-{"", "#N/A"}):
            hist = defaultdict(dict)
            for (b, z, t), count in totals.items():
                if b != a and t < y:
                    kept = count-bytype[b, z, t, label]
                    if kept.total() >= 20:
                        hist[b, t][z] = kept
            tables = {}
            for key, pool in hist.items():
                if c not in pool or len(pool) < 2:
                    continue
                same = pool[c]
                other = sum([v for z, v in pool.items() if z != c], Counter())
                k = min(200, same.total(), other.total())
                tables[key] = other, same, other+same, k
            if not tables:
                continue
            for d, tag, x in rows:
                if tag == label:
                    scores = {b: [loss(h.total(), h[x], k) for h in (first, second, union)]
                              for b, (first, second, union, k) in tables.items()}
                    records.append((d, a, c, label, scores))
    return records


def main(path):
    rows = panels(read(path, True))
    blocks = sorted({k for d, a, c, t, v in rows for k in v})
    print("typeban donor area-years, target types, clans", len(blocks), len({r[3] for r in rows}),
          len({r[2] for r in rows}))
    departures = []
    for drop in [None, *blocks]:
        days, scores = [], []
        for d, area, clan, name, v in rows:
            kept = [x for k, x in v.items() if k != drop]
            if kept:
                days.append(d)
                scores.append(np.mean(kept, axis=0))
        if drop is None:
            report("typeban other same union", days, scores)
        else:
            group = defaultdict(list)
            for d, v in zip(days, scores):
                group[d].append(v[0]-v[1])
            departures.append(np.mean([np.mean(v) for v in group.values()]))
    print("gain dropping one donor area-year", min(departures), max(departures))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
