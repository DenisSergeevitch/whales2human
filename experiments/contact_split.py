"""T-550. One filmed birth. See contact-split-plan.md for the fixed test."""
import argparse
import csv
import hashlib
from bisect import bisect_right
from collections import Counter, defaultdict
from decimal import Decimal
from itertools import accumulate, pairwise, product
from math import prod
from pathlib import Path
from statistics import fmean
from typing import NamedTuple

import pymupdf

PDF = "8362ef3aa5ee34d59798df95f318f57b873a36b1113f38ebe309c3f3eccd8df0"
CSV = "a5be2fc8c5f35efd3b5f815de7c9fcd4791e1e1e1e7eda8c116e399372f1e5b7"
ROWS = "Rounder Aurora Ariel Atwood Snow Soursop Accra YoY Fruit Allan Lady".split()
KNOWN = [w for w in ROWS if w not in ("Ariel", "YoY")]
ORIGIN = {282: 1185, 283: 1618}  # T-237, seconds after delivery
NS = 10**9


def contacts(path):
    """Match individual S8B dots to visible S8D times."""
    with pymupdf.open(path) as pdf:
        ink = pdf[29].get_drawings()
    # T-237's middle S8D panel, 24 min at 480.562 pt, 10.783 pt per 3 min.
    times = sorted(1440 + (p["items"][0][1].x - 480.562) * 180 / 10.783
                   for p in ink[9822:10508] if p["fill"] and len(p["items"]) == 3
                   and abs(p["rect"].width - .68) < .02)
    dots = []
    for p in ink:
        r = p["rect"]
        if not (p["fill"] and len(p["items"]) == 8 and abs(r.width - 1.198) < .003
                and 250 < r.x0 < 334 and 73 < r.y0 < 239):
            continue
        # Top edges of Yes and No markers are 11.617 points apart in each row.
        row = round((r.y0 - 79.26) / 15.334)
        y = r.y0 - 15.334 * row
        if min(abs(y - 73.453), abs(y - 85.070)) > .01:
            raise ValueError("Unexpected S8B level")
        dots.append((p["items"][0][1].x, ROWS[row], int(y < 79.26)))
    xs, frames = [], []
    for x, w, y in sorted(dots):
        if not xs or x - xs[-1] > .01:
            xs.append(x)
            frames.append({})
        if w in frames[-1]:
            raise ValueError("Duplicate whale in frame")
        frames[-1][w] = y
    scale = (times[-1] - times[0]) / (xs[-1] - xs[0])
    error = max(abs(t - times[0] - scale * (x - xs[0]))
                for t, x in zip(times, xs, strict=True))
    if len(times) != 424 or error > .05:
        raise ValueError("Check panel alignment")
    print("S8B dots, frames, max clock discrepancy (s)", len(dots), len(xs), round(error, 5))
    print("yes/seen", " ".join(f"{w} {sum(f.get(w, 0) for f in frames)}/"
                               f"{sum(w in f for f in frames)}" for w in ROWS))
    return dict(zip(times, frames, strict=True))


class Trial(NamedTuple):
    t: int
    frames: tuple
    group: float
    whales: dict  # E, L, outcome, H


