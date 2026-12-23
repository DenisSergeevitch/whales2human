"""Test transfer of a majority above the first gap through mark eight to four archives."""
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
            if key != "S03" and int(r["nClicks" if key == "S01" else "nclicks"]) < 8:
                counts["short"] += 1
                continue
            try:
                g = [float(r[f"ICI{j}"]) for j in range(1, 8)]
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


def nearest(days, train, test):
    """Each training date has exactly one chance to donate a triple."""
    sd = train[:, 1:4].std(axis=0)
    labels = np.unique(days, return_inverse=True)[1]
    result = []
    for row in test:
        distances = (((train[:, 1:4]-row[1:4])/sd)**2).sum(axis=1)
        order = np.argsort(distances, kind="stable")
        first = np.unique(labels[order], return_index=True)[1]
        result.append(order[np.sort(first)[:25]])
    return np.asarray(result)


def design(values):
    a,b,c,d,e,f,g,t = values.T
    flags = values[:,1:4] > a[:, None]
    counts = flags.sum(axis=1)
    majority = counts >= 2
    margin = np.median(values[:,1:4], axis=1)-a
    future = np.median(values[:,4:7], axis=1)
    truth = (future > a).astype(float)
    base = np.column_stack((a,b,c,d,t,abs(d-c)))
    stronger = np.c_[base, flags, margin]
    models = (base, np.c_[base, majority], stronger, np.c_[stronger, majority])
    return models, counts, future, truth


def evaluate(src, dst, train, test, writer, details):
    training_dates, bank, x = train
    day, lines, z = test
    calendar = sorted(set(day))
    idx = nearest(training_dates, x, z)
    train_x, counts, future, train_y = design(x)
    test_x, levels, _, y = design(z)
    rates = ((np.bincount(counts, weights=train_y, minlength=4)+1) /
             (np.bincount(counts, minlength=4)+2))
    # Every donor keeps its own last three gaps and the test row's A.
    fake = (future[idx] > z[:, :1]).astype(float)
    donors = fake.mean(axis=1)
    modeled = [fit(a, b, train_y).clip(0,1) for a,b in zip(train_x, test_x)]
    predictions = np.column_stack([*modeled, rates[levels], donors])
    for i, line in enumerate(lines):
        writer.writerow([src, dst, line, *bank[idx[i]], y[i], *predictions[i]])
    substitutes = [((fake-predictions[:,j,None])**2).mean(axis=1) for j in (2,3)]
    loss = np.column_stack(((predictions-y[:,None])**2, *substitutes))
    daily = np.array([loss[day == d].mean(axis=0) for d in calendar])
    if details:
        for d, row in zip(calendar, daily):
            print("date", src, dst, d, sum(day == d), int(y[day == d].sum()), *row)
    gains = daily[:,[2,4,5]]-daily[:,3,None]
    specificity = gains[:,0]-(daily[:,6]-daily[:,7])
    changes = np.c_[gains, specificity]
    omissions = (changes.sum(axis=0)-changes)/(len(calendar)-1)
    rng = np.random.default_rng(40915)
    index = rng.integers(len(calendar), size=(9999, len(calendar)))
    low, high = np.quantile(changes[index].mean(axis=1), [.025,.975], axis=0)
    support = len(calendar) >= 5 and len(z) >= 30 and min(y.sum(), len(y)-y.sum()) >= 8
    print(src, dst, "supported" if support else "sparse",
          *(f"{v:.9f}" for v in daily.mean(axis=0)), int(y.sum()), "of", len(y))
    for j, label in enumerate(("base","count","donors","specificity")):
        print(label, *(f"{v:+.9f}" for v in (changes[:,j].mean(), low[j], high[j],
              omissions[:,j].min(), omissions[:,j].max())), int((changes[:,j] > 0).sum()))
    for j, label in ((4,"count"),(5,"donors")):
        i = np.argmax(loss[:,3]-loss[:,j])
        print("largest miss vs", label, lines[i], day[i], int(y[i]), loss[i,3], loss[i,j])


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
