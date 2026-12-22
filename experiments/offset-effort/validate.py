"""Independent audit of T-50 S01 acoustic forecast, not a test on fresh data.

Use the original Sharma et al. 2024 CSV, see SOURCES.md S01. No offset.py
imports, no S06. The optional reference table needs B,A,base,aug,gain (ms).
"""
import argparse
import csv
import hashlib
from collections import Counter, defaultdict
from decimal import Decimal
from math import log
from pathlib import Path
from statistics import median
from typing import NamedTuple

import numpy as np
from scipy.optimize import brentq
from scipy.stats import chi2


TAGS = "sw106a sw114b sw119a sw061b sw078a sw085a sw090a".split()
SHA = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"


class Train(NamedTuple):
    index: int
    rec: str
    focal: bool
    start: Decimal
    gaps: tuple

    @property
    def tag(self):
        return self.rec[:6]

    @property
    def marks(self):
        t = self.start
        yield t
        for dt in self.gaps:
            t += dt
            yield t


def read(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA:
        raise ValueError("S01 hash mismatch")
    with path.open(newline="") as src:
        for i, r in enumerate(csv.DictReader(src), 2):
            if any(r["REC"].startswith(t[:5]) for t in TAGS):
                gaps = tuple(Decimal(r["ICI" + str(j)]) * 1000
                             for j in range(1, int(r["nClicks"])))
                yield Train(i, r["REC"], r["Whale"] == "1",
                            Decimal(r["TsTo"]) * 1000, gaps)


def enumerate_pairs(calls):
    files, rejected, used = defaultdict(list), Counter(), set()
    for r in calls:
        if r.tag in TAGS:
            files[r.rec].append(r)
    for rec, rows in sorted(files.items()):
        marks = [(t, c.index) for c in rows for t in c.marks]
        focal = [c for c in rows if c.focal]
        others = [c for c in calls if c.focal and c.tag != rec[:6]
                  and c.tag[:5] == rec[:5] and len(c.gaps) >= 2]
        for b in sorted(focal, key=lambda c: c.start + sum(c.gaps[:2])):
            if len(b.gaps) < 2 or not all(15 <= g <= 600 for g in b.gaps[:2]):
                rejected["no_prefix"] += 1
                continue
            g, h = b.gaps[:2]
            if any(abs(o.gaps[0]-g) <= 2 and abs(o.gaps[1]-h) <= 2 for o in others):
                rejected["cross_tag"] += 1
                continue
            now = b.start + g + h
            possible = [z for z in rows if not z.focal and z.start < now
                        and 10 <= abs(z.start-b.start) <= 500]
            candidates = [z for z in possible if z.gaps and 15 <= z.gaps[0] <= 600
                          and b.start < z.start + z.gaps[0] < now]
            if len(candidates) != 1:
                rejected["no_start" if not possible else
                         "multiple" if candidates else "no_second"] += 1
                continue
            a = candidates[0]
            first = min(a.start, b.start)
            if any(c != a and c != b and first <= c.start <= now for c in rows):
                rejected["extra"] += 1
                continue
            if any(j != c.index and t <= now and abs(t-x) <= 2
                   for c, k in ((a, 2), (b, 3))
                   for x in list(c.marks)[:k] for t, j in marks):
                rejected["collision"] += 1
                continue
            if a.index in used:
                rejected["reuse"] += 1
                continue
            used.add(a.index)
            outcome = sum(b.gaps[2:])
            if not 0 < outcome <= 2000:
                rejected["censored"] += 1
                continue
            earlier = [c for c in rows if first - 20000 <= c.start < first]
            n = sum(c.focal for c in earlier)
            prior = max((c for c in earlier if c.focal and len(c.gaps) >= 2
                         and c.start + sum(c.gaps[:2]) <= first),
                        key=lambda c: (c.start, c.index), default=None)
            lag = a.start - b.start
            x = [float(g), float(h), log(g), log(h), float(h/g), min(g, h) >= 220,
                 float(lag), float(abs(lag)), n, len(earlier)-n,
                 float(sum(prior.gaps[:2])) if prior else 0, prior is None]
            yield b, a, x, float(outcome)
    print(len(calls), "rows,", len(files), "recordings on selected tags.")
    print("Exclusions:", dict(rejected))


def predict(x, y, hold):
    keep = ~hold
    scale = np.std(x[keep], axis=0)
    active = np.ptp(x[keep], axis=0) > 0
    z = (x[:, active] - x[keep][:, active].mean(axis=0)) / scale[active]
    design = np.column_stack((np.ones(len(y)), z))
    penalty = np.sqrt(10) * np.eye(design.shape[1])[1:]
    coef = np.linalg.lstsq(np.vstack((design[keep], penalty)),
                           np.r_[y[keep], np.zeros(len(penalty))], rcond=None)[0]
    return np.clip(design[hold] @ coef, 0, 2000)


def audit(path, out):
    calls = list(read(path))
    samples = sorted(enumerate_pairs(calls), key=lambda r: r[0].index)
    pool = [c for c in calls if c.tag in TAGS and not c.focal and c.gaps
            and 15 <= c.gaps[0] <= 600]
    x = np.array([u for _, _, u, _ in samples], dtype=float)
    y = np.array([v for _, _, _, v in samples])
    scores = np.zeros((len(y), 2))
    folds = np.array([b.tag for b, *_ in samples])
    for day in TAGS:
        proj = []
        for _, a, *_ in samples:
            neighbors = sorted((abs(c.gaps[0]-a.gaps[0]), c.index, sum(c.gaps))
                               for c in pool if c.tag not in (day, a.tag))
            proj.append(float(median(d for _, _, d in neighbors[:15])))
        test = folds == day
        scores[test, 0] = predict(x, y, test)
        scores[test, 1] = predict(np.column_stack((x, proj)), y, test)
    loss = np.abs(y[:, None]-scores)
    d = loss[:, 0]-loss[:, 1]
    gaps = np.abs(scores[:, 0]-scores[:, 1])
    assert np.all(np.abs(d) <= gaps + 1e-10)
    with out.open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["B", "A", "base", "aug", "gain"])
        for (b, a, *_), p, g in zip(samples, scores, d):
            w.writerow([b.index, a.index, *p, g])
    counts, means, within, summary = [], [], 0., []
    for day in TAGS:
        mask = folds == day
        counts.append(mask.sum())
        means.append(d[mask].mean())
        within += np.sum((d[mask]-means[-1])**2)
        row = [*loss[mask].mean(axis=0), means[-1], gaps[mask].mean()]
        summary.append(row)
        print(day, mask.sum(), *row)
    print(len(d), "examples,", np.count_nonzero(d > 0), "improvements.")
    print("Equal-date: baseline, augmented, gain, bound", np.mean(summary, axis=0))
    print("Pooled: baseline, augmented, gain, bound", *loss.mean(axis=0), d.mean(), gaps.mean())
    k = len(counts)
    n = np.array(counts)
    s2 = within / (len(d)-k)
    msb = np.sum(n*(means-d.mean())**2)/(k-1)
    effective = (len(d)-sum(n*n)/len(d))/(k-1)
    raw = (msb-s2)/effective
    print("within SD, MSB, effective n, raw tau^2, tau", np.sqrt(s2), msb,
          effective, raw, np.sqrt(max(0, raw)))

    def q(tau):
        w = 1 / (s2/n + tau**2)
        return np.sum(w*(means-np.average(means, weights=w))**2)-chi2.ppf(.025, k-1)
    print("Q upper", brentq(q, 0, 100) if q(0) > 0 else 0.0)
    print("CV", np.sqrt(max(0, np.var(n, ddof=1)-n.mean())) / n.mean())


def table(path):
    with path.open(newline="") as f:
        rows = list(csv.DictReader(f))
    indexed = {(int(r["B"]), int(r["A"])): np.array([float(r[x]) for x in ("base", "aug", "gain")])
               for r in rows}
    if len(indexed) != len(rows):
        raise ValueError("Duplicate pair")
    return indexed


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("s01_csv", type=Path)
    p.add_argument("independent_csv", type=Path)
    p.add_argument("--compare", type=Path)
    arg = p.parse_args()
    audit(arg.s01_csv, arg.independent_csv)
    if arg.compare:
        a = table(arg.independent_csv)
        b = table(arg.compare)
        if set(a) != set(b):
            raise ValueError(f"Pair-set discrepancy: {set(a)^set(b)}")
        err = np.max([np.abs(a[i]-b[i]) for i in a], axis=0)
        print("Same pairs. Max discrepancy in base, aug, gain (ms):", err)
        if not np.all(err < 0.00000051):
            raise ValueError("Forecast discrepancy")
