"""Score three equal-width windows for the sixth mark."""
from itertools import product
from fractions import Fraction
from math import floor, log2

import argparse
from collections import Counter, defaultdict
import csv
from datetime import date
from decimal import Decimal
from hashlib import sha256
from pathlib import Path

import numpy as np


FILES = {
    "S02": ("pacific_coda_data.csv", "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"),
    "S03": ("codasp.galapagos.20260423.csv", "7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d"),
}


def read(root, code, counts):
    name, expected = FILES[code]
    path = root / code / name
    if sha256(path.read_bytes()).hexdigest() != expected:
        raise ValueError(name)
    keys = set()
    with path.open(encoding="utf-8-sig", newline="") as f:
        for line, row in enumerate(csv.DictReader(f), 2):
            counts["rows"] += 1
            try:
                d = date.fromisoformat(row["date"])
            except ValueError:
                counts["invalid date"] += 1
                continue
            key = (d, row["grpvar"], row["coda_number"]) if code == "S02" else (d, row["codanum"])
            if key in keys:
                raise ValueError(f"duplicate on {line}")
            keys.add(key)
            gaps = []
            num = min(30, int(row["nclicks"])-1) if code == "S02" else 25
            for i in range(1, num+1):
                g = Decimal(row[f"ICI{i}"] or "0")
                if not g.is_finite() or g <= 0:
                    break
                gaps.append(g)
            yield line, d, gaps


VECTORS = [(v, sum(x*x for x in v)) for v in product((1, 2, 3), repeat=4) if v.count(1) >= 2]


def predict(g):
    # Input in integer units. At the lower bound and at the unconstrained
    # optimum, compare exact squared residuals less the constant sum(g²).
    scale = 10**max(3, *[-x.as_tuple().exponent for x in g])
    x = [int(v*scale) for v in g[:4]]
    bound = 3*scale//100
    options = []
    for m, den in VECTORS:
        dot = sum(u*v for u, v in zip(m, x))
        num = max(dot, bound*den)
        error = Fraction(num*(num-2*dot), den)
        options.append((error, sum(m), m, Fraction(num, den)))
    _, _, vector, fitted = min(options)
    a, b = sorted(x)[1:3]
    return vector, [p/scale for p in (Fraction(sum(x), 4), Fraction(a+b, 2), Fraction(x[3]), fitted)]


def evaluate(samples, label):
    dates = defaultdict(list)
    for day, line, band, periods, y, scores in samples:
        dates[day].append(scores)
    a = []
    for day, v in sorted(dates.items()):
        a.append(np.mean(v, axis=0))
        if label == "all":
            print(day, len(v), *np.round(a[-1], 6))
    a = np.array(a)
    rival = np.argmax(a.mean(axis=0)[:3])

    def gain(x):
        return x[..., 3]-x[..., :3].max(axis=-1)

    n = len(dates)
    idx = np.random.default_rng(3298).integers(n, size=(10000, n))
    leave = gain((a.sum(axis=0)-a)/(n-1))
    diff = a[:, 3]-a[:, rival]
    print(label, "calls dates", len(samples), len(dates), "mean median last fitted", a.mean(axis=0))
    print("pooled hits", np.vstack(list(dates.values())).sum(axis=0))
    print("gain, bootstrap, omit", gain(a.mean(axis=0)), np.quantile(gain(a[idx].mean(axis=1)), [.025, .975]),
          leave.min(), leave.max(), "day wins ties losses", sum(diff>1e-12),
          sum(abs(diff)<=1e-12), sum(diff < -1e-12))
    for win in (False, True):
        for d, line, _, periods, y, scores in samples:
            if scores[3] == win and scores[rival] != win:
                print("win" if win else "loss", d, line, "target", float(y), "periods", *map(float, periods))
                break
    return a[:, 3].mean()


def hits(y, p):
    return int(any(abs(y-j*p) <= Fraction(1, 100) for j in range(1, 4)))


def shuffle(samples, score):
    by_block, counts = defaultdict(list), Counter()
    for day, line, band, periods, y, scores in samples:
        counts[day] += 1
        by_block[day, band].append((y, periods[3]))
    rng = np.random.default_rng(32980)
    sims = np.zeros(999)
    movable = 0
    for (d, band), rows in sorted(by_block.items()):
        if len(set(p for _, p in rows)) > 1:
            movable += len(rows)
        # Vectorize the pairwise distances in seconds.
        # Use rational arithmetic only for targets near window endpoints.
        y = np.array([float(a) for a, _ in rows])[:, None]
        p = np.array([float(b) for _, b in rows])[None, :]
        gap = np.minimum.reduce([abs(y-j*p) for j in range(1, 4)])
        table = gap <= .01
        for i, k in zip(*np.where(abs(gap-.01) < 1e-12)):
            table[i, k] = hits(rows[i][0], rows[k][1])
        index = rng.permuted(np.tile(np.arange(len(rows)), (999, 1)), axis=1)
        sims += table[np.arange(len(rows)), index].sum(axis=1)/counts[d]/len(counts)
    print("movable, shuffle mean, at least as good", movable, sims.mean(), sum(sims >= score-1e-12))


def analyze(root, code, writer):
    counts, samples, skipped = Counter(), [], []
    for line, d, gaps in read(root, code, counts):
        if len(gaps) < 4 or min(gaps[:4]) < Decimal(".030"):
            counts["prefix excluded"] += 1
            continue
        counts["issued"] += 1
        m, periods = predict(gaps[:4])
        if len(gaps) < 5:
            counts["missing target"] += 1
            continue
        y = Fraction(gaps[4])
        scores = [hits(y, p) for p in periods]
        row = d, line, floor(4*log2(periods[1])), periods, y, scores
        samples.append(row)
        if max(m) > 1:
            skipped.append(row)
        writer.writerow([code, line, d, "".join(map(str, m)), *periods, *scores])
    print(code, dict(counts))
    score = evaluate(samples, "all")
    evaluate(skipped, "skips")
    shuffle(samples, score)


p = argparse.ArgumentParser(description=__doc__)
p.add_argument("root", type=Path)
p.add_argument("--details", type=Path, required=True)
args = p.parse_args()
with args.details.open("x", newline="") as f:
    w = csv.writer(f, delimiter="\t")
    w.writerow("source line date multiples mean median last fit hit1 hit2 hit3 hit4".split())
    for code in FILES:
        analyze(args.root, code, w)
