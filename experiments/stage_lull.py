"""T-337. Extra quieting in young recipients at a non-wearer's fourth click."""
import argparse
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from itertools import accumulate, combinations, product
from math import log, prod
from pathlib import Path
import sys

import numpy as np
from scipy.io import loadmat
from scipy.optimize import isotonic_regression

sys.path.insert(0, str(Path(__file__).resolve().parent))
from stage_inputs import checked

ADULT = ("114b", "119b", "061b", "085a", "090a")
RELEASE = {"114b": 23390, "119b": 31620, "061b": 26830, "085a": 34260}
S = 10**9
STEP = log(.8)


def ns(value):
    return round(float(value) * S)


@dataclass
class Opening:
    row: int
    other_row: int
    onset: int
    decision: int
    gaps: tuple
    isolated: bool
    pulses: bool

    @property
    def x(self):
        a, b, c = self.gaps
        return max(0., 1 - 2*c/(a+b))


def calls(files, tag):
    marks, starts, candidates = [], [], []
    counts = Counter()
    with files["S01"].open(encoding="utf-8-sig", newline="") as stream:
        for row, r in enumerate(csv.DictReader(stream), 2):
            if r["REC"][2:6] != tag:
                continue
            onset, wearer = ns(r["TsTo"]), int(r["Whale"]) == 1
            gaps = [ns(r[f"ICI{j}"]) for j in range(1, int(r["nClicks"]))]
            if any(g <= 0 for g in gaps):
                raise ValueError(f"Check S01 line {row}")
            seq = list(accumulate(gaps, initial=onset))
            starts.append((onset, wearer))
            marks.extend((t, row) for t in seq)
            if wearer:
                counts["wearer"] += 1
            elif len(gaps) < 3 or min(gaps[:3]) < ns(.015) or sum(gaps[:3]) > 2*S:
                counts["short_or_invalid"] += 1
            else:
                candidates.append((seq[3], row, seq[:4], tuple(gaps[:3])))
    labels = []
    with files["S19A"].open(encoding="utf-8-sig", newline="") as stream:
        for i, r in enumerate(csv.DictReader(stream), 2):
            if r["Tag"] == "sw"+tag and int(r["nClicks"]) >= 4:
                labels.append((i, r, tuple(ns(r[k]) for k in ("TsTo", "ICI1", "ICI2", "ICI3"))))

    marks.sort()
    counts.update(series=len(starts), clicks=len(marks))
    valid = []
    for t, row, seq, g in sorted(candidates):
        matches = [(i, r) for i, r, key in labels
                   if all(abs(a-b) <= 10_000 for a, b in zip(key, (seq[0], *g)))]
        if len(matches) != 1:
            counts["join"] += 1
            continue
        i, r = matches[0]
        if (int(r["Whale"]) <= 1 or r["IDN"] != "0" or
                not (r["Focal"] == "0.0" or (tag == "133b" and r["Focal"] == ""))):
            counts["role"] += 1
            continue
        lo = bisect_left(marks, (seq[0]-ns(.002),))
        hi = bisect_right(marks, (t, float("inf")))
        other = [u for u, j in marks[lo:hi] if j != row]
        if any(abs(u-v) <= ns(.002) for u in other for v in seq):
            counts["conflict"] += 1
            continue
        if any(u <= t and seq[0]-S <= s[0] < seq[0] and
               all(abs(a-b) <= ns(.002) for a, b in zip(g, h))
               for u, _, s, h in candidates):
            counts["copy"] += 1
            continue
        pulse = all(2 < float(r[f"IPI{j}"] or 0) <= 5 for j in range(1, 5))
        valid.append(Opening(row, i, seq[0], t, g, not other, pulse))
    return counts, valid, starts


def features(sensor, fs, k, calls_before, gaps):
    # Only past samples enter the forecast. Each window contains two seconds of steps.
    n = int(2*fs)
    a = np.diff(sensor[k-3*n:k+1, 2:], axis=0).reshape(3, n, 3)
    m = .5*np.log(np.maximum(1e-12, np.mean(np.sum(a*a, axis=2), axis=1)))
    d = sensor[k, :2]
    return np.r_[m[::-1], d, d-sensor[k-n, :2], d-sensor[k-3*n, :2],
                 calls_before, np.log(np.array(gaps[:2])/S)]


def outcome(sensor, fs, k):
    start = k + round(.5*fs)
    delta = np.diff(sensor[start:start+int(2*fs)+1, 2:], axis=0)
    return .5*log(max(1e-12, np.mean(np.sum(delta**2, axis=1))))


