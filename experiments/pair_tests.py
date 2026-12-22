"""Transfer four forecasts through mark seven to four archives."""
import argparse
from collections import Counter
import csv
from datetime import datetime
from hashlib import sha256
from math import isfinite, log
from pathlib import Path

import numpy as np


FILES = {
    "S01": ("%d/%m/%Y", "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"),
    "S02": ("%Y-%m-%d", "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"),
    "S782M": ("%m/%d/%Y", "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71"),
    "S03": ("%Y%m%d", "7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d"),
}


def read(key, path, forbidden, floor):
    fmt, digest = FILES[key]
    if sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f"Unexpected {key} table")
    counts = Counter()
    calendar, rows = set(), []
    with path.open(encoding="utf-8-sig") as f:
        for i, r in enumerate(csv.DictReader(f), 2):
            counts["rows"] += 1
            try:
                text = r["Date"].replace("-", "/") if key == "S01" else r["date"]
                day = datetime.strptime(text.strip(), fmt).date().isoformat()
            except ValueError:
                counts["invalid date"] += 1
                continue
            calendar.add(day)
            if day in forbidden:
                counts["overlap"] += 1
                continue
            if key != "S03" and int(r["nClicks" if key == "S01" else "nclicks"]) < 7:
                counts["short"] += 1
                continue
            try:
                g = [float(r[f"ICI{j}"]) for j in range(1, 7)]
                if not all(isfinite(x) and x > 0 for x in g):
                    raise ValueError
            except ValueError:
                counts["missing or invalid gaps"] += 1
                continue
            if floor and min(g) < .010:
                counts["below 10 ms"] += 1
                continue
            rows.append((day, i, [*map(log, g), log(sum(g[:4]))]))
    dates = Counter(day for day, i, x in rows)
    kept = [row for row in rows if dates[row[0]] >= 2]
    days, lines, values = zip(*kept)
    print(key, dict(counts), "singletons", len(rows)-len(kept),
          "kept", len(kept), len(set(days)), "dates", min(days), max(days))
    return (np.asarray(days), np.asarray(lines), np.asarray(values)), calendar


def fit(train, test, y):
    avg, sd = train.mean(0), train.std(0)
    assert sd.min() > 1e-12
    z = (train-avg)/sd
    slopes = np.linalg.solve(z.T@z+10*np.eye(len(avg)), z.T@(y-y.mean()))
    return y.mean()+((test-avg)/sd)@slopes


QUESTIONS = ("paired-balance", "interlace", "future-crest", "second-difference")


def nearest(days, train, test):
    """Each training date has exactly one chance to donate a pair."""
    sd = train[:, :4].std(axis=0)
    labels = np.unique(days, return_inverse=True)[1]
    result = []
    for row in test:
        distances = (((train[:, :4]-row[:4])/sd)**2).sum(axis=1)
        order = np.argsort(distances, kind="stable")
        first = np.unique(labels[order], return_index=True)[1]
        result.append(order[np.sort(first)[:25]])
    return np.asarray(result)


def cross(a, b, c, d):
    lo, hi = np.minimum(a, b), np.maximum(a, b)
    return ((lo < c) & (c < hi)) ^ ((lo < d) & (d < hi))


def design(q, values):
    a, b, c, d, e, f, t = values.T
    ctrl = np.logaddexp(c, d) if q == 0 else abs(d-c)
    cue = (-abs(np.logaddexp(a, b)-np.logaddexp(c, d)), cross(a, b, c, d),
           b-np.maximum(a, c), abs(c-2*b+a)-abs(d-2*c+b))[q]
    base = np.column_stack((a, b, c, d, t, ctrl))
    strong = np.c_[base, abs(b-a), abs(c-b), np.ptp(values[:, :4], axis=1)]
    return base, np.c_[base, cue], strong, np.c_[strong, cue]


def outcome(q, a, b, c, d, e, f):
    if q == 0:
        return -abs(np.logaddexp(e, f)-(np.logaddexp(a, b)+np.logaddexp(c, d))/2)
    if q == 1:
        return cross(c, d, e, f).astype(float)
    if q == 2:
        return e-np.maximum(d, f)
    return -abs(f-(3*d-2*c))


def evaluate(src, dst, train, test, writer, details):
    training_dates, bank, x = train
    day, lines, z = test
    calendar = sorted(set(day))
    indices = nearest(training_dates, x, z)
    for q, name in enumerate(QUESTIONS):
        train_y = outcome(q, *x[:, :6].T)
        y = outcome(q, *z[:, :6].T)
        raw = [fit(a, b, train_y) for a, b in zip(design(q, x), design(q, z))]
        pool = np.mean if q == 1 else np.median
        unmatched, matched = [], []
        for row, near in zip(z, indices):
            replacement = outcome(q, *row[:4], *x[:, 4:6].T)
            unmatched.append(pool(replacement))
            matched.append(pool(replacement[near]))
        pred = np.column_stack([*raw, np.full(len(y), pool(train_y)), unmatched, matched])
        if q == 1:
            pred = pred.clip(0, 1)
        for i, line in enumerate(lines):
            writer.writerow([src, dst, name, line, *bank[indices[i]], y[i], *pred[i]])
        loss = abs(pred-y[:, None])
        if q == 1:
            loss **= 2
        daily = np.array([loss[day == d].mean(axis=0) for d in calendar])
        if details:
            for d, values in zip(calendar, daily):
                print("date", src, dst, name, d, sum(day == d), *values)
        gains = daily[:, [2, 4, 5, 6]]-daily[:, 3, None]
        omissions = (gains.sum(axis=0)-gains)/(len(calendar)-1)
        rng = np.random.default_rng(40913)
        idx = rng.integers(len(calendar), size=(9999, len(calendar)))
        low, high = np.quantile(gains[idx].mean(axis=1), [.025, .975], axis=0)
        support = (len(calendar) >= 5 and len(z) >= 30 and
                   (q != 1 or min(y.sum(), len(y)-y.sum()) >= 8))
        print(src, dst, name, "supported" if support else "sparse",
              *(f"{v:.9f}" for v in daily.mean(axis=0)),
              int(y.sum()) if q == 1 else "-")
        for j, label in enumerate(("base", "constant", "library", "matched")):
            print(label, *(f"{v:+.9f}" for v in (gains[:, j].mean(), low[j], high[j],
                  omissions[:, j].min(), omissions[:, j].max())), int((gains[:, j] > 0).sum()))
        i = np.argmax(loss[:, 3]-loss[:, 6])
        print("largest miss vs matched", lines[i], day[i], loss[i, 3], loss[i, 6])


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("inputs", nargs=4, type=Path, help="Dominica Pacific Mediterranean Galapagos")
    p.add_argument("output", type=Path, help="new private verification TSV outside the repository")
    p.add_argument("--dates", action="store_true")
    p.add_argument("--floor", action="store_true", help="repeat excluding gaps shorter than 10 ms")
    args = p.parse_args()
    archive, dates = {}, {}
    for name, path in zip(FILES, args.inputs):
        excluded = dates["S02"] if name == "S03" else set()
        archive[name], dates[name] = read(name, path, excluded, args.floor)
    with args.output.open("x", newline="") as f:
        writer = csv.writer(f, delimiter="\t")
        for src in ("S01", "S02"):
            for dst in archive:
                if src != dst:
                    evaluate(src, dst, archive[src], archive[dst], writer, args.dates)
