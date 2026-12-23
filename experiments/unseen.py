"""Does entropy add to singleton frequency in a random 20+20 split?"""
import argparse
from collections import Counter, defaultdict
import csv
from datetime import date
from decimal import Decimal
from hashlib import sha256
from pathlib import Path

import numpy as np


def inventory(path):
    if sha256(path.read_bytes()).hexdigest() != "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf":
        raise ValueError("unexpected S02")
    groups = defaultdict(list)
    count = Counter()
    keys = set()
    with path.open(encoding="utf-8-sig", newline="") as source:
        for line, r in enumerate(csv.DictReader(source), 2):
            count["rows"] += 1
            try:
                day = date.fromisoformat(r["date"])
            except ValueError:
                count["date missing"] += 1
                continue
            key = day, r["grpvar"], r["coda_number"]
            if key in keys:
                raise ValueError(f"duplicate on line {line}")
            keys.add(key)
            gaps = [Decimal(r[f"ICI{i}"] or "0") for i in range(1, 5)]
            if int(r["nclicks"]) < 5 or min(gaps) <= 0:
                count["short"] += 1
                continue
            code = 0
            for a, b in zip(gaps, gaps[1:]):
                code = 3*code + (0 if 10*b < 9*a else 2 if 10*b > 11*a else 1)
            groups[day, r["loc"]].append(code)
    large = {k: np.asarray(v) for k, v in groups.items() if len(v) >= 40}
    print(dict(count), "small groups/codas", len(groups)-len(large),
          sum(len(v) for v in groups.values() if len(v) < 40))
    return large


def split_rows(groups):
    rng = np.random.default_rng(3213)
    draws = {}
    for k in sorted(groups):
        calls = groups[k]
        rows = []
        for i in range(100):
            sample = rng.choice(calls, 40, replace=False)
            n = np.bincount(sample[:20], minlength=27)
            p = n[n > 0]/20
            h = -np.sum(p*np.log2(p))
            rows.append([sum(n == 1)/20, h, np.mean(n[sample[20:]] == 0)])
        draws[k] = rows
    return draws


def predict(x, coef):
    return np.clip(x[..., :len(coef)] @ coef, 0, 1)


def shuffle(keys, x, y, weights, beta, observed):
    # Only exchange entropy at the same draw index, site and singleton count.
    blocks = defaultdict(list)
    for i, (_, site) in enumerate(keys):
        for j in range(100):
            blocks[site, j, x[i, j, 1]].append((i, j))
    rng = np.random.default_rng(32130)
    errors = np.zeros(999)
    fixed, same = 0, 0
    for block in blocks.values():
        ii, jj = np.array(block).T
        h = x[ii, jj, 2]
        if len(h) == 1:
            fixed += 1
        elif np.ptp(h) < 1e-12:
            same += len(h)
        perturbed = rng.permuted(np.tile(h, (999, 1)), axis=1)
        p = np.clip(x[ii, jj, :2] @ beta[:2]+beta[2]*perturbed, 0, 1)
        errors += (abs(y[ii, jj]-p)*weights[ii, None].T/100).sum(axis=1)
    print("test draws, singleton blocks, identical entropy in larger blocks", y.size, fixed, same)
    print("shuffle mean, as good or better", errors.mean(), sum(errors <= observed+1e-12))


def analyze(groups, draws, exclude, out):
    data = {}
    for train in [True, False]:
        keys = [k for k in draws if (k[0].year < 2000) == train and k[1] != exclude]
        days = Counter(k[0] for k in keys)
        w = np.array([1/(len(days)*days[d]) for d, site in keys])
        print("train" if train else "test", "days, sites, groups, calls",
              len(days), len({s for d, s in keys}), len(keys), sum(len(groups[k]) for k in keys))
        values = np.array([draws[k] for k in keys])
        x = np.concatenate((np.ones(values.shape[:2]+(1,)), values[..., :2]), axis=2)
        y = values[..., 2]
        data[train] = keys, w, x, y
    _, w, x, y = data[True]
    design = (x*np.sqrt(w[:, None, None])).reshape(-1, 3)
    response = (y*np.sqrt(w[:, None])).ravel()
    b, c = [np.linalg.lstsq(design[:, :i], response, rcond=None)[0] for i in [2, 3]]
    print("coefficients", b, c)
    keys, w, x, y = data[False]
    forecasts = np.stack([x[..., 1], predict(x, b), predict(x, c)], axis=2)
    loss = np.abs(forecasts-y[..., None])
    daily = defaultdict(list)
    examples = []
    for i, (day, site) in enumerate(keys):
        daily[day].append(loss[i].mean(axis=0))
        for j in range(100):
            row = [exclude or "all", day, site, j, x[i, j, 2], y[i, j], *forecasts[i, j]]
            out.writerow(row)
            examples.append((loss[i, j, 1]-loss[i, j, 2], *row))
    a = []
    for day, day_losses in sorted(daily.items()):
        a.append(np.mean(day_losses, axis=0))
        print(day, len(day_losses), *np.round(a[-1], 6))
    a = np.asarray(a)
    gain = a[:, :2]-a[:, [2]]
    left = (gain.sum(axis=0)-gain)/(len(a)-1)
    idx = np.random.default_rng(32131).integers(len(a), size=(10000, len(a)))
    print("mean raw, calibrated, entropy", a.mean(axis=0), "gain", gain.mean(axis=0))
    print("wins", (gain > 1e-12).sum(axis=0), "ties", (abs(gain) <= 1e-12).sum(axis=0))
    print("omit min/max", left.min(axis=0), left.max(axis=0))
    print("95%", np.quantile(gain[idx].mean(axis=1), [.025, .975], axis=0))
    print("worst vs calibrated", min(examples))
    print("best vs calibrated", max(examples))
    shuffle(keys, x, y, w, c, a[:, 2].mean())


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("source", type=Path)
    p.add_argument("--details", type=Path, required=True)
    args = p.parse_args()
    groups = inventory(args.source)
    draws = split_rows(groups)
    with args.details.open("x", newline="") as f:
        out = csv.writer(f, delimiter="\t")
        out.writerow("exclude day site draw entropy target raw calibrated extended".split())
        for exclude in ("", "GAL"):
            print("exclude", exclude or "none")
            analyze(groups, draws, exclude, out)


if __name__ == "__main__":
    main()
