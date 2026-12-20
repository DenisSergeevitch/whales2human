"""T-39. Do accelerating clicks improve a five-second turn forecast?"""
import argparse
import csv
import hashlib
from bisect import bisect_left, bisect_right
from collections import Counter
from dataclasses import dataclass, replace
from decimal import Decimal
from itertools import accumulate, product
from math import acos, cos, degrees, log, sin
from pathlib import Path

import numpy as np
from scipy.io import loadmat

DEV = ("106a", "114b", "119a", "061b", "078a", "085a", "090a")
TEST = "103a"
# W02 flags in tag seconds. Stop 30 seconds before a flag or file end.
FLAGS = {"106a": 30655, "114b": 23390, "119a": 33470, "061b": 26830,
         "078a": 35600, "085a": 34260}
TOL = Decimal(".002")
HASHES = {name: digest for digest, name in
          (line.split() for line in Path(__file__).with_name("inputs.sha256")
           .read_text().splitlines() if line.strip() and not line.startswith("#"))}


def checked(root, name):
    path = root / name
    if hashlib.sha256(path.read_bytes()).hexdigest() != HASHES[name]:
        raise ValueError(f"Unexpected version of {name}")
    return path


@dataclass
class Call:
    row: int
    tag: str
    role: int
    focal: bool
    clicks: list
    rec: str

    @property
    def gaps(self):
        return [v - u for u, v in zip(self.clicks, self.clicks[1:4])]


def read_calls(path, tags, width):
    # Day-of-year codes uniquely identify dates in these pinned subsets.
    days = {tag[:3] for tag in tags}
    calls = []
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for i, r in enumerate(csv.DictReader(stream), 2):
            tag = r["REC"][2:6]
            if tag[:3] not in days:
                continue
            role = int(r["Whale"])
            focal = float(r["Focal"]) if "Focal" in r else int(role == 1)
            if "Focal" in r and (focal != (role == 1) or
                                 (int(r["IDN"]) != 0) != focal or role < 1):
                raise ValueError(f"Check source assignment at {i}")
            gaps = []
            for k in range(1, min(int(r["nClicks"]), width + 1)):
                gap = Decimal(r[f"ICI{k}"] or 0)
                if gap <= 0:
                    break
                gaps.append(gap)
            clicks = list(accumulate(gaps, initial=Decimal(r["TsTo"])))
            calls.append(Call(i, tag, role, bool(focal), clicks, r["REC"]))
    return calls


def similar(a, b):
    return len(b.clicks) >= 4 and all(abs(x-y) <= TOL for x, y in zip(a.gaps, b.gaps))


def supported(c, earlier):
    same = [b for b in earlier if b.tag == c.tag and b.clicks[0] == c.clicks[0]]
    return (len(same) == 1 and same[0].role == c.role and similar(c, same[0])
            and not any(similar(c, b) for b in earlier if b.tag != c.tag))


def sensors(root, tag):
    year = "14" if tag in DEV[:3] else "16" if tag == TEST else "15"
    path = checked(root, f"S06/sw{year}_{tag}prh10.mat")
    m = loadmat(path, squeeze_me=True, variable_names=["p", "pitch", "head", "fs"])
    if m["fs"] != 10:
        raise ValueError("Expected 10 Hz")
    data = np.column_stack([m["p"], m["pitch"], m["head"]])
    return data[:min(len(data), 10 * FLAGS.get(tag, len(data))) - 300]


def angle(data, i, j):
    """Angle between the two forward unit vectors, including near vertical."""
    _, p, h = data[i]
    _, q, k = data[j]
    dot = sin(p)*sin(q) + cos(p)*cos(q)*cos(h-k)
    return degrees(acos(max(-1, min(1, dot))))


@dataclass
class Event:
    row: int
    context: list
    cue: float
    turn: float
    isolated: bool
    agreed: bool