def sample(files, tag, shifts):
    counts, valid, starts = calls(files, tag)
    d = loadmat(files[tag], squeeze_me=True, variable_names=["fs", "A", "pitch", "p"])
    fs = float(d["fs"])
    if fs != (12.5 if tag == "133b" else 10) or d["A"].shape != (len(d["p"]), 3):
        raise ValueError("Check sensors for " + tag)
    sensor = np.column_stack((d["p"], d["pitch"], d["A"])).astype(float)
    first, end = 0, len(sensor)
    if tag == "133b":
        first, end = int(np.ceil(2343*fs)), min(end, int(16309*fs))
    if tag in RELEASE:
        end = min(end, int(fs*(RELEASE[tag]-30)))

    selected = []
    tables = defaultdict(list)
    for call in valid:
        if selected and call.decision - selected[-1].decision < ns(2.6):
            counts["close"] += 1
            continue
        for shift in shifts:
            k = int((call.decision + ns(shift)) * fs // S)
            lo, hi = k-int(6*fs), k+round(.5*fs)+int(2*fs)
            if lo < first or hi >= end or not np.isfinite(sensor[lo:hi+1]).all():
                if shift == 0:
                    counts["coverage"] += 1
                    break
                raise ValueError("Check sensitivity coverage")
            onset = call.onset - 10*S if shift == -10 else call.onset
            prior = [b for t, b in starts if onset-10*S <= t < onset]
            counts_before = [sum(prior), len(prior)-sum(prior)]
            z = features(sensor, fs, k, counts_before, call.gaps)
            tables[shift].append(np.r_[z, call.x, outcome(sensor, fs, k)-z[0]])
            if shift == 0:
                # Replace every future sensor value in the available window.
                chunk = sensor[lo:hi+1].copy()
                chunk[k-lo+1:] = np.nan
                frozen = features(chunk, fs, k-lo, counts_before, call.gaps)
                np.testing.assert_array_equal(frozen, z)
                # Post hoc common-rate check. The last history sample is always k.
                stride = round(.4*fs)
                coarse = sensor[lo:hi+1:stride]
                v = features(coarse, 2.5, 15, counts_before, call.gaps)
                tables["coarse"].append(np.r_[v, call.x, outcome(coarse, 2.5, 15)-v[0]])
        else:
            selected.append(call)
    print(tag, "fs", fs, dict(counts), "scored", len(selected),
          "shortened", sum(c.x > 0 for c in selected))
    return selected, {s: np.array(rows) for s, rows in tables.items()}


def fit(train, test, common=True):
    # Last two columns are shortening and target. Equal total weight per date.
    stop = -1 if common else -2
    joined = np.vstack(train)
    x, y = joined[:, :stop], joined[:, -1]
    w = np.concatenate([np.full(len(a), 1/(len(train)*len(a))) for a in train])
    center = w @ x
    scale = np.sqrt(w @ ((x-center)**2))
    scale[scale < 1e-12] = 1
    z = (x-center)/scale
    slope = np.linalg.solve((z.T*w) @ z + .1*np.eye(z.shape[1]), (z.T*w) @ (y-w@y))
    return w@y + ((test[:, :stop]-center)/scale) @ slope


def scores(train, test):
    y, x = test[:, -1], test[:, -2]
    history, common = fit(train, test, False), fit(train, test)
    adjusted = common + STEP*x
    errors = (np.column_stack((np.zeros(len(y)), history, common, adjusted))-y[:, None])**2
    return history, common, adjusted, errors, errors[:, 2]-errors[:, 3]


def hindsight(x, residual):
    # One fitted reduction per distinct positive x, including a lower bound at zero.
    mask = x > 0
    values, index, counts = np.unique(x[mask], return_inverse=True, return_counts=True)
    means = np.bincount(index, residual[mask])/counts
    best = np.maximum(0, isotonic_regression(means, weights=counts).x)
    gain = np.sum(counts*(2*means*best-best**2))/len(x)
    totals = np.cumsum((means*counts)[::-1])
    j = np.argmax(totals)
    print("oracle gain %.9f, levels %d, max residual sum %.6f for x>=%.6f" %
          (gain, len(set(best)), totals[j], values[::-1][j]))


def rotate(x, residual, blocks, gain):
    groups = [np.flatnonzero(blocks == b) for b in np.unique(blocks)]
    # Each cyclic placement contributes a sum of reductions in squared error.
    options = []
    for ix in groups:
        v = STEP*x[ix]
        options.append([np.sum(-2*residual[ix]*np.roll(v, i)-v**2) for i in range(len(ix))])
    rng = np.random.default_rng(4104)
    if prod(map(len, options)) <= 10_000:
        gains = np.array([sum(a) for a in product(*options)])/len(x)
    else:
        draws = sum(rng.choice(a, 9999) for a in options)/len(x)
        gains = np.r_[gain, draws]
        # Enumerate every combination without materializing the full product.
        left = right = np.zeros(1)
        for a in sorted(options, key=len, reverse=True):
            left = np.add.outer(left, a).ravel()
            if len(left) > len(right):
                left, right = right, left
        right.sort()
        cut = (gain-1e-12)*len(x)-left
        hits = np.sum(len(right)-np.searchsorted(right, cut))
        print("exact rotations", hits, "/", len(left)*len(right))
    print("rotation", np.sum(gains >= gain-1e-12), "/", len(gains),
          "mean %.8f" % gains.mean(), "movable", sum(len(g) for g in groups if np.ptp(x[g]) > 0))


def fmt(values):
    return " ".join(f"{number:.9f}" for number in values)


def report(tag, rows, samples, details):
    train = [samples[d][0] for d in ADULT if d != tag]
    test = samples[tag][0]
    history, common, adjusted, errors, gain = scores(train, test)
    print(tag, "MSE persist history common extra, gain", fmt([*errors.mean(0), gain.mean()]),
          "win/loss/tie", *(np.sum(gain * sign > 0) for sign in (1, -1)), np.sum(gain == 0))
    x, y = test[:, -2], test[:, -1]
    raw_gain = y**2-(STEP*x-y)**2
    print(tag, "persistence gain, flat MSE", fmt([raw_gain.mean(), np.mean((STEP*.5-y)**2)]))
    if details:
        for i, r in enumerate(rows):
            print("case", tag, r.row, r.other_row, int(r.decision//(300*S)),
                  fmt([x[i], y[i], history[i], common[i], adjusted[i], gain[i]]))
    if tag in ADULT:
        return gain.mean()
    blocks = np.array([r.decision//(300*S) for r in rows])
    flat = (common + STEP*.5 - y)**2
    print("flat MSE, flat minus extra", fmt([flat.mean(), flat.mean()-errors[:, 3].mean()]))
    print("bias, centered gain, persistence + cue MSE", fmt([
        (common-y).mean(), (common-y).var()-(adjusted-y).var(), np.mean((STEP*x-y)**2)]))
    print("block  n  gain  gain-without")
    for b in np.unique(blocks):
        keep = blocks != b
        print(b, sum(~keep), fmt([gain[~keep].mean(), gain[keep].mean()]))
    for label, mask in [
        ("not falling", test[:, 0] >= test[:, 1]),
        ("isolated", np.array([r.isolated for r in rows])),
        ("pulses", np.array([r.pulses for r in rows])),
        ("shortening", x > 0),
    ]:
        print(label, sum(mask), fmt([*errors[mask].mean(0), gain[mask].mean()]) if mask.any() else "NA")
    for shift in (-10, -.5, .5):
        alt = scores(train, samples[tag][shift])
        shifted = samples[tag][shift][:, -1]
        print("shift", shift, "MSE, gain, persistence gain",
              fmt([*alt[-2].mean(0), alt[-1].mean(), np.mean(shifted**2-(STEP*x-shifted)**2)]))
    rotate(x, common-y, blocks, gain.mean())
    hindsight(x, common-y)
    print("omit largest x", [r.row for i, r in enumerate(rows) if x[i] == x.max()])
    keep = x < x.max()
    hindsight(x[keep], (common-y)[keep])
    # Post hoc: was the apparent benefit over persistence timing-specific?
    leave = [raw_gain[blocks != b].mean() for b in np.unique(blocks)]
    print("persistence flat MSE, gain, centered gain, deletion range",
          fmt([np.mean((STEP*.5-y)**2), raw_gain.mean(), y.var()-(STEP*x-y).var(),
               min(leave), max(leave)]))
    rotate(x, -y, blocks, raw_gain.mean())
    slow = scores([samples[d]["coarse"] for d in ADULT], samples[tag]["coarse"])
    print("common rate MSE and gain", fmt([*slow[-2].mean(0), slow[-1].mean()]))
    return gain.mean()


def paired(path, young, rows, train, test):
    """Retrospective assignment audit only. Use S19A clocks on both devices."""
    tags = ("078a", "078b") if young == "078c" else ("133a",)
    data = defaultdict(list)
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for i, r in enumerate(csv.DictReader(stream), 2):
            tag = r["Tag"][2:]
            if tag not in (*tags, young) or int(r["nClicks"]) < 4:
                continue
            g = [ns(r[f"ICI{j}"]) for j in (1, 2, 3)]
            if min(g) >= ns(.015) and sum(g) <= 2*S:
                data[tag].append((i, ns(r["TsTo"]), g, r["Focal"] == "1.0"))
    gain = scores(train, test)[-1]
    for tag in tags:
        links = [(i, j, round((t-u)/S), f) for i, t, a, _ in data[young]
                 for j, u, b, f in data[tag] if max(abs(x-y) for x, y in zip(a, b)) <= ns(.001)]
        counts = Counter(z for _, _, z, _ in links)
        mode, n = counts.most_common(1)[0]
        print("link", tag, "offset", mode, "matches", n, "nearby",
              sum(v for k, v in counts.items() if 1 <= abs(k-mode) <= 10))
        if n < 5 or list(counts.values()).count(n) != 1:
            continue
        keep = [(i, j) for i, j, k, f in links if k == mode and f]
        unique = {i: j for i, j in keep if sum(a == i or b == j for a, b in keep) == 1}
        used = [idx for idx, c in enumerate(rows) if c.other_row in unique]
        print("other wearer", len(unique), "scored pairs (S01, partner S19A)",
              [(rows[i].row, unique[rows[i].other_row]) for i in used],
              "gain", fmt([gain[used].mean()]) if used else "NA")


def credit_audit(path, rows, samples, young):
    """Retrospective duplicate screen on context, never used to pick a new cue."""
    groups = defaultdict(list)
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for i, r in enumerate(csv.DictReader(stream), 2):
            tag, n = r["REC"][2:6], int(r["nClicks"])
            if tag[:3] in {d[:3] for d in rows} and n >= 2 and r["Whale"] == "1":
                g = [ns(r[f"ICI{j}"]) for j in range(1, n)]
                groups[tag[:3], n].append((tag, ns(r["TsTo"]), i, g))
    disputed = set()
    for group in groups.values():
        for a, b in combinations(group, 2):
            if a[0] != b[0] and max(abs(x-y) for x, y in zip(a[3], b[3])) <= ns(.002):
                disputed.update((a[:3], b[:3]))
    clean, removed = {}, []
    for tag, calls_on_tag in rows.items():
        starts = [t for d, t, _ in disputed if d == tag]
        keep = [not any(r.onset-10*S <= t < r.onset for t in starts) for r in calls_on_tag]
        removed.extend(r.row for r, ok in zip(calls_on_tag, keep) if not ok)
        clean[tag] = samples[tag][0][keep]
    print("disputed", len(disputed), "remove S01 histories", removed)
    for tag in rows:
        test = clean[tag]
        _, common, _, errors, gain = scores([clean[d] for d in ADULT if d != tag], test)
        print("clean", tag, len(test), fmt([*errors.mean(0), gain.mean()]))
        if tag == young:
            hindsight(test[:, -2], common-test[:, -1])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("--calf", action="store_true")
    parser.add_argument("--cases", action="store_true")
    args = parser.parse_args()
    young = "133b" if args.calf else "078c"
    tags = (*ADULT, young)
    files = checked(args.directory, tags)
    samples, rows = {}, {}
    for tag in tags:
        shifts = (0, -10, -.5, .5) if tag == young else (0,)
        rows[tag], samples[tag] = sample(files, tag, shifts)
    if args.cases:
        print("case tag S01 S19A block x actual history common extra gain")
    gains = [report(t, rows[t], samples, args.cases) for t in tags]
    paired(files["S19A"], young, rows[young], [samples[d][0] for d in ADULT], samples[young][0])
    credit_audit(files["S01"], rows, samples, young)
    print("adult mean gain %.9f, young minus adult %.9f" %
          (np.mean(gains[:-1]), gains[-1]-np.mean(gains[:-1])))
    for omit in ADULT:
        adults = [d for d in ADULT if d != omit]

        def refit(t):
            return scores([samples[d][0] for d in adults if t != d], samples[t][0])[-1].mean()

        a, b = np.mean([refit(d) for d in adults]), refit(young)
        print("omit", omit, "adult, young, contrast", fmt([a, b, b-a]))


if __name__ == "__main__":
    main()
