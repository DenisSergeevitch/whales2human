"""T-1000. Conditional timing of a return under uncertain opening marks."""
import argparse
import csv
import hashlib
import itertools
import math
import random
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal
from pathlib import Path
from statistics import fmean

S19A = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
DEV = ["106a", "114b", "119b", "061b", "078a", "085a", "090b"]
LATER = ["091b", "097a", "100b", "115b", "133a", "134a", "103a"]
S = 10**9
MS = S // 1000
SEED = 548914


@dataclass(frozen=True)
class Call:
    line: int
    tag: str
    rec: str
    role: str
    focal: str
    count: int
    clicks: tuple
    end: int
    complete: bool

    @property
    def start(self):
        return self.clicks[0]


def checked(root, folder, stem, manifests):
    files = {}
    for name in manifests:
        for line in (Path(__file__).parent / name).read_text(encoding="utf8").splitlines():
            digest, path = line.split()
            if path.startswith(folder + "/") and stem in Path(path).name:
                if path in files and files[path] != digest:
                    raise ValueError(f"Conflicting checksums for {path}")
                files[path] = digest
    (path, expected), = files.items()
    with (root / path).open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != expected:
            raise ValueError(f"Unexpected input {path}")
    return root / path


def read(root):
    data = (root / "retag.csv").read_bytes()
    if hashlib.sha256(data).hexdigest() != S19A:
        raise ValueError("Unexpected S19A retag.csv")
    return list(csv.DictReader(data.decode("utf-8-sig").splitlines()))


def inventory(rows, matches=None):
    """Optionally collect same-day shape matches before consulting focal credits."""
    calls, unsafe = [], set()
    by_day = defaultdict(list)
    for i, r in enumerate(rows, 2):
        tag, n = r["Tag"][2:], int(r["nClicks"])
        gaps = [Decimal(r[f"ICI{k}"] or "0") for k in range(1, min(n, 41))]
        start = Decimal(r["TsTo"])
        clicks = tuple(round(t * S) for t in itertools.accumulate(gaps, initial=start))
        complete = n == len(clicks) and n >= 2 and min(gaps) > 0
        end = clicks[-1] if complete else max(*clicks, round((start + Decimal(r["Duration"])) * S))
        a = Call(i, tag, r["REC"], r["Whale"], r["Focal"], n, clicks, end, complete)
        calls.append(a)
        if not complete or not a.role or a.focal not in ("1.0", "0.0"):
            unsafe.add(i)
        for b, other in by_day[tag[:3], n]:
            if b.tag != tag and all(
                abs(g - h) <= Decimal(".002") for g, h in zip(gaps, other)
            ):
                if matches is not None:
                    matches.append(tuple(sorted((a, b), key=lambda c: c.tag)))
                if "1.0" in (a.focal, b.focal):
                    unsafe.update((i, b.line))
        by_day[tag[:3], n].append((a, gaps))
    return calls, unsafe


@dataclass(frozen=True)
class Pause:
    previous: int
    line: int
    origin: int
    first: int
    second: int
    distance: float
    activity: tuple


def blocks(rows, unsafe, why):
    """Yield A start times and B risk sets, keeping the two timing options paired."""
    recs = defaultdict(list)
    danger = [r for r in rows if r.line in unsafe]
    marks = sorted(t for r in rows if r.focal == "1.0" for t in r.clicks)
    for r in rows:
        recs[r.rec].append(r)
    for rec in recs.values():
        parts = []
        for r in sorted(rec, key=lambda c: (c.start, c.line)):
            if not parts or r.start - parts[-1][-1].start > 30*S:
                parts.append([])
            parts[-1].append(r)
        for part in parts:
            safe = [r for r in part if r.line not in unsafe]
            starts = [r.start for r in safe if r.focal == "1.0"]
            last, voices = {}, defaultdict(list)
            for b in part:
                if b.focal != "0.0":
                    continue
                a = last.get(b.role)
                last[b.role] = b
                if a is None:
                    why["first in block"] += 1
                elif not (a.complete and b.complete):
                    why["incomplete"] += 1
                elif b.start <= a.end:
                    why["overlap"] += 1
                elif b.clicks[1] - a.end > 30*S:
                    why["long"] += 1
                elif any(r.start <= b.clicks[1] and a.start <= r.end for r in danger):
                    why["unsafe"] += 1
                else:
                    recent = [r for r in safe if a.start - 10*S <= r.start < a.start]
                    history = (any(r.focal == "0.0" and r.role == b.role for r in recent),
                               any(r.focal == "1.0" for r in recent))
                    dist = min((abs(t - b.start) for t in marks), default=math.inf)
                    voices[b.role].append(Pause(a.line, b.line, a.end, b.start - a.end,
                                                b.clicks[1] - a.end, dist, history))
                    why["scored"] += 1
            if voices:
                yield (part[0].start, max(r.end for r in part), starts, list(voices.values()))