def select(tag, calls, audit, data):
    """Apply attribution and coverage vetoes before spacing forecasts."""
    local = [c for c in calls if c.tag == tag]
    other = [c for c in calls if c.tag != tag and c.tag[:3] == tag[:3]]
    earlier = [c for c in audit if c.tag[:3] == tag[:3]]
    marks = sorted((x, c.row) for c in local for x in c.clicks)
    counts = Counter()
    queue = []
    for c in local:
        if c.focal:
            counts["focal"] += 1
        elif len(c.clicks) < 4:
            counts["short"] += 1
        elif not all(Decimal(".015") <= x <= Decimal(".600") for x in c.gaps):
            counts["gap"] += 1
        else:
            queue.append(c)
    chosen = []
    until = -1
    for c in sorted(queue, key=lambda a: (a.clicks[3], a.row)):
        start, _, _, t = c.clicks[:4]
        nearby = [b for b in local if b.row != c.row and start-10 <= b.clicks[0] <= t]
        lo = bisect_left(marks, (start-TOL,))
        hi = bisect_right(marks, (t, float("inf")))
        if any(r != c.row and any(abs(x-v) <= TOL for v in c.clicks[:4])
               for x, r in marks[lo:hi]):
            counts["competing"] += 1
        elif any(abs(b.clicks[0]-start) <= 1 and similar(c, b) and
                 b.clicks[3] <= t for b in nearby):
            counts["echo"] += 1
        elif any(similar(c, b) for b in other):
            # Retrospective duplicate screen only. Recorder clocks can differ.
            counts["cross"] += 1
        else:
            s, i = int(10*start), int(10*t)
            if s < 100 or i+50 >= len(data) or not np.isfinite(data[s-100:i+51]).all():
                counts["coverage"] += 1
                continue
            if t <= until:
                counts["cooldown"] += 1
                continue
            until = t+5
            prior = Counter(b.focal for b in nearby if b.clicks[0] < start)
            depth, pitch, _ = data[i]
            context = [depth, pitch, (depth-data[i-50, 0])/5,
                       angle(data, i-10, i), angle(data, i-50, i),
                       angle(data, i-100, i-50), angle(data, s, i),
                       prior[True], prior[False], log(t-start)]
            a, b, d = c.gaps
            chosen.append(Event(c.row, context, log((a+b)/(2*d)), angle(data, i, i+50),
                                all(b.clicks[0] < start-1 for b in nearby),
                                supported(c, earlier)))
    counts["scored"] = len(chosen)
    if counts.total() != len(local):
        raise ValueError(f"{tag}: unaccounted calls")
    print(tag, len(local), "rows", len(marks), "marks", len(other), "other-tag rows", dict(counts))
    return chosen


def ridge(train):
    x, y = train[:, :-1], train[:, -1]
    center, scale = x.mean(axis=0), x.std(axis=0)
    scale[scale == 0] = 1
    z = (x-center)/scale
    beta = np.linalg.solve(z.T @ z + 10*np.eye(z.shape[1]), z.T @ (y-y.mean()))

    def predict(test):
        return np.clip(y.mean() + ((test-center)/scale) @ beta, 0, 180)

    return predict, beta[-1]


def alignment(tag, test, predict):
    """Post-transfer sensitivity check. Keep training and context unchanged."""
    x, y = test[:, :-1].copy(), test[:, -1]
    ratio = np.exp(x[:, -1])
    real = np.mean(abs(predict(x) - y))
    errors = []
    for k in range(1, len(x)):
        x[:, -1] = np.roll(test[:, -2], k)
        errors.append(np.mean(abs(predict(x) - y)))
    if errors:
        better = sum(v <= real + 1e-10 for v in errors)
        print(tag, f"ratio min/median/max {min(ratio):.3f}/{np.median(ratio):.3f}/{max(ratio):.3f}",
              f"fixed-model shifts MAE {np.mean(errors):.6f}, as good {better}/{len(errors)}")


def matrix(group, mode):
    # Columns: baseline context, optional cue, measured turn.
    cue = np.array([e.cue for e in group])
    x = np.array([e.context for e in group])
    if mode != "base":
        x = np.column_stack((x, np.roll(cue, int(mode == "shift"))))
    return np.column_stack((x, [e.turn for e in group]))


def transfer_controls(calls, group, test, predict, baseline, actual, details):
    """Post hoc comparisons on the same transfer windows, without refitting."""
    by_row = {c.row: c for c in calls}
    marks = [by_row[e.row] for e in group]
    rec = np.array([c.rec for c in marks])
    duration = [sum(c.gaps) for c in marks]
    x, y = test[:, :-1].copy(), test[:, -1]
    base_err, real_err = abs(baseline - y), abs(actual - y)
    x[:, -1] = 0  # log(1), with context and duration unchanged
    print(f"Constant ratio MAE {np.mean(abs(predict(x) - y)):.6f}")
    gain = base_err - real_err
    for name in sorted(set(rec)):
        if any(rec != name):
            print("Omit", name, f"gain {gain[rec != name].mean():+.6f}")

    indices = []
    matched = []
    for i, t in enumerate(duration):
        donors = [j for j, u in enumerate(duration) if j != i and rec[j] == rec[i]
                  and max(t, u) <= Decimal("1.10") * min(t, u)]
        if not donors:
            continue
        swapped = np.tile(x[i], (len(donors), 1))
        swapped[:, -1] = test[donors, -2]
        error = np.mean(abs(predict(swapped) - y[i]))
        indices.append(i)
        matched.append((base_err[i], real_err[i], error))
        if details:
            print("Target", group[i].row, "donors", *(group[j].row for j in donors))
    segments = rec[indices]
    missing = np.ones(len(group), dtype=bool)
    missing[indices] = False
    print("Matched", len(matched), "unmatched", missing.sum(),
          "segments with matches", len(set(segments)))
    if missing.any():
        print("Unmatched MAE base/cue", f"{base_err[missing].mean():.6f}",
              f"{real_err[missing].mean():.6f}")
    if matched:
        errors = np.array(matched)
        print("Matched MAE base/cue/substitute", *(f"{v:.6f}" for v in errors.mean(axis=0)))
        for name in sorted(set(segments)):
            if any(segments != name):
                _, real, other = errors[segments != name].mean(axis=0)
                print("Matched without", name, f"substitute minus cue {other-real:+.6f}")


