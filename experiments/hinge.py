"""Locate a single change among the first four S03 codes."""
from collections import Counter, defaultdict
from datetime import date
from hashlib import sha256
from pathlib import Path
import argparse
import csv

import numpy as np


def load(path):
    if sha256(path.read_bytes()).hexdigest() != "7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d":
        raise ValueError("unexpected S03")
    keys, counts, cases = set(), defaultdict(Counter), []
    with path.open(encoding="utf-8-sig", newline="") as f:
        for line, row in enumerate(csv.DictReader(f), 2):
            d = date.fromisoformat(row["date"])
            key = d, row["codanum"]
            if key in keys:
                raise ValueError(f"duplicate on {line}")
            keys.add(key)
            n = counts[d]
            n["total"] += 1
            letters = row["autovpkcodastr"][:4]
            gaps = np.array([float(row[f"ICI{i}"] or "0") for i in range(1, 4)])
            if len(letters) < 4 or set(letters)-set("ai") or not np.all(np.isfinite(gaps) & (gaps > 0)):
                n["incomplete"] += 1
                continue
            changes = [i for i in range(3) if letters[i] != letters[i+1]]
            if len(changes) != 1:
                n["multiple" if changes else "none"] += 1
                continue
            direction = letters[0]+letters[-1]
            n[direction] += 1
            cases.append((d, line, direction, changes[0], gaps))
    split = sorted(counts)[12]
    for part in (True, False):
        print("train" if part else "test", split, sum((n for d, n in counts.items() if (d < split) == part), Counter()))
    return split, cases


def weights(values):
    chosen = values == values.max()
    return chosen/chosen.sum()


def analyze(split, cases, out):
    hist = {k: np.zeros(3) for k in ("ai", "ia")}
    for d, line, direction, y, gaps in cases:
        if d < split:
            hist[direction][y] += 1
    print("training positions", hist)
    groups, daily, by_dir = defaultdict(list), defaultdict(list), defaultdict(list)
    examples = []
    for d, line, direction, y, gaps in cases:
        if d < split:
            continue
        long = weights(gaps)
        scores = [weights(hist[direction])[y], long[y], weights(-gaps)[y]]
        daily[d].append(scores)
        by_dir[direction, d].append(scores)
        groups[d, direction].append((y, long))
        out.writerow([line, d, direction, y+1, *scores])
        examples.append((scores[1]-scores[0], line, d, y+1, direction, np.argmax(gaps)+1))
    a = []
    for d in sorted(daily):
        a.append(np.mean(daily[d], axis=0))
        print(d, len(daily[d]), *np.round(a[-1], 6))
    for direction in hist:
        arm = [np.mean(v, axis=0) for (k, d), v in by_dir.items() if k == direction]
        print(direction, len(arm), np.mean(arm, axis=0))
    a = np.array(a)
    print("test mode,long,short", len(a), len(examples), a.mean(axis=0), "pooled", np.vstack(list(daily.values())).sum(axis=0))
    gain = a[:, 1]-a[:, 0]
    boot = np.random.default_rng(3292).choice(gain, size=(10000, len(gain)))
    leave = (sum(gain)-gain)/(len(gain)-1)
    print("gain", gain.mean(), "95%", np.quantile(boot.mean(axis=1), [.025, .975]),
          "omit", min(leave), max(leave), "wins ties losses", sum(gain>1e-12),
          sum(abs(gain)<=1e-12), sum(gain < -1e-12))
    print("worst", min(examples), "best", max(examples))
    rng = np.random.default_rng(32920)
    simulated = np.zeros(999)
    movable = 0
    for (d, k), rows in sorted(groups.items()):
        y, long = zip(*rows)
        if len(set(map(tuple, long))) > 1:
            movable += len(rows)
        idx = rng.permuted(np.tile(np.arange(len(y)), (999, 1)), axis=1)
        simulated += np.asarray(long)[idx, y].sum(axis=1)/len(daily[d])/len(daily)
    print("movable, shuffle mean, as good or better", movable, simulated.mean(),
          sum(simulated >= a[:, 1].mean()-1e-12))


p = argparse.ArgumentParser(description=__doc__)
p.add_argument("source", type=Path)
p.add_argument("--details", type=Path, required=True)
args = p.parse_args()
split, cases = load(args.source)
with args.details.open("x", newline="") as f:
    out = csv.writer(f, delimiter="\t")
    out.writerow("line date direction transition mode longest shortest".split())
    analyze(split, cases, out)