def cue(starts, origin, d, mode):
    t = origin + d
    if mode == "future":
        return bisect_right(starts, t) < bisect_right(starts, t + S)
    lo = max(origin + 1, t - S)
    hi = t - 200*MS if mode == "lead" else t - 1
    return bisect_left(starts, lo) < bisect_right(starts, hi)


def score(group, starts, moved=(), mode="past", cases=None):
    """Conditional log gain. A longer pause can contribute to several denominators."""
    waits = [b.second if b.line in moved else b.first for b in group]
    total = 0.
    for b, d in zip(group, waits):
        risk = [p for p, w in zip(group, waits) if w >= d]
        hits = sum(cue(starts, p.origin, d, mode) for p in risk)
        observed = cue(starts, b.origin, d, mode)
        gain = math.log(2 if observed else 1) - math.log1p(hits / len(risk))
        if cases is not None:
            cases.append((b, int(observed), hits, len(risk), gain))
        total += gain
    return total


def assignments(group, width):
    ids = [b.line for b in group if b.distance <= width * MS]
    if len(ids) > 16:
        raise ValueError("Use the plan's termwise bound for a larger panel")
    for bits in itertools.product((0, 1), repeat=len(ids)):
        yield set(itertools.compress(ids, bits))


def extreme(group, starts, width):
    values = [(score(group, starts, move), sorted(move)) for move in assignments(group, width)]
    return min(values), max(values)


def analyze(tag, rows, unsafe, rng, show, named=(43, 141)):
    why, sums, cases = Counter(), Counter(), []
    panel = list(blocks(rows, unsafe, why))
    print(tag, "calls", len(rows), "declared clicks", sum(r.count for r in rows),
          "unsafe", sum(r.line in unsafe for r in rows), "REC", len({r.rec for r in rows}),
          "blocks scored", len(panel), "B outcomes", dict(why))
    if not panel:
        return None
    for _, _, starts, voices in panel:
        for group in voices:
            sums["gain"] += score(group, starts, cases=cases)
            for mode in ("lead", "future"):
                sums[mode] += score(group, starts, mode=mode)
            if named:
                sums["named"] += score(group, starts, named)
            strata = defaultdict(list)
            for b in group:
                strata[b.activity].append(b)
            sums["activity"] += sum(score(v, starts) for v in strata.values())
            for width in (15, 30):
                low, high = extreme(group, starts, width)
                sums[f"min{width}"] += low[0]
                sums[f"max{width}"] += high[0]
                if show and low[0] != high[0]:
                    print("bounds", tag, width, group[0].line, "move for min/max", low, high)
    if show:
        print("# case tag prior next B1_ms B2_ms nearest_A_ms cue hits risk gain")
        for b, y, h, k, g in cases:
            print("case", tag, b.previous, b.line, b.first/MS, b.second/MS, b.distance/MS,
                  y, h, k, f"{g:.10f}")
    n = len(cases)
    changed = sum(0 < h < k for _, _, h, k, _ in cases)
    won = sum(y and h < k for _, y, h, k, _ in cases)
    observed = sum(y for _, y, *_ in cases)
    expected = sum(h/k for _, _, h, k, _ in cases)
    sums["base"] = sum(math.log(k) for _, _, _, k, _ in cases)
    sums["with"] = sums["base"] - sums["gain"]
    scores = {key: v/n for key, v in sums.items()}
    print(" ", tag, "n O E win loss", n, observed, round(expected, 5), won, changed - won,
          "near 15/30", *(sum(b.distance <= w*MS for b, *_ in cases) for w in (15, 30)),
          "scores", {k: round(v, 7) for k, v in scores.items()})
    shifted = []
    for _ in range(999):
        total = 0.
        for left, right, starts, voices in panel:
            shift = rng.randrange(right - left)
            rot = sorted(left + (s - left + shift) % (right - left) for s in starts)
            total += sum(score(v, rot) for v in voices)
        shifted.append(total/n)
    return scores, shifted, changed, (n, observed, expected, won, changed-won)