def report(groups, targets, details=False, diagnose=False, controls=None):
    # Train anew for each date and for the rotation. Never train on TEST.
    losses = []
    subsets = {"quiet": [], "isolated": [], "agreed": []}
    for tag in targets:
        group = groups[tag]
        preds = []
        for mode in ("base", "cue", "shift"):
            train = np.vstack([matrix(g, mode) for key, g in groups.items()
                               if key != tag and key != TEST])
            test = matrix(group, mode)
            predict, slope = ridge(train)
            pred = predict(test[:, :-1])
            if mode == "cue":
                coefficient = slope
                if diagnose:
                    alignment(tag, test, predict)
                if controls is not None:
                    transfer_controls(controls, group, test, predict, preds[0], pred, details)
            preds.append(pred)
        errors = np.abs(np.array(preds).T - test[:, -1:])
        losses.append(errors.mean(axis=0))
        masks = ([e.context[4] < 5 for e in group], [e.isolated for e in group],
                 [e.agreed for e in group])
        for name, mask in zip(subsets, masks):
            if any(mask):
                subsets[name].append(errors[mask])
        print(tag, len(group), "MAE base/cue/shift", *(f"{v:.6f}" for v in losses[-1]),
              f"slope {coefficient:.6f}", "cue wins", sum(errors[:, 1] < errors[:, 0]),
              "losses", sum(errors[:, 1] > errors[:, 0]))
        if details:
            print("row log_ratio prior5 quiet isolated S01 actual base cue shift abs_base abs_cue")
            for i, e in enumerate(group):
                print(e.row, f"{e.cue:.6f} {e.context[4]:.6f}",
                      *(int(m[i]) for m in masks[:2]), int(e.agreed) if tag != TEST else "-",
                      *(f"{v:.6f}" for v in [e.turn, *np.array(preds)[:, i], *errors[i, :2]]))
    base, cue, shift = np.mean(losses, axis=0)
    print(f"Equal dates: {base:.6f} {cue:.6f} {shift:.6f} gain {base-cue:+.6f}")
    if diagnose:
        ratios = [np.exp(e.cue) for tag in targets for e in groups[tag]]
        print(f"{len(ratios)} windows, pooled median ratio {np.median(ratios):.6f}")
    for name, values in subsets.items():
        if values:
            b, c, _ = np.mean([v.mean(axis=0) for v in values], axis=0)
            print(name, sum(map(len, values)), "on", len(values), "dates",
                  f"{b:.6f} {c:.6f} gain {b-c:+.6f}")
    if len(losses) > 1:
        gains = np.array([b-c for b, c, _ in losses])
        flips = sum(np.dot(signs, gains) >= gains.sum()-1e-10
                    for signs in product((-1, 1), repeat=len(gains)))
        print(f"Sign flips >= observed: {flips}/{2**len(gains)}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--events", action="store_true")
    parser.add_argument("--transfer", action="store_true")
    parser.add_argument("--controls", action="store_true", help="extra checks on the transfer date")
    args = parser.parse_args()
    if args.controls and not args.transfer:
        parser.error("--controls requires --transfer")
    tags = DEV + (TEST,) if args.transfer else DEV
    calls = read_calls(checked(args.root, "retag.csv"), tags, 40)
    audit = read_calls(checked(args.root, "S01/sperm-whale-dialogues.csv"), DEV, 28)
    groups = {}
    for tag in tags:
        events = select(tag, calls, audit, sensors(args.root, tag))
        if events:
            groups[tag] = events
    dev = {k: g for k, g in groups.items() if k != TEST}
    print("Development")
    report(dev, dev, args.events, diagnose=True)
    biggest = max(dev, key=lambda k: len(dev[k]))
    kept = {k: g for k, g in dev.items() if k != biggest}
    print("Refit without", biggest)
    report(kept, kept)
    if args.transfer:
        print("Transfer")
        if TEST in groups:
            report(groups, [TEST], args.events, diagnose=True, controls=calls if args.controls else None)
        else:
            print("No eligible transfer windows")

    # Secondary diagnostic specified after development in bend-audit.md.
    curved = {k: [replace(e, context=e.context + [e.context[-1]**2]) for e in g]
              for k, g in groups.items()}
    print("Squared log duration: development")
    report(curved, dev)
    if TEST in curved:
        print("Squared log duration: transfer")
        report(curved, [TEST])


if __name__ == "__main__":
    main()