def grid(video, target="nearest"):
    times = list(video)

    def at(t):
        s = min(times, key=lambda x: abs(t - x))
        return s if abs(s - t) <= 1 else None

    counts, missing = Counter(), Counter()
    result = []
    for t in range(5 * (int(times[0]) // 5 + 1), int(times[-1]) + 1, 5):
        follow = [s for s in times if abs(s - t - 5) <= 1]
        outcome = {"first": min(follow, default=None), "last": max(follow, default=None),
                   "nearest": at(t+5)}[target]
        stamps = at(t-8), at(t-3), outcome
        early, last, future = (video.get(s, {}) for s in stamps)
        past = [w for w in KNOWN if w in early and w in last]
        seen = [w for w in past if w in future]
        missing["no history"] += len(KNOWN) - len(past)
        missing["no follow-up"] += len(past) - len(seen)
        missing["complete"] += len(seen)
        if "Allan" not in past or len(past) < 3:
            counts["history"] += 1
        elif "Allan" not in seen or len(seen) < 3:
            counts["follow-up"] += 1
        else:
            counts["eligible"] += 1
            g = fmean(last[w] for w in past)
            whales = {w: (early[w], last[w], future[w], (1 + early[w] + 2*last[w] + g)/6)
                      for w in seen}
            result.append(Trial(t, stamps, g, whales))
    print("grid", counts.total(), dict(counts), "whale-times", dict(missing))
    return result


class Cue(NamedTuple):
    fifth: int
    line: int
    split: bool
    clash: bool
    first: int


def audio(path):
    calls = defaultdict(dict)
    with path.open(newline="", encoding="utf-8") as f:
        for line, row in enumerate(csv.DictReader(f), 2):
            k = int(row["Recording"].split("-")[1])
            if k not in ORIGIN:
                continue
            start = ORIGIN[k]*NS + round(Decimal(row["TfS"]) * NS)
            gaps = [round(Decimal(row[f"ICI{i}"]) * NS) for i in range(1, 40)]
            n = sum(x > 0 for x in gaps)
            if any(x <= 0 for x in gaps[:n]):
                raise ValueError(f"Missing internal gap at line {line}")
            calls[k][line] = list(accumulate(gaps[:n], initial=start))
    recordings = {}
    for k, rows in calls.items():
        marks = sorted((t, i) for i, xs in rows.items() for t in xs)
        cues = []
        for i, xs in rows.items():
            if len(xs) < 5:
                continue
            a, b, c, d = [y-x for x, y in pairwise(xs[:5])]
            split = 2 * min(a, b) >= 3 * max(c, d)
            clash = any(j != i and abs(x - t) <= 2_000_000
                        for x in xs[:5] for t, j in marks)
            cues.append(Cue(xs[4], i, split, clash, xs[0]))
        starts = [xs[0] for xs in rows.values()]
        recordings[k] = min(starts), max(starts), sorted(cues)
        print("file, rows, marks, prefixes, split, clash", k, len(rows), len(marks),
              len(cues), sum(c.split for c in cues), sum(c.clash for c in cues))
    return recordings


class Case(NamedTuple):
    obs: Trial
    file: int
    cue: Cue


def match(trials, rec, delay=65, shift=0, verbose=False):
    losses = Counter()
    cases = []
    for z in trials:
        right = (z.t - delay)*NS - shift
        left = right - 5*NS
        files = [k for k, (a, b, _) in rec.items() if a <= left and right <= b]
        if len(files) != 1:
            losses["ambiguous" if files else "outside"] += 1
            continue
        k, = files
        cues = rec[k][2]
        j = bisect_right(cues, right, key=lambda c: c.fifth)
        if not j or cues[j-1].fifth <= left:
            losses["no cue"] += 1
            continue
        cases.append(Case(z, k, cues[j-1]))
    if verbose:
        print("delay", delay, "excluded", dict(losses))
    return cases


def errors(obs, split, omit=None):
    """Within each time weight each represented sex equally."""
    by_sex = defaultdict(list)
    for w, (_, last, y, h) in obs.whales.items():
        if w == omit:
            continue
        delta = -.1 if w == "Allan" else .1
        persist = .1 if last else -.1
        combined = min(1, max(0, h + persist + delta*split))
        forecasts = (h, h + delta*split, h + .1*split, h + delta, last, h - delta*split,
                     h + persist, h + persist*split, combined)
        by_sex[w == "Allan"].append(tuple((p-y)**2 for p in forecasts))
    group_means = [tuple(map(fmean, zip(*rows, strict=True))) for rows in by_sex.values()]
    return tuple(map(fmean, zip(*group_means, strict=True)))


def gain(row):
    return row[0] - row[1]


def summary(label, cases, details=False):
    if not cases:
        print(label, "no score")
        return
    scores, bounds, changed = [], [], []
    for z, k, c in cases:
        row = errors(z, c.split)
        scores.append(row)
        g = [gain(errors(z, c.split, w)) for w in [None, *z.whales]]
        bounds.append((min(g), max(g)))
        if c.split:
            changed.append(gain(row))
        if details:
            print("case", z.t, k, c.line, (z.t*NS-c.fifth)/NS, int(c.split), int(c.clash),
                  *(round(s, 5) for s in z.frames), "gain and bounds",
                  *(round(v, 7) for v in (g[0], min(g), max(g))))
            for w, (e, last, y, h) in z.whales.items():
                p = h + c.split * (-.1 if w == "Allan" else .1)
                print("whale", z.t, w, e, last, y, f"{z.group:.10f} {h:.10f} {p:.10f}",
                      f"{(h-y)**2:.10f} {(p-y)**2:.10f}")
    print(label, "times, rows, split, whale-times", len(cases), len({c.cue.line for c in cases}),
          len(changed), sum(len(c.obs.whales) for c in cases))
    print("H sex all-up always-sex last reverse persist persist-split combined",
          *(f"{fmean(v):.7f}" for v in zip(*scores, strict=True)))
    extremes = map(fmean, zip(*bounds, strict=True))
    print("better worse tie", sum(v > 1e-12 for v in changed), sum(v < -1e-12 for v in changed),
          len(scores) - sum(abs(v) > 1e-12 for v in changed),
          "gain, bounds", *(f"{v:.7f}" for v in (fmean(map(gain, scores)), *extremes)))
    print("better/worse for every omission", sum(a > 1e-12 for a, b in bounds),
          sum(b < -1e-12 for a, b in bounds))


def rotate(cases, condition):
    groups = defaultdict(list)
    for z, k, c in cases:
        groups[k, z.whales["Allan"][:2] if condition else ()].append(
            (c.split, gain(errors(z, True))))
    rotations = []
    for rows in groups.values():
        split, gains = zip(*rows, strict=True)
        rotations.append([sum(g for flag, g in zip(split[i:]+split[:i], gains, strict=True) if flag)
                          for i in range(len(rows))])
    actual = sum(r[0] for r in rotations)
    tail = sum(sum(x) >= actual-1e-12 for x in product(*rotations))
    print("state-conditioned" if condition else "within file", "rotations at least as good",
          tail, "/", prod(map(len, rotations)))


def diagnostics(cases, video):
    by_whale, states = defaultdict(list), Counter()
    flags, residuals = [], []
    equal_times, pooled = [], []
    for z, _, c in cases:
        per_time = []
        before = [min(video, key=lambda v: abs(v-t)) for t in (z.t-143, z.t-138)]
        ok = (abs(before[0]-z.t+143) <= 1 and abs(before[1]-z.t+138) <= 1
              and before[1] < c.first/NS - 60)
        for w, (e, last, y, h) in z.whales.items():
            old = [video[v].get(w) for v in before]
            sign = -1 if w == "Allan" else 1
            delta = sign*.1*c.split
            scores = (c.split, y, (h-y)**2, (h+delta-y)**2)
            per_time.append(scores[2:])
            if c.split:
                states[w == "Allan", last, y] += 1
                states["changed decision"] += ((h >= .5) != (h+delta >= .5))
            by_whale[w].append(scores)
            for name, keep in [("new", last == 0), ("stable", e == last),
                               ("pre-stable", ok and None not in old and old[0] == old[1]),
                               ("pre-change", ok and None not in old and old[0] != old[1]),
                               ("sibling", "Aurora" in z.whales and w in ("Allan", "Aurora"))]:
                if keep:
                    by_whale[name].append(scores)
            by_whale["M" if sign < 0 else "F"].append(scores)
        if c.split:
            male = z.whales["Allan"]
            female = fmean(y-h for w, (_, _, y, h) in z.whales.items() if w != "Allan")
            residuals.append((female - (male[2] - male[3]))/2)
        flags.append(gain(errors(z, c.split)))
        equal_times.append(tuple(map(fmean, zip(*per_time, strict=True))))
        pooled.extend(per_time)
    for label, pairs in [("equal per time", equal_times), ("pooled", pooled)]:
        print(label, "H sex", *map(fmean, zip(*pairs, strict=True)))
    females = [errors(z, c.split, "Allan")[:2] for z, _, c in cases]
    print("female means by time H sex", *map(fmean, zip(*females, strict=True)))
    print("after split (male, last, actual)", dict(states))
    print("pooled subsets: n, split, contacts, H, sex, better, worse")
    for name, rows in by_whale.items():
        split, y, h, sex = zip(*rows, strict=True)
        changes = [a-b for a, b in zip(h, sex, strict=True)]
        print(name, len(rows), sum(split), sum(y), round(fmean(h), 7), round(fmean(sex), 7),
              sum(v > 0 for v in changes), sum(v < 0 for v in changes))
    # Average saving over split cases is 2 * delta * mean signed residual - delta**2.
    best = max(0, min(.15, fmean(residuals))) if residuals else 0
    print("optimal adjustment, saving", best, sum(2*best*r-best**2 for r in residuals)/len(cases))
    for k in sorted({x.file for x in cases}):
        summary(str(k), [x for x in cases if x.file == k])
    for m in sorted({x.obs.t//60 for x in cases}):
        keep = [g for x, g in zip(cases, flags, strict=True) if x.obs.t//60 != m]
        if keep:
            print("omit minute", m, "gain", round(fmean(keep), 7))
    rotate(cases, False)
    rotate(cases, True)
    # Swap the male label with one female, only where both are observed.
    for w in KNOWN:
        if w == "Allan":
            continue
        same, swapped = [], []
        for z, _, c in cases:
            if w in z.whales:
                whales = z.whales.copy()
                whales[w], whales["Allan"] = whales["Allan"], whales[w]
                same.append(gain(errors(z, c.split)))
                swapped.append(gain(errors(z._replace(whales=whales), c.split)))
        if same:
            print("swap", w, len(same), round(fmean(same), 7), round(fmean(swapped), 7))


def offsets(trials, rec, delay):
    """Evaluate boundaries and interiors. Shifts are integer or half-integer ns."""
    limits = {-60*NS, 60*NS}
    for a, b, cues in rec.values():
        for z in trials:
            right = (z.t-delay)*NS
            edges = [right-5*NS-a, right-b]
            edges.extend(right-c.fifth-d for c in cues for d in (0, 5*NS))
            limits.update(v for v in edges if abs(v) < 60*NS)
    edges = sorted(limits)
    return [(x, 0) for x in edges] + [((a+b)/2, b-a) for a, b in pairwise(edges)]


def clock(trials, rec, delay):
    shifts = offsets(trials, rec, delay)
    values = {}
    for z in trials:
        base = gain(errors(z, True))
        drops = [gain(errors(z, True, w)) for w in z.whales]
        female = gain(errors(z, True, "Allan"))
        values[z.t] = base, female, 2*base-female, min([base, *drops])
    gains, passed, lengths = [], Counter(), Counter()
    for shift, length in shifts:
        sample = match(trials, rec, delay, shift)
        split = [values[z.t] for z, _, c in sample if c.split]
        n = len(sample)
        if n >= 12 and 5 <= len(split) <= n-5:
            total, female, male, worst = [sum(v)/n for v in zip(*split, strict=True)]
            gains.append((total, n, shift/NS))
            for test, ok in [("positive", total > 1e-12), ("target", total >= .005-1e-12),
                             ("target+both", total >= .005-1e-12 and min(female, male)>1e-12),
                             ("target+both+caller", total >= .005-1e-12
                              and min(female, male, worst)>1e-12)]:
                passed[test] += ok
                lengths[test] += ok*length
    print("clock", delay, "supported/total", len(gains), len(shifts))
    if gains:
        print("gain n shift min/max", min(gains), max(gains))
        print("checks and seconds", [(name, passed[name], length/NS)
                                     for name, length in lengths.items()])


def hindsight(trials, rec):
    """Allow every time its own outcome-optimal sex adjustment, irrespective of cue."""
    scores, gains = {}, {}
    for z in trials:
        row = errors(z, True)
        # Gain at d is 2*r*d - d**2. Recover r from the value at d=.10.
        r = (gain(row) + .01)/.2
        d = min(.15, max(0, r))
        scores[z.t] = (row[0]-2*r*d+d*d, row[6])
        gains[z.t] = row[0]-row[6], gain(row)

    def compare(times):
        return tuple(map(fmean, zip(*(scores[t] for t in sorted(times)), strict=True)))

    print("best per time vs persistence", compare([z.t for z, _, _ in match(trials, rec)]))

    # Each file can cover a window without supplying a fifth click. Remove
    # doubly covered times even if only one of the two files has a cue there.
    def patterns(k):
        a, b, _ = rec[k]
        one = {k: rec[k]}
        seen = set()
        for s, _ in offsets(trials, one, 65):
            cover = frozenset(z.t for z in trials if a+s <= (z.t-70)*NS and (z.t-65)*NS <= b+s)
            cases = match(trials, one, shift=s)
            hits = frozenset(z.t for z, _, _ in cases)
            split = frozenset(z.t for z, _, c in cases if c.split)
            seen.add((cover, hits, split))
        return seen

    first, second = map(patterns, ORIGIN)
    samples = {}
    fixed = []
    for (a, h, s), (b, j, v) in product(first, second):
        times = (h | j) - (a & b)
        if times not in samples:
            samples[times] = sum(gains[t][0] for t in times)
        saved = sum(gains[t][1] for t in (s | v) - (a & b))
        fixed.append((samples[times] - saved)/len(times))
    diff = [(best - persist, len(times)) for times in samples if len(times) >= 12
            for best, persist in [compare(times)]]
    print("independent clocks: file patterns, sets, >=12, sizes, hindsight excess range",
          len(first), len(second), len(samples), len(diff),
          (min(map(len, samples)), max(map(len, samples))), min(diff), max(diff))
    print("fixed rule excess range", min(fixed), max(fixed))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("paper", type=Path)
    parser.add_argument("csv", type=Path)
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args()
    for path, target in [(args.paper, PDF), (args.csv, CSV)]:
        if hashlib.sha256(path.read_bytes()).hexdigest() != target:
            raise ValueError(f"Check input version: {path.name}")
    video = contacts(args.paper)
    trials, rec = grid(video), audio(args.csv)
    for delay in (65, 5):
        cases = match(trials, rec, delay, verbose=True)
        summary("primary" if delay == 65 else "short", cases, args.details)
        summary("no clashes", [x for x in cases if not x.cue.clash])
        if delay == 65 and cases:
            diagnostics(cases, video)
        clock(trials, rec, delay)
    hindsight(trials, rec)
    nominal = {z.t: gain(errors(z, c.split)) for z, _, c in match(trials, rec)}
    for target in ("first", "last"):
        alt = match(grid(video, target), rec)
        summary(target+" follow-up", alt)
        other = {z.t: gain(errors(z, c.split)) for z, _, c in alt}
        print("changed gains", [(t, nominal.get(t), other.get(t)) for t in sorted(nominal | other)
                                if abs(nominal.get(t, 0)-other.get(t, 0)) > 1e-12])


if __name__ == "__main__":
    main()