def report(tags, calls, unsafe, show):
    rng, result = random.Random(SEED), {}
    for tag in tags:
        r = analyze(tag, [a for a in calls if a.tag == tag], unsafe, rng, show)
        if r is not None:
            result[tag] = r
    values = [r[0] for r in result.values()]
    means = {k: fmean(row[k] for row in values) for k in values[0]}
    print("Equal dates", {k: round(v, 7) for k, v in means.items()})
    print("Pooled n O E win loss", *(round(sum(x), 5) for x in
                                     zip(*(r[3] for r in result.values()))))
    print("Dates varying, changed", sum(r[2] > 0 for r in result.values()),
          sum(r[2] for r in result.values()))
    print("Omit date: nominal, minimum 15 ms")
    for tag in result:
        print(tag, *(round(fmean(r[0][k] for t, r in result.items() if t != tag), 7)
                     for k in ("gain", "min15")))
    rotations = [fmean(x) for x in zip(*(r[1] for r in result.values()))]
    print("Shifts at least nominal / 999", sum(x >= means["gain"] for x in rotations),
          "mean", round(fmean(rotations), 7))
    for k in ("gain", "min15"):
        rng = random.Random(SEED)
        boot = sorted(fmean(row[k] for row in rng.choices(values, k=len(values)))
                      for _ in range(10000))
        print(k, "bootstrap 95%", round(boot[249], 7), round(boot[9749], 7))


def calibration(tags, calls, unsafe, beta=None):
    """After development only. Try a lighter multiplier, keeping doubling primary."""
    import numpy as np

    def scenarios(group, starts, width):
        for moved in assignments(group, width):
            cases = []
            score(group, starts, moved, cases=cases)
            yield sum(y for _, y, *_ in cases), np.array([h/k for _, _, h, k, _ in cases])

    def gain(b, y, p):
        return b*y - np.log1p(np.expm1(np.asarray(b)[..., None]) * p).sum(axis=-1)

    def slope(b, y, p):
        return y - (p / (p + (1-p)*math.exp(-b))).sum()

    panels = {}
    for tag in tags:
        panel = blocks([r for r in calls if r.tag == tag], unsafe, Counter())
        groups = [(v, a) for _, _, a, vs in panel for v in vs]
        if groups:
            panels[tag] = groups
    data = {tag: [next(scenarios(v, a, 0)) for v, a in groups]
            for tag, groups in panels.items()}

    def by_date(fn, b):
        return [sum(fn(b, y, p) for y, p in rows) / sum(len(p) for y, p in rows)
                for rows in data.values()]

    if beta is None:
        left, right = 0., 8.
        for _ in range(55):
            mid = (left + right)/2
            if fmean(by_date(slope, mid)) > 0:
                left = mid
            else:
                right = mid
        beta = left
    gains = by_date(gain, beta)
    print("Multiplier", round(math.exp(beta), 8), "mean gain", round(fmean(gains), 8),
          dict(zip(panels, map(float, np.round(gains, 8)))))
    for width in (15, 30):
        grid = np.linspace(0, 8, 4001)
        best, tail = np.zeros_like(grid), 0.
        pooled = np.zeros((2, 2))
        for tag, groups in panels.items():
            weight = 1 / (len(panels) * sum(len(v) for v, _ in groups))
            limits = np.zeros((2, 2))
            for v, a in groups:
                choices = list(scenarios(v, a, width))
                counts = np.array([(y, y-p.sum()) for y, p in choices])
                limits += [counts.min(axis=0), counts.max(axis=0)]
                if tags == DEV:
                    curves = (gain(grid, y, p) for y, p in choices)
                    # Use one free start assignment per group but a common multiplier.
                    best += weight * np.maximum.reduce(list(curves))
                    tail += weight * max(slope(8, y, p) for y, p in choices)
            print(tag, width, "O and O-E min/max", limits.round(5).tolist())
            pooled += limits
        print("Pooled", width, "O and O-E min/max", pooled.round(5).tolist())
        if tags == DEV:
            if tail >= 0:
                raise ValueError("Need a larger upper endpoint")
            print(width, "best grid multiplier", round(math.exp(grid[best.argmax()]), 6),
                  "gain", round(best.max(), 9), "plus at most", .002**2/32,
                  "slope at 8 at most", round(tail, 6))
    return beta


