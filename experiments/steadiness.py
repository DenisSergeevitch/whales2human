"""T-41. Does an incoming fast opening improve a forecast of vertical speed SD?"""
import argparse
import csv
import hashlib
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from decimal import Decimal
from itertools import accumulate, permutations, product
from math import ceil
from pathlib import Path
from typing import NamedTuple

import numpy as np
from scipy.io import loadmat
from scipy.ndimage import median_filter

DEV = ("106a", "114b", "119a", "061b", "078a", "085a", "090a")
TEST = "103a"
# W02 release flags, in file seconds. No flag listed for 090a or 103a.
RELEASE = {"106a": 30655, "114b": 23390, "119a": 33470,
           "061b": 26830, "078a": 35600, "085a": 34260}
MANIFEST = Path(__file__).with_name("inputs.sha256")
HASHES = {name: h for h, name in (s.split() for s in MANIFEST.read_text().splitlines() if s)}


def checked(root, name):
    path = root / name
    if hashlib.sha256(path.read_bytes()).hexdigest() != HASHES[name]:
        raise ValueError(f"Unexpected version of {name}")
    return path


class Call(NamedTuple):
    row: int
    start: Decimal
    gaps: tuple
    focal: bool
    role: int


def annotations(root, transfer):
    path = checked(root, "S14/dswp-2014-2016-retagged-maor-2025.csv")
    tags = defaultdict(list)
    days = {d[:3] for d in DEV}
    with path.open(newline="", encoding="utf-8-sig") as f:
        for i, row in enumerate(csv.DictReader(f), 2):
            tag = row["Tag"][2:]
            if tag[:3] not in days and not (transfer and tag == TEST):
                continue
            # Row 396 reports 54 clicks. The CSV has 40 gaps, summing to
            # its stated duration. Only supplied marks can be screened.
            n = min(41, int(float(row["nClicks"])))
            gaps = tuple(Decimal(row[f"ICI{k}"]) for k in range(1, n))
            tags[tag].append(Call(i, Decimal(row["TsTo"]), gaps,
                                  bool(int(float(row["Focal"]))), int(row["Whale"])))
    return tags


def paired_support(tags):
    # Optimistic screen only. No timing constraint or deduplication.
    for a, b in permutations(sorted(tags), 2):
        if a[:3] != b[:3]:
            continue
        hits = Counter()
        for x in tags[a]:
            if not x.focal or len(x.gaps) < 4 or min(x.gaps[:4]) <= 0:
                continue
            for y in tags[b]:
                if y.focal or len(y.gaps) < 4 or min(y.gaps[:4]) <= 0:
                    continue
                if all(abs(u-v) < Decimal(".002") for u, v in zip(x.gaps[:4], y.gaps)):
                    hits[sum(y.gaps[:4]) < Decimal(".5")] += 1
        if hits:
            print("Possible links", a, b, "fast/slow", hits[True], hits[False])


def openings(calls, count):
    marks = sorted((t, c.row) for c in calls for t in accumulate(c.gaps, initial=c.start))
    times = [t for t, _ in marks]
    last = -100
    for c in sorted(calls, key=lambda x: (x.start, x.row)):
        if c.focal or c.role <= 1:
            count["focal_or_disputed"] += 1
            continue
        p = c.gaps[:4]
        if len(p) < 4:
            count["under_five"] += 1
            continue
        if min(p) < Decimal(".01") or sum(p) > 1:
            count["short_gap" if min(p) < Decimal(".01") else "late_fifth"] += 1
            continue
        lo = bisect_left(times, c.start - Decimal(".25"))
        hi = bisect_right(times, c.start + 1)
        if any(other != c.row for _, other in marks[lo:hi]):
            count["competing"] += 1
            continue
        tick = ceil(10 * c.start) + 10
        if tick - last < 70:
            count["spacing"] += 1
            continue
        last = tick
        yield c, tick, int(sum(p) < Decimal(".5"))


