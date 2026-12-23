"""Forecast ten seconds of pitch motion from another voice's opening.

See three-click-pitch-plan.md for the decision rule. No downloads. One primary
recorder per date. Additional annotations only flag possible source problems.
"""
import argparse
import csv
import hashlib
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal
from itertools import accumulate, product
from math import ceil, log2
from pathlib import Path
from statistics import median

import numpy as np
from scipy.io import loadmat

HERE = Path(__file__).resolve().parent
TRAIN = ("106a", "114b", "119a", "061b", "078a", "085a", "090a")
TEST = "103a"
# W02 flags in file seconds, with a 30 s safety margin before suspected release.
RELEASE = {"106a": 30655, "114b": 23390, "119a": 33470, "061b": 26830,
           "078a": 35600, "085a": 34260}
HASHES = {}
for manifest in ("inputs.sha256", "motion-transfer.sha256"):
    for line in (HERE / manifest).read_text().splitlines():
        digest, key = line.split(maxsplit=1)
        if HASHES.setdefault(key, digest) != digest:
            raise ValueError(f"Conflicting hashes for {key}")


def checked(folder, name):
    path = folder / name
    with path.open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != HASHES[name]:
            raise ValueError(f"{name} differs from the recorded SHA-256")
    return path


def rows(folder, name, tags):
    """Include other tags for the audit. Day numbers identify dates in this release."""
    data = defaultdict(list)
    days = {t[:3] for t in tags}
    with checked(folder, name).open(encoding="utf-8-sig", newline="") as stream:
        for i, row in enumerate(csv.DictReader(stream), 2):
            tag = row["REC"][2:6]
            if tag[:3] not in days:
                continue
            # Some series have more reported clicks than interval columns.
            gaps = tuple(Decimal(row[f"ICI{k}"]) for k in range(1, int(row["nClicks"]))
                         if f"ICI{k}" in row)
            data[tag].append((i, row, Decimal(row["TsTo"]), gaps))
    return data


def tag_data(folder, tag):
    year = "16" if tag == TEST else ("14" if tag in TRAIN[:3] else "15")
    path = checked(folder, f"S06/sw{year}_{tag}prh10.mat")
    keys = ("p", "pitch", "roll", "head")
    mat = loadmat(path, variable_names=(*keys, "fs"), squeeze_me=True)
    if mat["fs"] != 10 or any(mat[k].ndim != 1 for k in keys):
        raise ValueError(f"Unexpected sampling on {tag}")
    values = np.column_stack([mat[k] for k in keys])
    values[:, 1:] = np.degrees(values[:, 1:])
    stop = len(values) - 600
    if tag in RELEASE:
        stop = min(stop, 10 * (RELEASE[tag] - 30))
    return values[:stop]


