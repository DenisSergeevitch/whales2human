"""Assign masked continuations in same-day pairs."""

import argparse
from collections import Counter, defaultdict
import csv
from datetime import date
from decimal import Decimal
from hashlib import sha256
from math import log
from pathlib import Path
from statistics import median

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


def score(a, b, y, z):
    cost = (log(a)-y)**2 + (log(b)-z)**2
    wrong = (log(b)-y)**2 + (log(a)-z)**2
    return .5 if abs(cost-wrong) <= 1e-12 else float(cost < wrong)


def analyze(root, code, rounded, writer):
    groups = defaultdict(list)
    counts = Counter()
    for line, d, g in read(root, code, counts):
        if rounded:
            g = [round(v, 3) for v in g]
            if 0 in g:
                g = g[:g.index(0)]
        if len(g) < 6:
            counts["short"] += 1
            continue
        groups[d, len(g)].append((median(g[:3]), line, g))
    daily, close, examples = defaultdict(list), defaultdict(list), []
    for (d, n), cases in sorted(groups.items()):
        rows = sorted(cases)
        counts["leftover"] += len(rows)%2
        for (a, i, g), (b, j, h) in zip(rows[0::2], rows[1::2]):
            y, z = [log(v[4]*v[5])/2 for v in (g, h)]
            vals = [score(x, w, y, z) for x, w in [(a, b), (g[2], h[2]), (g[0], h[0])]]
            daily[d].append(vals)
            similar = 4*b <= 5*a
            if similar:
                close[d].append(vals)
            writer.writerow([code, int(rounded), i, j, d, n, int(similar), *vals])
            examples.append((vals[1]-vals[0], i, j, d, *vals))
    print(code, "rounded" if rounded else "original", dict(counts))
    print("worst", min(examples), "best", max(examples))
    for label, panel in [("all", daily), ("similar", close)]:
        a = []
        for day, cases in sorted(panel.items()):
            a.append(np.mean(cases, axis=0))
            if label == "all":
                print(day, len(cases), *np.round(a[-1], 6))
        a = np.array(a)
        print(label, "dates, pairs", len(a), sum(map(len, panel.values())), "median third first", a.mean(axis=0))
        print("pooled credit", np.vstack(list(panel.values())).sum(axis=0))
        gain = a[:, 1]-a[:, 0]
        boot = np.random.default_rng(3294).choice(gain, size=(10000, len(gain)))
        leave = (sum(gain)-gain)/(len(gain)-1)
        print("gain, bootstrap, omit", gain.mean(), np.quantile(boot.mean(axis=1), [.025, .975]),
              leave.min(), leave.max(), "day wins ties losses", sum(gain>1e-12),
              sum(abs(gain)<=1e-12), sum(gain < -1e-12))
        print("pairs better equal worse", *(sum(np.sign(r[1]-r[0]) == s for v in panel.values() for r in v)
                                            for s in [1, 0, -1]))


p = argparse.ArgumentParser(description=__doc__)
p.add_argument("root", type=Path)
p.add_argument("--details", type=Path, required=True)
args = p.parse_args()
with args.details.open("x", newline="") as f:
    w = csv.writer(f, delimiter="\t")
    w.writerow("source rounded first_line second_line date gaps similar median third first".split())
    for code in FILES:
        for flag in (False, True):
            analyze(args.root, code, flag, w)