def observations(root, tag, calls):
    year = 16 if tag == TEST else (14 if tag in DEV[:3] else 15)
    path = checked(root, f"S06/sw{year}_{tag}prh10.mat")
    data = loadmat(path, variable_names=["fs", "p", "pitch"], squeeze_me=True)
    if data["fs"] != 10 or data["p"].shape != data["pitch"].shape:
        raise ValueError(f"Unexpected tag clock or dimensions for {tag}")
    stop = (RELEASE[tag]-30)*10 if tag in RELEASE else len(data["p"])
    p = np.asarray(data["p"][:stop], dtype=float)
    pitch = data["pitch"][:stop].astype(float)
    p[0] = p[1]
    depth = median_filter(p, size=5, origin=2, mode="nearest")
    starts = [sorted(c.start*10 for c in calls if c.focal == flag) for flag in (True, False)]
    count = Counter(rows=len(calls))
    rows = []
    for c, tick, fast in openings(calls, count):
        # Earliest placebo needs ten seconds of motion and 30 s of call history.
        if (tick < 361 or tick+50 >= len(p)
                or not np.isfinite(p[tick-165:tick+51]).all()
                or not np.isfinite(pitch[tick-161:tick+1]).all()):
            count["coverage"] += 1
            continue
        windows = {}
        for shift in (0, 60, 61):
            j = tick - shift
            prior, recent, future = np.diff(depth[j-100:j+51:10]).reshape(3, 5)
            activity = [bisect_right(s, j)-bisect_left(s, j-300) for s in starts]
            activity[1] -= int(j-300 <= 10*c.start <= j)
            features = [depth[j], pitch[j], pitch[j]-pitch[j-50],
                        prior.mean(), prior.std(), recent.mean(), recent.std(), *activity, fast]
            windows[shift] = (features, future.std())
        count["fast" if fast else "slow"] += 1
        rows.append((c.row, tick, windows))
    print(tag, dict(count))
    return rows


def fit(train, test, shift, cue):
    def arrays(rows):
        x, y = zip(*(w[shift] for _, _, w in rows))
        return np.array(x), np.array(y)

    x, y = arrays(train)
    z, truth = arrays(test)
    if not cue:
        x, z = x[:, :-1], z[:, :-1]
    scale = x.std(axis=0)
    scale[scale == 0] = 1
    centered = (x - x.mean(axis=0)) / scale
    slope = np.linalg.solve(centered.T @ centered + np.eye(x.shape[1]),
                            centered.T @ (y - y.mean())) / scale
    # Return unclipped predictions to permit rotating just the test cue.
    return truth, y.mean() + (z - x.mean(axis=0)) @ slope, slope[-1]


def mse(truth, pred):
    return np.mean((truth - np.maximum(0, pred))**2, axis=-1)


