"""T01 · Fast opening vs the listener's own prior movement.

One whale's first five clicks in under 0.500 s should raise the chance that a
shallow second whale is at least 3 m deeper 20 s later. The strongest rival is
the listener's own depth, speed and pitch before the first arrival: if the
animal was already turning down, the sound adds nothing.

This script freezes that comparison on the seven S01 development dates used by
the earlier listener plan. It keeps every view of one date together, holds out
each whole date in turn, and reports the Brier gain of adding the fast flag to
the history model beside the within-date outcome tables. It also reports the
rotation tail for labels moved within each tag's time order, as a descriptive
control only.

Inputs are the S01 dialogue CSV and the S06 10 Hz pressure/pitch files named in
experiments/inputs.sha256. No fitting decision uses the held-out date.
"""
import argparse
import csv
import hashlib
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal
from itertools import accumulate
from pathlib import Path

import numpy as np
from scipy.io import loadmat
from scipy.ndimage import median_filter

VIEWS = (("106a", "106b"), ("114b",), ("119b", "119a"), ("061b",),
         ("078a", "078c", "078b"), ("085a",), ("090b", "090a"))
FLAGS = {"061b": 26830, "078a": 35600, "085a": 34260, "090b": 32485,
         "106a": 30655, "106b": 32175, "114b": 23390, "119b": 31620}
SECOND = 10_000_000
MS2 = SECOND // 500


def checked(root, name):
    manifest = Path(__file__).with_name("inputs.sha256")
    hashes = {path: sha for sha, path in
              (s.split() for s in manifest.read_text().splitlines())}
    path = root / name
    with path.open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != hashes[name]:
            raise ValueError(f"Unexpected input: {name}")
    return path


def ticks(value):
    t = Decimal(value) * SECOND
    if t != int(t):
        raise ValueError("Unexpected time precision")
    return int(t)


def dialogues(root):
    calls = defaultdict(list)
    tags = {tag for group in VIEWS for tag in group}
    with checked(root, "S01/sperm-whale-dialogues.csv").open(newline="") as stream:
        for i, r in enumerate(csv.DictReader(stream), 2):
            tag = r["REC"][2:6]
            if tag not in tags:
                continue
            gaps = [ticks(r[f"ICI{k}"]) for k in range(1, int(r["nClicks"]))]
            if any(g <= 0 for g in gaps) or int(r["Whale"]) < 1:
                raise ValueError(f"Check annotation at row {i}")
            times = list(accumulate(gaps, initial=ticks(r["TsTo"])))
            calls[tag].append((i, int(r["Whale"]), times))
    for group in VIEWS:
        counts = [sum(w > 1 and len(c) >= 5 for _, w, c in calls[tag]) for tag in group]
        if counts != sorted(counts, reverse=True) or min(counts) == 0:
            raise ValueError(f"Check tag ranking: {group}")
    return calls


def sensors(root, tag):
    year = "14" if tag[0] == "1" else "15"
    day = datetime.strptime(year + tag[:3], "%y%j").date().isoformat()
    path = root / f"S06/sw{year}_{tag}prh10.mat"
    if not path.exists():
        raise FileNotFoundError(f"Missing S06 input for {tag}: {path}")
    data = loadmat(path, squeeze_me=True, variable_names=["p", "pitch", "fs"])
    if data["fs"] != 10 or data["p"].shape != data["pitch"].shape:
        raise ValueError(tag)
    stop = (FLAGS[tag] - 30) * 10 if tag in FLAGS else None
    raw = data["p"][:stop]
    raw[0] = raw[1]
    depth = median_filter(raw, 5, origin=2, mode="nearest")
    return day, depth, np.degrees(data["pitch"][:stop])


@dataclass
class Event:
    day: str
    tag: str
    row: int
    fast: bool
    features: tuple
    delta: float
    state: str
    fifth: int


