"""Replaying the first two gaps after a pause. Inputs and details stay local."""
from collections import Counter, defaultdict
from datetime import date
from decimal import Decimal
from hashlib import sha256
from math import log
from pathlib import Path
from statistics import median
import argparse
import csv

import numpy as np


FILES = {
    "S02": ("pacific_coda_data.csv", "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"),
    "S03": ("codasp.galapagos.20260423.csv", "7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d"),
}


def get_rows(path, source, rounded):
    seen = set()
    count = Counter()
    groups = defaultdict(list)
    with path.open(encoding="utf-8-sig", newline="") as csvfile:
        for line, row in enumerate(csv.DictReader(csvfile), 2):
            count["total"] += 1
            try:
                day = date.fromisoformat(row["date"]).isoformat()
            except ValueError:
                count["invalid date"] += 1
                continue
            key = (day, row["grpvar"], row["coda_number"]) if source == "S02" else (day, row["codanum"])
            if key in seen:
                raise ValueError(f"duplicate at {line}")
            seen.add(key)
            n = int(row.get("nclicks", 7))
            gaps = [Decimal(row[f"ICI{i}"] or "0") if i < n else Decimal(0) for i in range(1, 7)]
            if rounded:
                gaps = [round(g, 3) for g in gaps]
            if not all(g.is_finite() and g > 0 for g in gaps[:4]):
                count["no prefix"] += 1
                continue
            a, b, c, pause, e, f = gaps
            pace = median(gaps[:3])
            if 2*pause <= 3*pace:
                count["no pause"] += 1
                continue
            count["issued"] += 1
            opening, last = log(b/a), log(c/b)
            if not all(g.is_finite() and g > 0 for g in gaps[4:]):
                count["no target"] += 1
                continue
            count["scored"] += 1
            groups[day].append((pace, line, log(f/e), opening, last))
    print(source, "millisecond" if rounded else "original", dict(count))
    return groups


def summarize(groups, source, rounded, details):
    # Three predictions in order of the two simple rivals, then restart.
    a, swaps, cases = [], [], []
    for day in sorted(groups):
        rows = sorted(groups[day])
        costs, paired = [], []
        for i, (pace, line, y, opening, last) in enumerate(rows):
            error = [abs(y), abs(last-y), abs(opening-y)]
            costs.append(error)
            cases.append((error[0]-error[2], line, day, y, opening, last))
            partner, other = "", ""
            j = i ^ 1
            if j < len(rows) and 5*max(pace, rows[j][0]) <= 6*min(pace, rows[j][0]):
                _, partner, _, other, _ = rows[j]
                paired.append([error[2], abs(other-y)])
            details.writerow([source, int(rounded), day, line, y, opening, last, partner, other])
        a.append(np.mean(costs, axis=0))
        if paired:
            swaps.append((len(paired), *np.mean(paired, axis=0)))
        print(day, len(rows), *np.round(a[-1], 6), "paired", len(paired))
    a = np.asarray(a)
    n = len(a)
    print("dates, steady,last,restart", n, a.mean(axis=0))
    best = np.argmin(a.mean(axis=0)[:2])
    diff = a[:, best]-a[:, 2]
    print("dates win/tie/loss", sum(diff > 1e-12), sum(abs(diff) <= 1e-12), sum(diff < -1e-12))

    def gain(m):
        return np.min(m[..., :2], axis=-1)-m[..., 2]

    sample = np.random.default_rng(3212).integers(n, size=(10000, n))
    leave = gain((a.sum(axis=0)-a)/(n-1))
    print("gain, relative", gain(a.mean(axis=0)), gain(a.mean(axis=0))/a[:, best].mean())
    print("bootstrap", np.quantile(gain(a[sample].mean(axis=1)), [.025, .975]))
    print("omit", leave.min(), leave.max())
    if swaps:
        print("paired dates, codas, own, swapped", len(swaps), int(np.sum(swaps, axis=0)[0]),
              *np.mean(swaps, axis=0)[1:])
    for label, row in [("worst vs steady", min(cases)), ("best vs steady", max(cases))]:
        print(label, *row)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("--details", type=Path, required=True)
    args = p.parse_args()
    with args.details.open("x", newline="") as output:
        writer = csv.writer(output, delimiter="\t")
        writer.writerow("source rounded day line target opening last partner swapped".split())
        for source, (name, expected) in FILES.items():
            path = args.root / source / name
            if sha256(path.read_bytes()).hexdigest() != expected:
                raise ValueError(name)
            for flag in (False, True):
                summarize(get_rows(path, source, flag), source, flag, writer)


if __name__ == "__main__":
    main()