def pulse_medians(rows, selected, unsafe):
    """Require three positive, measured intervals between pulses on the tag's grid."""
    from fractions import Fraction
    from statistics import median

    grid = 125 if selected[0].tag in ("115b", "133b", "134a") else 120
    medians = {}
    for c in selected:
        if c.line in unsafe:
            continue
        ticks = []
        for j in range(1, 41):
            x = Fraction(rows[c.line-2][f"IPI{j}"] or "0")
            if x > 0 and x != 65535:
                value = Fraction(round(grid*x), grid)
                if abs(x-value) > Fraction(1, 100000):
                    raise ValueError(f"Off-grid IPI on line {c.line}")
                ticks.append(value)
        if len(ticks) >= 3:
            medians[c.line] = median(ticks)
    return medians


def source_check(tags, rows, calls, unsafe):
    """Post hoc only. The return's measured IPI is unavailable to a forecaster."""
    from fractions import Fraction
    from statistics import median

    results = defaultdict(list)
    short = {r.line for r in calls if r.tag in tags and
             any(0 < y-x < 15*MS for x, y in itertools.pairwise(r.clicks))}
    print("Calls with short positive gaps", len(short))

    def record(label, cases):
        n = len(cases)
        changed = sum(0 < h < k for _, _, h, k, _ in cases)
        gain = sum(case[-1] for case in cases)/n if n else None
        print(tag, label, "n changed gain", n, changed, round(gain, 7) if n else "NA")
        if n:
            results[label].append((n, changed, gain))

    for tag in tags:
        selected = [r for r in calls if r.tag == tag]
        cases = []
        for _, _, starts, voices in blocks(selected, unsafe | short, Counter()):
            for group in voices:
                score(group, starts, cases=cases)
        record("no short gaps", cases)
        medians = pulse_medians(rows, selected, unsafe)
        reference = [medians[c.line] for c in selected
                     if c.focal == "1.0" and c.line in medians]
        if len(reference) < 10:
            print("IPI", tag, "insufficient wearer medians", len(reference))
            continue
        center = median(reference)
        far = {i for i, x in medians.items() if abs(x-center) > Fraction(1, 10)}
        for stable in (False, True):
            cases = []
            for _, _, starts, voices in blocks(selected, unsafe, Counter()):
                for group in voices:
                    kept = [b for b in group if b.line in far and (not stable or
                            (b.previous in far and abs(medians[b.line] - medians[b.previous])
                             <= Fraction(1, 20)))]
                    score(kept, starts, cases=cases)
            record("stable IPI" if stable else "far IPI", cases)
    for label, group in results.items():
        n, changed, gains = zip(*group)
        print(label, "n changed varying dates total dates gain", sum(n), sum(changed),
              sum(x > 0 for x in changed), len(n), round(fmean(gains), 7))