def rotations(rng, rows, truth, pred, slope):
    # Rotate jointly within file blocks. Constant blocks are retained.
    blocks = defaultdict(list)
    fast = np.array([w[0][0][-1] for _, _, w in rows])
    shifted = np.tile(fast, (1000, 1))
    mixed = 0
    for i, (_, tick, _) in enumerate(rows):
        blocks[tick // 3000].append(i)
    for ids in blocks.values():
        offsets = rng.integers(len(ids), size=(1000, 1))
        shifted[:, ids] = fast[ids][np.arange(len(ids)) - offsets]
        mixed += int(np.ptp(fast[ids]) > 0)
    print("  mixed blocks", mixed, "of", len(blocks))
    return mse(truth, pred + (shifted - fast)*slope)


def gain(base, cue):
    return 100 * (1 - cue/base) if base else np.nan


def score(groups, transfer, details):
    rng = np.random.default_rng(0)
    losses, nulls, stable = [], [], []
    absolute, refit = [], []
    for tag in ([TEST] if transfer else DEV):
        test = groups[tag]
        reduced = [r for d in DEV if d not in (tag, "061b") for r in groups[d]]
        train = [r for d in DEV if d != tag for r in groups[d]]
        if not test:
            print(tag, "no forecasts")
            continue
        scores = []
        for shift in (60, 61):
            before, b, _ = fit(train, test, shift, False)
            _, c, _ = fit(train, test, shift, True)
            scores.extend((mse(before, b), mse(before, c)))
        y, base, _ = fit(train, test, 0, False)
        _, cue, slope = fit(train, test, 0, True)
        scores.extend((mse(y, base), mse(y, cue)))
        # Strict placebo ends one tick before ceil(onset). Compare its
        # target with the immediately preceding five seconds of motion.
        keep = [w[61][1] >= w[61][0][6] for _, _, w in test]
        if any(keep):
            stable.append((mse(y[keep], base[keep]), mse(y[keep], cue[keep])))
        if tag != "061b":
            _, b, _ = fit(reduced, test, 0, False)
            _, c, reduced_slope = fit(reduced, test, 0, True)
            refit.append((mse(y, b), mse(y, c)))
            print(f"{tag} without 061b fast_coef={reduced_slope:.8f}")
        carry = [w[0][0][6] for _, _, w in test]
        losses.append([*scores, mse(y, carry)])
        eb, ec = abs(y-np.maximum(0, base)), abs(y-np.maximum(0, cue))
        absolute.append((eb.mean(), ec.mean(), abs(y-carry).mean()))
        verdict = np.where(ec > eb, "worse", np.where(ec < eb, "better", "tie"))
        print(f"{tag} n={len(y)} worse={sum(ec > eb)} ties={sum(ec == eb)} no_prior_fall={sum(keep)} "
              f"fast_coef={slope:.8f} base={scores[4]:.9f} cue={scores[5]:.9f} "
              f"gain={gain(*scores[4:]):+.3f}%")
        nulls.append(rotations(rng, test, y, cue, slope))
        if details:
            for (row, tick, w), actual, b, a, result in zip(test, y, base, cue, verdict):
                print(f"row {row} {tick} {w[0][0][-1]} {actual:.10f} {max(0,b):.10f} "
                      f"{max(0,a):.10f} {result}")
    if not losses:
        return
    pre, pre_cue, strict, strict_cue, base, cue, carry = np.mean(losses, axis=0)
    print(f"date mean base={base:.9f} cue={cue:.9f} carry={carry:.9f} gain={gain(base,cue):+.4f}%")
    print(f"placebo gain 60 ticks={gain(pre,pre_cue):+.4f}% 61 ticks={gain(strict,strict_cue):+.4f}%")
    if stable:
        print(f"no prior fall ({len(stable)} dates) gain={gain(*np.mean(stable, axis=0)):+.4f}%")
    else:
        print("no prior fall: no cases")
    b, c, last = np.mean(absolute, axis=0)
    print(f"MAE base={b:.9f} cue={c:.9f} carry={last:.9f} gain={gain(b,c):+.4f}%")
    if refit:
        b, c = np.mean(refit, axis=0)
        print(f"MSE without 061b base={b:.9f} cue={c:.9f} gain={gain(b,c):+.4f}%")
    null = np.mean(nulls, axis=0)
    print(f"shifted MSE={null.mean():.9f}, as good or better={sum(null <= cue+1e-14)}/1000")
    if len(losses) > 1:
        b, c = np.array(losses)[:, 4:6].T
        deleted = [gain(np.delete(b, i).mean(), np.delete(c, i).mean()) for i in range(len(b))]
        flips = [np.mean((b-c)*s) for s in product([-1, 1], repeat=len(b))]
        print("drop each date in order, %", " ".join(f"{g:+.4f}" for g in deleted))
        print(f"date flips as favorable={sum(v >= base-cue-1e-14 for v in flips)}/{len(flips)}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--transfer", action="store_true")
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args()
    calls = annotations(args.root, args.transfer)
    if not args.transfer:
        paired_support(calls)
    tags = (*DEV, TEST) if args.transfer else DEV
    score({t: observations(args.root, t, calls[t]) for t in tags}, args.transfer, args.details)
