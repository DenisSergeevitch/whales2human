"""Tracks among the whales of T-2564 whose clicks are too regular for an animal: one interval differs from the next by less than 0.3%. What do the slopes do without them?

    python3 machines.py            only the checked-in tables

@crimeacs found the mark in https://github.com/DenisSergeevitch/whales2human/pull/2666, on an echosounder off Madeira."""
import csv
import gzip
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import even  # noqa: E402

LIMIT = 0.003


if __name__ == "__main__":
    rows = list(csv.DictReader(gzip.open(even.HERE / "atlantic.csv.gz", "rt")))
    u = np.array([float(r["unevenness"] or "nan") for r in csv.DictReader(gzip.open(even.HERE / "atlantic-even.csv.gz", "rt"))])
    s = {}
    for site in even.dolphins.SITES:
        w = list(csv.DictReader(open(even.GULF / f"whales-{site}.csv")))
        s[site] = w, np.array([float(r["unevenness"]) for r in csv.DictReader(open(even.GULF / f"steps-{site}.csv"))])
    every = np.r_[u[np.isfinite(u)], np.concatenate([v[np.isfinite(v)] for _, v in s.values()])]
    print(f"{len(every)} tracks measured. Regular to {LIMIT:.1%}: {(every < LIMIT).sum()}. The next ones: {', '.join(f'{v:.2%}' for v in np.sort(every)[(every < LIMIT).sum():][:5])}")
    for r, v in zip(rows, u):
        if v < LIMIT:
            print(f"   {r['region']}, {r['recording']}, interval {r['interval']} s, {v:.3%}")
    for site, (w, v) in s.items():
        for r, x in zip(w, v):
            if x < LIMIT:
                print(f"   Gulf of Mexico, {site}, {r['file']}, interval {r['interval']} s, {x:.2%}")
    y, n, unit, day, _, _ = even.atlantic()["Off Virginia to Florida"]
    even.show("Off Virginia to Florida, only even tracks", even.slope(y, n, unit, day))
    rec = np.array([r["recorder"] + r["recording"] for r in rows])
    k = np.array([r["region"] == "Off Virginia to Florida" for r in rows]) & (u < 0.10) & (u >= LIMIT)
    c = dict(zip(*np.unique(rec[k], return_counts=True)))
    R = [r for r, q in zip(rows, k) if q]
    even.show("  without the machines", even.slope(np.log([float(r["interval"]) for r in R]), np.array([c[q] - 1.0 for q in rec[k]]), np.array([r["recorder"] for r in R]), np.array([r["recorder"] + r["day"] for r in R])))
    _, _, y, n, _, _, unit, day = even.gulf()
    even.show("Gulf of Mexico, new hours, only even tracks", even.slope(y, n, unit, day))
    load = even.dolphins.Even.__init__

    def init(self, data, sites):
        load(self, data, sites)
        self.good &= np.concatenate([s[q][1] >= LIMIT for q in sites])

    even.dolphins.Even.__init__ = init
    _, _, y, n, _, _, unit, day = even.gulf()
    even.show("  without the machines", even.slope(y, n, unit, day))