def order_check(tags, rows, calls, unsafe):
    """Post hoc timing diagnostic. Never use the later starts for prediction."""
    from fractions import Fraction
    from statistics import stdev

    # Inclusive integer endpoints. Ignore simultaneous starts in both directions.
    bands = [("under 50", 1, 50*MS-1), ("50 to <200", 50*MS, 200*MS-1),
             ("200 to 1000", 200*MS, S), ("under 200", 1, 200*MS-1),
             ("full", 1, S), ("over 1000 to 2000", S+1, 2*S)]
    floors = {"under 200": 200*MS, "200 to 1000": S}
    data, overlap = defaultdict(lambda: defaultdict(list)), Counter()
    pulse_edges = []
    near = known = 0
    for tag in tags:
        selected = [r for r in calls if r.tag == tag]
        ipi = pulse_medians(rows, selected, unsafe)
        by_start = {c.start: c for c in selected if c.focal == "1.0"}
        for _, _, starts, voices in blocks(selected, unsafe, Counter()):
            for group in voices:
                for b in group:
                    d = b.first
                    # Put the actual returning pause first.
                    risk = [b] + [p for p in group if p != b and p.first >= d]
                    lags = [[p.origin+d-a for a in starts if a > p.origin
                             and abs(p.origin+d-a) <= 2*S] for p in risk]
                    if -200*MS in lags[0]:
                        print("A exactly 200 ms after B, B line and risk", b.line, len(risk))
                    for sign, direction in [(1, "before"), (-1, "after")]:
                        same = [[sign*t for t in ts if sign*t > 0] for ts in lags]
                        overlap[direction] += sum(sum(t <= S for t in ts) > 1 for ts in same)
                        for name, lo, hi in bands:
                            cue_here = [any(lo <= t <= hi for t in ts) for ts in same]
                            y, p = int(cue_here[0]), sum(cue_here)/len(risk)
                            term = y, p, math.log1p(y)-math.log1p(p)
                            data[direction, name][tag].append(term)
                            if name in floors and d > floors[name]:
                                data[direction, name+" full room"][tag].append(term)
                    recent = [t for t in lags[0] if 0 < t <= S]
                    if recent:
                        a = by_start[b.origin+d-min(recent)]
                        if a.line in ipi and b.line in ipi:
                            known += 1
                            diff = abs(ipi[a.line]-ipi[b.line])
                            near += diff <= Fraction(1, 10)
                            if diff == Fraction(1, 10):
                                pulse_edges.append((a.line, b.line))
                            if b.line == 3190:
                                print("A and B pulse intervals at", a.line, b.line,
                                      *(round(float(ipi[j]), 6) for j in (a.line, b.line)))
                                other = calls[b.line-2]
                                gaps = [v-u for u, v in itertools.pairwise(a.clicks)]
                                gaps_b = [v-u for u, v in itertools.pairwise(other.clicks)]
                                print("Gap differences in ms", [(u-v)/MS for u, v in zip(gaps, gaps_b)])
    print("Risk queries with multiple A starts in one second", dict(overlap))
    print("B within 0.10 ms of preceding A / measured joins", near, known)
    print("Exactly 0.10 ms apart", pulse_edges)
    for (direction, band), dates in data.items():
        all_rows = [r for terms in dates.values() for r in terms]
        y, p, _ = zip(*all_rows)
        gains = {k: fmean(term[2] for term in v) for k, v in dates.items()}
        mean = fmean(gains.values())
        print(direction, band, "ms, n O E gain", len(y), sum(y), round(sum(p), 5), round(mean, 7))
        if direction == "before" and band in ("full", "200 to 1000"):
            # Two-sided 95% Student interval, 6 df. Illustrative with reused dates.
            if len(gains) != 7:
                raise ValueError("Need seven dates for this critical value")
            half = 2.446911851 * stdev(gains.values()) / math.sqrt(7)
            print("t95", round(mean-half, 7), round(mean+half, 7))
            if "133a" in gains:
                print("Omit both May 2016 dates", round(fmean(
                    v for k, v in gains.items() if k not in ("133a", "134a")), 7))


def self_test():
    """Two scheduled B returns with no reaction. A can still appear useful."""
    p = Pause(1, 2, 0, 3*S, 4*S, 0, ())
    q = Pause(3, 4, 10*S, 3500*MS, 4*S, S, ())
    starts = [2500*MS]
    # At 3 s two pauses are still open. Only the first has the cue.
    assert math.isclose(score([p, q], starts), math.log(4/3))
    # Move that start to 4 s. At 3.5 s the second returns without the cue,
    # against the first which is still cued at the inclusive one-second edge.
    assert math.isclose(score([p, q], starts, {2}), math.log(2/3))
    assert extreme([p, q], starts, 15)[0][1] == [2]
    assert score([q], starts) == 0
    assert not cue([0], 0, S, "past") and not cue([S], 0, S, "past")
    assert cue([S], 0, 2*S, "past") and not cue([S], 0, 2*S+1, "past")
    assert cue([S], 0, S+200*MS, "lead") and not cue([S], 0, S+200*MS-1, "lead")
    assert not cue([S], 0, S, "future") and cue([2*S], 0, S, "future")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--cases", action="store_true")
    parser.add_argument("--order", action="store_true", help="compare both orders after scoring")
    parser.add_argument("--calibrate", action="store_true", help="post hoc sensitivity (NumPy)")
    parser.add_argument("--panel", choices=("dev", "later", "both"), default="both")
    args = parser.parse_args()
    self_test()
    rows = read(args.root)
    calls, unsafe = inventory(rows)
    print("S19A calls", len(calls), "unsafe", len(unsafe))
    if args.panel != "later":
        report(DEV, calls, unsafe, args.cases)
        source_check(DEV, rows, calls, unsafe)
        if args.order:
            order_check(DEV, rows, calls, unsafe)
    if args.panel != "dev":
        report(LATER, calls, unsafe, args.cases)
        source_check(LATER, rows, calls, unsafe)
        if args.order:
            order_check(LATER, rows, calls, unsafe)
    if args.calibrate:
        fitted = calibration(DEV, calls, unsafe)
        if args.panel != "dev":
            calibration(LATER, calls, unsafe, fitted)
