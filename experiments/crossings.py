"""T-893. Five forecasts against a shared library of next intervals."""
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
KEYS = ("three-step-wave", "even-relay", "rank-hollow", "hinge-repeat", "horizon-step")


def read(key, path, forbidden):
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
            if key != "S03" and int(r["nClicks" if key == "S01" else "nclicks"]) < 6:
                counts["short"] += 1
                continue
            try:
                g = [float(r[f"ICI{j}"]) for j in range(1, 6)]
                if not all(isfinite(x) and x > 0 for x in g):
                    raise ValueError
            except ValueError:
                counts["missing or invalid gaps"] += 1
                continue
            rows.append((day, i, [*map(log, g), log(sum(g[:4]))]))
    dates = Counter(day for day, i, x in rows)
    kept = [row for row in rows if dates[row[0]] >= 2]
    days, lines, values = zip(*kept)
    print(key, dict(counts), "singletons", len(rows)-len(kept),
          "kept", len(kept), len(set(days)), "dates", min(days), max(days))
    return (np.asarray(days), np.asarray(lines), np.asarray(values)), calendar


def targets(x, e):
    a, b, c, d = x[:, :4].T
    if e.ndim == 2:
        a, b, c, d = (v[:, None] for v in (a, b, c, d))
    return (-abs(e-b), e > np.maximum(a, c), -abs(e-(b+c)/2),
            (c-b)*(e-d) > 0, abs(e-(c+d)/2)-abs(e-(a+b)/2))


def features(x, j, strong):
    a, b, c, d, _, t = x.T
    cue = (-abs(a-d), d-b, np.minimum(a, d)-np.maximum(b, c),
           abs(a-d), np.maximum(b, c)-np.maximum(a, d))[j]
    base = np.column_stack((a, b, c, d, t))
    if strong:
        base = np.column_stack((base, abs(a-b), abs(b-c), abs(c-d)))
    return base, cue


def fit(train, test, y):
    avg, sd = train.mean(0), train.std(0)
    assert sd.min() > 1e-12
    z = (train-avg)/sd
    slopes = np.linalg.solve(z.T@z+10*np.eye(len(avg)), z.T@(y-y.mean()))
    return y.mean()+((test-avg)/sd)@slopes


def nearest(train, test):
    sd = train[:, :4].std(axis=0)
    batches = []
    for batch in np.array_split(test, (len(test)+63)//64):
        dist = (((batch[:, None, :4]-train[:, :4])/sd)**2).sum(axis=-1)
        batches.append(np.argsort(dist, axis=1, kind="stable")[:, :25])
    return np.vstack(batches)


def evaluate(src, dst, train, test, writer, details):
    _, bank, x = train
    days, lines, z = test
    calendar = sorted(set(days))
    indices = nearest(x, z)
    for i, line in enumerate(lines):
        writer.writerow([src, dst, line, "donor", *bank[indices[i]]])
    copied = targets(z, x[indices, 4])
    for j, key in enumerate(KEYS):
        y, truth = targets(x, x[:, 4])[j], targets(z, z[:, 4])[j]
        binary = truth.dtype == bool
        estimates = []
        for strong in (False, True):
            a, u = features(x, j, strong)
            b, v = features(z, j, strong)
            estimates.extend((fit(a, b, y), fit(np.c_[a, u], np.c_[b, v], y)))
        summary = np.mean if binary else np.median
        estimates.extend((summary(copied[j], axis=1), np.full(len(z), summary(y))))
        predictions = np.column_stack(estimates)
        if binary:
            predictions = predictions.clip(0, 1)
        losses = abs(predictions-truth[:, None])**(2 if binary else 1)
        daily = np.array([losses[days == day].mean(axis=0) for day in calendar])
        for i, line in enumerate(lines):
            writer.writerow([src, dst, line, key, *predictions[i], float(truth[i])])
        if details:
            for day, row in zip(calendar, daily):
                print("date", src, dst, key, day, sum(days == day), *row)
        supported = len(z) >= 30 and len(daily) >= 5 and (
            not binary or min(truth.sum(), (~truth).sum()) >= 8)
        delta = daily[:, [2, 4, 5]]-daily[:, 3, None]
        omit = (delta.sum(0)-delta)/(len(delta)-1)
        draws = np.random.default_rng(893).integers(len(delta), size=(9999, len(delta)))
        low, high = np.quantile(delta[draws].mean(axis=1), [.025, .975], axis=0)
        avg = daily.mean(axis=0)
        if not supported:
            decision = "unsupported"
        elif any(delta.mean(0) <= 0):
            decision = "retire"
        elif (all(avg[3] <= .99*avg[[2, 4, 5]]) and low.min() > 0 and omit.min() > 0):
            decision = "pass"
        else:
            decision = "open"
        print(src, dst, key, decision, int(truth.sum()) if binary else "-",
              *(f"{v:.8f}" for v in avg))
        for col, name in enumerate(("strong", "donor", "constant")):
            print("gain", name, *(f"{v:.8f}" for v in (
                delta[:, col].mean(), low[col], high[col], omit[:, col].min(),
                omit[:, col].max())), int((delta[:, col] > 0).sum()))
        miss = np.argmax(losses[:, 3]-losses[:, 4])
        print("case", lines[miss], days[miss], *losses[miss, 3:5])


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("inputs", nargs=4, type=Path, help="Dominica Pacific Mediterranean Galapagos")
    p.add_argument("output", type=Path, help="new private file for the independent check")
    p.add_argument("--dates", action="store_true")
    args = p.parse_args()
    samples, dates = {}, {}
    for name, file in zip(FILES, args.inputs):
        samples[name], dates[name] = read(name, file, dates["S02"] if name == "S03" else set())
    with args.output.open("x", newline="") as output:
        writer = csv.writer(output, delimiter="\t")
        for src in ("S01", "S02"):
            for dst in samples:
                if src != dst:
                    evaluate(src, dst, samples[src], samples[dst], writer, args.dates)