def select(root, tag, calls, relaxed, details):
    day, d, p = sensors(root, tag)
    marks = sorted((t, i) for i, _, ts in calls for t in ts)

    def conflict(row, ts):
        for t in ts[:5]:
            a = bisect_left(marks, (t - MS2,))
            b = bisect_right(marks, (min(ts[4], t + MS2), float("inf")))
            if any(i != row for _, i in marks[a:b]):
                return True
        gaps = np.diff(ts[:5])
        for i, _, other in calls:
            if (i != row and len(other) >= 5 and other[4] <= ts[4]
                    and abs(other[0] - ts[0]) <= SECOND
                    and np.max(np.abs(gaps - np.diff(other[:5]))) <= MS2):
                return True
        return False

    def pitch(k):
        return p[k-9:k+1].mean()

    def speed(k):
        return (d[k] - d[k-50]) / 5

    def turning(k):
        return speed(k) >= .2 or pitch(k) <= -5

    count = Counter()
    events = []
    ready = 0
    candidates = []
    for i, role, ts in calls:
        if role == 1:
            count["wearer"] += 1
        elif len(ts) < 5:
            count["short"] += 1
        else:
            candidates.append((ts[4], i, ts))

    for fifth, i, ts in sorted(candidates):
        a, b = (t // (SECOND // 10) for t in (ts[0], fifth))
        if conflict(i, ts):
            reason = "marks"
        elif a < 604 or b+200 >= len(d) or not (
                np.isfinite(d[a-600:b+201]).all() and np.isfinite(p[a-60:b+1]).all()):
            reason = "coverage"
        elif d[a-50:b+1].max() > 10:
            reason = "deep"
        else:
            state = "first" if turning(a) else "fifth" if turning(b) else "clear"
            if state != "clear" and not relaxed:
                reason = "underway"
            elif fifth < ready:
                reason = "overlap"
            else:
                prior = [role for _, role, x in calls if ts[0]-60*SECOND <= x[0] < ts[0]]
                deep = np.flatnonzero(d[b-600:b+1] > 10)
                shallow = (600 - deep[-1]) / 10 if deep.size else 60
                features = (d[b], speed(b), pitch(b), pitch(b)-pitch(b-50),
                            shallow, prior.count(1), len(prior)-prior.count(1))
                events.append(Event(day, tag, i, fifth-ts[0] < SECOND//2,
                                    features, d[b+200]-d[b], state, fifth))
                ready = fifth + 20*SECOND
                reason = "kept"
        count[reason] += 1
        if details:
            print("selection", tag, i, reason)
    print(day, tag, len(calls), "calls", len(marks), "clicks", dict(sorted(count.items())))
    return events


def forecast(x, y, train):
    mu, sd = x[train].mean(axis=0), x[train].std(axis=0)
    z = (x - mu) / np.where(sd > 1e-12, sd, 1)
    z[:, sd <= 1e-12] = 0
    t = z[train]
    intercept = y[train].mean()
    beta = np.linalg.solve(t.T @ t + 5*np.eye(t.shape[1]), t.T @ (y[train]-intercept))
    return np.clip(intercept + z[~train] @ beta, 0, 1), beta[-1] if len(beta) else 0.0


def score(events, details=False):
    dates = np.array([e.day for e in events])
    groups = [dates == day for day in np.unique(dates)]
    if len(groups) < 2:
        print("Insufficient dates to fit")
        return None
    x = np.array([e.features for e in events])
    fast = np.array([e.fast for e in events])
    y = np.array([e.delta >= 3 for e in events])
    base = np.zeros(len(y))
    full = np.zeros(len(y))
    for g in groups:
        base[g], _ = forecast(x, y, ~g)
        full[g], slope = forecast(np.column_stack((x, fast)), y, ~g)
        print(dates[g][0], "fast, slow (deeper/total)", end=" ")
        for m in (g & fast, g & ~fast):
            print(f"{y[m].sum()}/{m.sum()}", end=" ")
        print(f"Brier {np.mean((base[g]-y[g])**2):.6f} {np.mean((full[g]-y[g])**2):.6f}"
              f" fast slope {slope:+.6f}")
    weights = np.zeros(len(y))
    for g in groups:
        weights[g] = 1 / (len(groups)*g.sum())

    def loss(pred):
        return weights @ ((pred-y)**2)

    gain = loss(base) - loss(full)
    print("deeper/total", int(y.sum()), len(y), "fast", int(y[fast].sum()), int(fast.sum()),
          f"Brier {loss(base):.8f} {loss(full):.8f} gain {gain:+.8f}")
    if details:
        print("tag row fast state delta_m deeper base full base_miss full_miss")
        for e, target, b, f in zip(events, y, base, full):
            print(e.tag, e.row, int(e.fast), e.state, f"{e.delta:.4f}",
                  int(target), f"{b:.6f}", f"{f:.6f}", int((b >= .5) != target),
                  int((f >= .5) != target))
    # Descriptive rotation control: labels stay inside each tag's time order.
    rng = np.random.default_rng(0)
    null = []
    blocks = []
    for day in np.unique(dates):
        idx = np.flatnonzero(dates == day)
        blocks.append(idx)
    for _ in range(999):
        rotated = fast.copy()
        for block in blocks:
            rotated[block] = np.roll(rotated[block], rng.integers(len(block)))
        predictors = np.column_stack((x, rotated))
        for g in groups:
            full[g], _ = forecast(predictors, y, ~g)
        null.append(loss(base) - loss(full))
    tail = (1 + sum(n >= gain-1e-12 for n in null)) / 1000
    print(f"day-order rotation gain mean {np.mean(null):+.8f} tail {tail:.3f}")
    return {"gain": gain, "tail": tail, "n": len(y), "deeper": int(y.sum()),
            "fast": int(fast.sum()), "fast_deeper": int(y[fast].sum())}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args()
    source = dialogues(args.root)
    for name, relaxed in (("primary", False), ("allow underway", True)):
        print("==", name)
        sample = []
        for group in VIEWS:
            tag = group[0]
            sample.extend(select(args.root, tag, source[tag], relaxed, args.details))
        score(sample, args.details)