def motion(pitch, halves=False):
    """log(1 + RMS degrees), using only samples inside each window."""
    if halves:
        return min(motion(pitch[:50]), motion(pitch[50:]))
    n = len(pitch)
    x = np.arange(n) - (n - 1) / 2
    residual = pitch - pitch.mean() - x * (x @ pitch / (x @ x))
    spectrum = np.fft.rfft(residual)
    bins = spectrum[n // 50:n // 25 + 1]  # 2..4 for 100 ticks, 1..2 for 50
    return np.log1p(np.sqrt(2 * np.sum(abs(bins)**2)) / n)


def features(sensor, starts, tick, row, halves=False):
    """Only the 20 seconds through the decision feed either forecast."""
    p, pitch, roll, head = sensor[tick-199:tick+1].T
    depth, two, ten = [np.median(p[k-5:k]) for k in (200, 180, 100)]
    shallow = np.cumprod(p[-200:][::-1] <= 10).sum() / 10
    turn = [abs((a[-1] - a[-21] + 180) % 360 - 180) for a in (roll, head)]
    recent = Counter(focal for t, i, focal in starts if tick - 200 < t <= tick and i != row)
    return (motion(pitch[-100:], halves), motion(pitch[-200:-100], halves),
            depth, (depth - two) / 2, (depth - ten) / 10, pitch[-1],
            pitch[-1] - pitch[-21], *turn, shallow, recent[True], recent[False])


@dataclass
class Trial:
    tag: str
    row: int
    tick: int
    cue: float
    agreement: str
    similar: bool
    clear: bool
    partner: int
    distinct: bool | None
    x: tuple
    y: tuple

    @property
    def group(self):
        # Both deployment IDs have wearer 5151.
        return "078a" if self.tag == "085a" else self.tag


def similar_gaps(a, b, ms, n=2):
    return len(b) >= n and all(abs(a[k] - b[k]) * 1000 <= ms for k in range(n))


def click_index(calls):
    return sorted((t, i) for i, _, start, gaps in calls
                  for t in accumulate(gaps, initial=start))


def competing(marks, row, start, tick):
    lo = bisect_left(marks, (start - Decimal(".1"),))
    hi = bisect_right(marks, (Decimal(tick) / 10, float("inf")))
    return any(j != row for _, j in marks[lo:hi])


def pulse_check(calls):
    """Audit only. Compare pulse spacing inside the first three clicks, in ms."""
    starts = {}
    focal = {}
    for i, r, t, gaps in calls:
        if len(gaps) < 2:
            continue
        ipis = [Decimal(r[f"IPI{k}"] or 0) for k in (1, 2, 3)]
        valid = [a for a in ipis if a > 0 and a != 65535]
        if len(valid) >= 2:
            starts[i] = (t, median(valid))
            if r["Focal"] == "1.0":
                focal[i] = (t + sum(gaps[:2]), median(valid))
    flags = {}
    for i, (t, ipi) in starts.items():
        refs = [v for end, v in focal.values() if end < t]
        if len(refs) >= 10:
            flags[i] = abs(ipi - median(refs)) > Decimal(".10")
    checked_focal = [flags[i] for i in focal if i in flags]
    return flags, sum(checked_focal), len(checked_focal)


def partners(calls):
    """Audit only. Select an offset before using the complementary focal codes."""
    openings = {key: [v for v in group if len(v[3]) >= 4 and min(v[3][:4]) > 0]
                for key, group in calls.items()}
    links = defaultdict(list)
    total = decoys = 0
    for tag in TRAIN:
        for alt in sorted(calls):
            if alt == tag or alt[:3] != tag[:3]:
                continue
            matches = [(round(b[2] - a[2]), a, b) for a in openings[tag] for b in openings[alt]
                       if similar_gaps(a[3], b[3], 2, 4)]
            counts = Counter(k for k, _, _ in matches)
            best = counts.most_common(2)
            if not best or best[0][1] < 5 or (len(best) > 1 and best[0][1] == best[1][1]):
                continue
            peak, size = best[0]
            total += size
            decoys += sum(n for k, n in counts.items() if 1 <= abs(k - peak) <= 10)
            for k, a, b in matches:
                if k == peak:
                    links[a[0]].append(b)
                    links[b[0]].append(a)
    print(f"Offset check: {total} at peaks, {decoys} across 20 displaced bins per pair")
    confirmed = {}
    marks = {key: click_index(group) for key, group in calls.items()}
    for i, linked in links.items():
        if len(linked) != 1:
            continue
        j, r, t, g = linked[0]
        if len(links[j]) != 1 or r["Focal"] != "1.0" or r["Whale"] != "1":
            continue
        if max(sum(g[:4]), sum(links[j][0][3][:4])) > 1:
            continue
        if not competing(marks[r["Tag"][2:]], j, t, ceil(t * 10) + 10):
            confirmed[i] = j
    return confirmed


def select(folder, tags):
    calls = rows(folder, "retagged/dswp-2014-2016-retagged-maor-2025.csv", tags)
    original = rows(folder, "S01/sperm-whale-dialogues.csv", TRAIN)
    paired = partners(calls)
    trials = []
    print("tag   starts role_excluded prefix competing coverage spacing scored REC_labels focal_flag/check")
    for tag in tags:
        sensor = tag_data(folder, tag)
        marks = click_index(calls[tag])
        old_marks = click_index(original[tag])
        flags, unusual, eligible = pulse_check(calls[tag])
        starts = [(t * 10, i, r["Focal"] == "1.0") for i, r, t, _ in calls[tag]]
        other = [g for alt in calls if alt != tag and alt[:3] == tag[:3]
                 for _, _, _, g in calls[alt]]
        dropped = Counter()
        recordings = set()
        last = -100
        for i, r, t, g in sorted(calls[tag], key=lambda v: (v[2], v[0])):
            if not (r["Focal"] == "0.0" and r["IDN"] == "0" and int(r["Whale"]) > 1):
                dropped["role"] += 1
                continue
            if len(g) < 2 or any(not 20 <= a * 1000 <= 600 for a in g[:2]) or sum(g[:2]) > 1:
                dropped["prefix"] += 1
                continue
            tick = ceil(t * 10) + 10
            if competing(marks, i, t, tick):
                dropped["competing"] += 1
                continue
            first = tick - 320  # 31 s before onset, one more second to issue
            if first < 0 or tick + 100 >= len(sensor) or not np.isfinite(sensor[first:tick+101]).all():
                dropped["coverage"] += 1
                continue
            if tick - last < 100:
                dropped["spacing"] += 1
                continue
            last = tick
            recordings.add(r["REC"])
            matched = [(j, s) for j, s, u, h in original[tag]
                       if abs(t-u)*1000 <= 1 and similar_gaps(g, h, 1)]
            agreement, clear = "missing", False
            if len(matched) == 1 and matched[0][1]["Whale"] == r["Whale"]:
                j, s = matched[0]
                agreement = "same" if s["REC"] == r["REC"] else "suffix"
                clear = not competing(old_marks, j, t, tick)
            elif matched:
                agreement = "conflict"
            similar = any(similar_gaps(g, h, 2) for h in other)
            # Placebo target ends at ceil(10*t)-1, strictly before onset.
            windows = ((tick, False), (tick - 111, False), (tick, True))
            x = tuple(features(sensor, starts, k, i, half) for k, half in windows)
            y = tuple(motion(sensor[k+1:k+101, 1], half) for k, half in windows)
            trials.append(Trial(tag, i, tick, -log2(float(sum(g[:2]))),
                                agreement if tag != TEST else "NA", similar, clear,
                                paired.get(i, 0), flags.get(i), x, y))
        print(tag, len(starts), *(dropped[k] for k in ("role", "prefix", "competing",
                                                       "coverage", "spacing")),
              len(starts) - dropped.total(), len(recordings), f"{unusual}/{eligible}")
    return trials


def ridge(train, test, y):
    """Unpenalized intercept. Also return the last slope in unscaled units."""
    center = train.mean(axis=0)
    scale = train.std(axis=0)
    scale[scale == 0] = 1
    z = (train - center) / scale
    b = np.linalg.solve(z.T @ z + 10 * np.eye(z.shape[1]), z.T @ (y - y.mean()))
    return y.mean() + (test - center) @ (b / scale), b[-1] / scale[-1]


def stretches(trials):
    blocks = []
    for j, s in enumerate(trials):
        if j == 0 or s.tag != trials[j-1].tag or s.tick - trials[j-1].tick > 1200:
            blocks.append([])
        blocks[-1].append(j)
    return blocks


def transfer_checks(trials, blocks, cue, errors, sound, y, slope):
    """Post-hoc sensitivity of the fixed 2016 predictions to a single stretch."""
    i = np.concatenate(blocks)
    fastest = i[cue[i].argmax()]
    keep = i[i != fastest]
    means = errors[keep, 1:].mean(axis=0)
    print(f"Omit row {trials[fastest].row}: cue SD {cue[keep].std():.4f}, "
          f"gain {1-means[1]/means[0]:+.3%}")
    gains = []
    for block in blocks:
        history, tempo = errors[np.setdiff1d(i, block), 1:].mean(axis=0)
        gains.append(1 - tempo / history)
    print(f"Omit one of {len(blocks)} stretches: {min(gains):+.3%} to {max(gains):+.3%}")
    # Each cyclic order changes one term of the fitted linear predictor.
    losses = []
    for block in blocks:
        e = sound[block] - y[block]
        c = cue[block]
        losses.append([np.sum((e + slope * (np.roll(c, k) - c))**2) for k in range(len(c))])
    total = [sum(parts) for parts in product(*losses)]
    tail = sum(loss <= total[0] + 1e-12 for loss in total)
    print(f"Transfer-only rotations as good: {tail}/{len(total)}")


def evaluate(trials, transfer, variant=0, draws=0, events=False, group_sender=False):
    """Fit on other wearer groups, or all development rows for a transfer."""
    tag = np.array([s.tag for s in trials])
    group = np.array([s.group for s in trials])
    if group_sender:
        group[tag == "090a"] = "078a"  # 5151 wore a second tag on 31 March
    cue = np.array([s.cue for s in trials])
    x = np.array([s.x[variant] for s in trials])
    y = np.array([s.y[variant] for s in trials])
    scored = (tag == TEST) if transfer else (tag != TEST)
    tests = [group == u for u in np.unique(group[scored])]
    by_date = {d: tag == d for d in dict.fromkeys(tag[scored])}

    def predict(matrix):
        estimates = np.full(len(y), np.nan)
        for test in tests:
            estimates[test], _ = ridge(matrix[~test], matrix[test], y[~test])
        return estimates

    def mean_error(predictions):
        return np.mean([np.mean((predictions[m] - y[m])**2) for m in by_date.values()])

    full = np.column_stack((x, cue))
    _, slope = ridge(full[tag != TEST], full[:0], y[tag != TEST])
    base, sound = predict(x), predict(full)
    errors = (np.column_stack((x[:, 0], base, sound)) - y[:, None])**2
    persistence, baseline, added = np.mean([errors[m].mean(axis=0) for m in by_date.values()], axis=0)
    gain = 1 - added / baseline
    print(f"n={scored.sum()} persistence={persistence:.8f} history={baseline:.8f} "
          f"+tempo={added:.8f} gain={gain:+.3%} slope={slope:+.6f}")
    if not draws:
        return
    up = y > x[:, 0]
    for label, prediction in (("History", base), ("+tempo", sound)):
        mae = np.mean([abs(prediction[m] - y[m]).mean() for m in by_date.values()])
        correct = ((prediction > x[:, 0]) == up)[scored].sum()
        print(f"{label} MAE={mae:.8f} direction={correct}/{scored.sum()} "
              f"({up[scored].sum()} increases)")
    changed = (base > x[:, 0]) != (sound > x[:, 0])
    print("Direction changed", changed[scored].sum(), "of", scored.sum())
    distinct = scored & np.array([s.distinct is True for s in trials])
    subset = [errors[m & distinct, 1:].mean(axis=0) for m in by_date.values() if (m & distinct).any()]
    available = sum(s.distinct is not None for s, keep in zip(trials, scored) if keep)
    if subset:
        print(f"Pulse flag {distinct.sum()}/{available} checked across {len(subset)} dates, "
              "history and tempo MSE", *(f"{v:.8f}" for v in np.mean(subset, axis=0)))
    print("tag   n cue_sd   persistence   history      +tempo       helped hurt tied")
    for d, m in by_date.items():
        delta = errors[m, 1] - errors[m, 2]
        print(d, m.sum(), f"{cue[m].std():.4f}", *(f"{v:.8f}" for v in errors[m].mean(axis=0)),
              (delta > 0).sum(), (delta < 0).sum(), (delta == 0).sum())
    if not transfer:
        # Keep equal weight per date even when a wearer supplied two dates.
        contributions = []
        supported = 0
        for u in np.unique(group):
            m = group == u
            supported += int(m.sum() >= 5 and cue[m].std() >= .25)
            contributions.append(sum((errors[q, 1] - errors[q, 2]).mean()
                                     for q in by_date.values() if (q & m).any()))
        flips = [np.dot(sign, contributions) for sign in product((-1, 1), repeat=len(contributions))]
        tail = sum(v >= sum(contributions) - 1e-12 for v in flips)
        print(f"Supported wearer groups {supported}/{len(contributions)}, sign flips {tail}/{len(flips)}")
        # Keep the original out-of-group forecasts. This is a retrospective subset.
        paired = np.array([s.partner > 0 for s in trials])
        print(f"Paired cases with pulse flag {(paired & distinct).sum()}/{paired.sum()}")
        subsets = []
        for d, m in by_date.items():
            idx = m & paired
            if idx.any():
                mse = errors[idx, 1:].mean(axis=0)
                subsets.append((d, mse))
                print("Paired", d, idx.sum(), "history and tempo MSE", *(f"{v:.8f}" for v in mse))
        for omit in (None, "090a"):
            paired_dates = [e for d, e in subsets if d != omit]
            if paired_dates:
                print("Paired date means", "all" if not omit else "without 090a",
                      *(f"{v:.8f}" for v in np.mean(paired_dates, axis=0)))
    blocks = stretches(trials)
    runs = [np.array(g) for g in blocks if len(g) > 1]
    rng = np.random.default_rng(20261220)
    rotated = []
    for _ in range(draws):
        broken = full.copy()
        for g in runs:
            broken[g, -1] = np.roll(cue[g], rng.integers(len(g)))
        rotated.append(mean_error(predict(broken)))
    tail = sum(v <= added + 1e-12 for v in rotated)
    print(f"Local rotations: {sum(scored[g].sum() for g in runs)} scored in multi-case stretches, "
          f"mean MSE {np.mean(rotated):.8f}, as good {tail}/{draws}, "
          f"corrected tail {(1+tail)/(1+draws):.3f}")
    if transfer:
        transfer_checks(trials, [g for g in blocks if scored[g[0]]], cue, errors, sound, y, slope)
    if events:
        print("tag,row,tick,tempo_log2,s01,s01_clear,other_tag,partner_row,pulse_flag,"
              "observed,persistence,history,with_tempo,"
              "history_sq_error,tempo_sq_error")
        for j in np.flatnonzero(scored):
            s = trials[j]
            print(s.tag, s.row, s.tick, f"{s.cue:.8f}", s.agreement, int(s.clear), int(s.similar), s.partner,
                  "NA" if s.distinct is None else int(s.distinct),
                  *(f"{v:.8f}" for v in (y[j], x[j, 0], base[j], sound[j], *errors[j, 1:])), sep=",")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--events", action="store_true", help="print all primary predictions and errors")
    parser.add_argument("--transfer", action="store_true", help="score only the reserved 2016 tag")
    args = parser.parse_args()
    trials = select(args.folder, TRAIN + ((TEST,) if args.transfer else ()))
    dev = [s for s in trials if s.tag != TEST]
    print("Development S01 agreement", dict(Counter(s.agreement for s in dev)),
          "clear", sum(s.clear for s in dev), "other-tag flags", sum(s.similar for s in dev))
    if args.transfer and len(dev) == len(trials):
        print("No transfer opportunities")
        return
    print("Transfer" if args.transfer else "Held-out development forecasts")
    evaluate(trials, args.transfer, draws=999, events=args.events)
    print("Pre-click control")
    evaluate(trials, args.transfer, variant=1)
    print("Weaker half of the ten seconds")
    evaluate(trials, args.transfer, variant=2)
    largest = Counter(s.tag for s in dev).most_common(1)[0][0]
    print("Refit without", largest)
    evaluate([s for s in trials if s.tag != largest], args.transfer)
    print("Original check: exact REC and role, no other-tag lookalike")
    evaluate([s for s in trials if s.tag == TEST or (s.agreement == "same" and not s.similar)],
             args.transfer)
    print("Revised check: matching deployment and role, no S01 competition or other-tag lookalike")
    evaluate([s for s in trials if s.tag == TEST or (s.clear and not s.similar)], args.transfer)
    if not args.transfer:
        print("Hold out 078a, 085a and 090a together")
        evaluate(trials, False, group_sender=True)


if __name__ == "__main__":
    main()
