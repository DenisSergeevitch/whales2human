"""T02. Within-window contrasts of relative click level and arrival time on two tags."""

import argparse
import sys
from collections import Counter
from dataclasses import dataclass
from functools import cache
from itertools import combinations, product
from math import log10
from pathlib import Path
from statistics import median

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sensor_shape as prior  # noqa: E402

MODES = ("primary", "no_clip", "strict", "1ms", "repeak", "rms", "shift")
MS = 60  # samples at 60 kHz


@dataclass(frozen=True)
class Pulse:
    peak: float
    rms: float
    offset: int
    snr: float
    clipped: bool
    isolated: bool


def pulse(samples, t, isolated):
    # Same local mean, background and saturation flag as sensor_shape.measure.
    x = prior.cut(samples, t, 60000)
    if len(x) != 1500:
        raise ValueError("Incomplete window")
    y = x[1080:1321]
    centered = y - y.mean()
    k = int(np.argmax(np.abs(centered)))
    amp = float(abs(centered[k]))
    rms = float(np.sqrt(np.mean(centered**2)))
    noise = float(np.std(x[:900]))
    clipped = max(abs(x[1080 + k - 105 : 1080 + k + 105])) >= 0.999
    return Pulse(amp, rms, k - 120, amp / noise if noise else 0, clipped, isolated)


def measure(group, calls, audio):
    out = {}
    for a, b, _ in group:
        for c in (a, b):
            for i, t in enumerate(c.marks[:3]):
                isolated = all(u.row == c.row or min(abs(u.marks - t)) > 300 for u in calls[c.file])
                for shift in (0, 1800):
                    out[c.key, i, shift] = pulse(audio[c.file], int(t) + shift, isolated)
    return out


def gap_contrast(x, y, levels, mode, rotated):
    """Return one result for X then Y. Rotate level/quality only, never arrival marks."""
    strict = mode == "strict"
    moved = 1800 if mode == "shift" else 0
    dl, dt, elapsed = [], [], []
    clips = 0
    for i in range(3):
        views = [levels[rotated[c.key], i, moved] for c in (x[0], x[1], y[0], y[1])]
        if any(not p.isolated or p.snr < (5 if strict else 3) for p in views):
            continue
        clipped = any(p.clipped for p in views)
        if clipped and mode in ("strict", "no_clip"):
            continue
        if strict and max(x[2], y[2]) > MS:
            continue
        clips += int(clipped)
        xa, xb, ya, yb = [p.rms if mode == "rms" else p.peak for p in views]
        dl.append(20 * log10(ya * xb / (yb * xa)))
        gaps = [int(v.marks[i] - u.marks[i]) for u, v in zip(x[:2], y[:2])]
        if mode == "repeak":
            for j in range(2):
                gaps[j] += views[j + 2].offset - views[j].offset
        dt.append((gaps[1] - gaps[0]) / MS)
        elapsed.extend(abs(g) / 60000 for g in gaps)
    if len(dl) < 2:
        return Counter(pairs=1, supported=0), f"no score ({len(dl)} indices)", None
    level, delay = median(dl), median(dt)
    bound = (4 if mode == "1ms" else 1) + 0.2 * max(elapsed)
    agree = level * delay > 0
    clear = abs(level) > 3 and abs(delay) > bound
    positive = level > 0 and delay > 0
    result = Counter(
        pairs=1,
        supported=1,
        same=int(agree),
        zero=int(level * delay == 0),
        level_ok=int(abs(level) > 3),
        time_ok=int(abs(delay) > bound),
        votes=int(clear),
        right=int(clear and agree),
        wrong=int(clear and not agree),
        net=(1 if agree else -1) if clear else 0,
        positive=int(positive),
        positive_clear=int(clear and positive),
    )
    # Strict upper limit on a symmetric per-clock error for this pair (ppm).
    ppm = None
    if abs(level) > 3 and abs(delay) > 1 and max(elapsed) > 0:
        ppm = 500 * (abs(delay) - 1) / max(elapsed)
    return (
        result,
        (f"{len(dl)} {clips} {level:+.4f} {delay:+.4f} {bound:.4f} {'pass' if clear else 'abstain'}"),
        ppm,
    )


def pair_list(group, blind):
    for x, y in prior.pairings(group, blind):
        if (blind and x[0].marks[0] > y[0].marks[0]) or (not blind and x[0].role == 1):
            x, y = y, x
        yield x, y


def score(group, readings, mode, blind, rotation=0, details=False):
    pairs = sorted(group, key=lambda z: (z[0].marks[0], z[0].row))
    rotated = {
        q.key: pairs[(rank + rotation) % len(pairs)][tag].key
        for rank, z in enumerate(pairs)
        for tag, q in enumerate(z[:2])
    }
    total = Counter()
    for x, y in pair_list(group, blind):
        outcome, detail, _ = gap_contrast(x, y, readings, mode, rotated)
        total.update(outcome)
        if details:
            print(
                "pair",
                mode,
                "blind" if blind else "credit",
                x[0].file,
                x[1].file,
                *(c.row for c in (x[0], x[1], y[0], y[1])),
                detail,
            )
    return total


def coverage(group, readings, mode, blind, details):
    """Upper bound with no reuse, deliberately allowing hindsight about which pairs pass."""
    identity = {c.key: c.key for z in group for c in z[:2]}
    edges = {}
    limits = {}
    totals = Counter()
    for i, j in combinations(range(len(group)), 2):
        x, y = group[i], group[j]
        if not blind and {tuple(c.role for c in z[:2]) for z in (x, y)} != {(0, 1), (1, 0)}:
            continue
        result, detail, ppm = gap_contrast(x, y, readings, mode, identity)
        if ppm is not None:
            limits[i, j] = ppm
        totals.update(result)
        if result["votes"]:
            edges[i, j] = result["right"]
            if details:
                print(
                    "edge",
                    mode,
                    "blind" if blind else "credit",
                    x[0].file,
                    x[1].file,
                    *(c.row for c in (x[0], x[1], y[0], y[1])),
                    detail,
                )

    @cache
    def best(vertices):
        # Leave the first link unused, or use exactly one of its eligible edges.
        if not vertices:
            return 0, 0, 0
        i, rest = vertices[0], vertices[1:]
        sizes = [best(rest)]
        for j in rest:
            if (i, j) in edges:
                n, low, high = best(tuple(k for k in rest if k != j))
                hit = edges[i, j]
                sizes.append((n + 1, low + hit, high + hit))
        n = max(a for a, b, c in sizes)
        return n, min(b for a, b, c in sizes if a == n), max(c for a, b, c in sizes if a == n)

    vertices = tuple(range(len(group)))
    return (
        totals["pairs"],
        totals["supported"],
        totals["level_ok"],
        totals["time_ok"],
        len(edges),
        *best(vertices),
    ), limits


def calibration(n, limits):
    """For each number of disjoint pairs, best achievable minimum per-clock limit."""

    @cache
    def rate(vertices, k):
        if k == 0:
            return float("inf")
        if 2 * k > len(vertices):
            return 0.0
        i, rest = vertices[0], vertices[1:]
        answer = rate(rest, k)
        for j in rest:
            if (i, j) in limits:
                others = rate(tuple(v for v in rest if v != j), k - 1)
                answer = max(answer, min(others, limits[i, j]))
        return answer

    return [rate(tuple(range(n)), k) for k in range(1, 5)]


def synthetic():
    """Known relative advance, retardation and ambiguity on two arbitrary file clocks."""

    def check(ms, gain, origin):
        x, y = [], []
        readings = {}
        for tag in range(2):
            for row, pair in enumerate((x, y)):
                key = ("ab"[tag], row)
                t = 6000 + 600000 * row + tag * (origin + ms * MS * row)
                marks = t + np.arange(3) * 12000
                pair.append(prior.Call(*key, tag, marks))
                amplitude = (4.0 if tag == 0 and row == 1 else 1.0) * (gain if tag == 1 else 1.0)
                for k in range(3):
                    readings[key, k, 0] = Pulse(amplitude, amplitude, 0, 10.0, False, True)
        mapping = {c.key: c.key for c in x + y}
        counts, _, _ = gap_contrast(x, y, readings, "primary", mapping)
        return counts["net"]

    for gain, origin in ((1, 0), (8, 600000)):
        if [check(m, gain, origin) for m in (4, -4, 2)] != [1, -1, 0]:
            raise ValueError("Synthetic level/delay check failed")


def run(root, details):
    synthetic()
    calls, audio = prior.may_inputs(root)
    totals = {}
    rotations = []
    windows = []
    for files, group in prior.links(calls, False):
        readings = measure(group, calls, audio)
        for blind in (True, False):
            panel = "blind" if blind else "credit"
            for variant in ("primary", "no_clip", "strict"):
                counts, limits = coverage(group, readings, variant, blind, details)
                print("bound", *files, panel, variant, *counts)
                if blind and variant == "primary":
                    budgets = calibration(len(group), limits)
                    print("ppm by size 1..4", *files, *budgets)
                    windows.append(budgets)
            for mode in MODES:
                counts = score(group, readings, mode, blind, details=details)
                totals.setdefault((panel, mode), Counter()).update(counts)
                totals[panel, mode].update(
                    supported_windows=int(counts["supported"] > 0),
                    voting_windows=int(counts["votes"] > 0),
                )
                print("window", *files, panel, mode, dict(counts))
        rotations.append([score(group, readings, "primary", True, k) for k in range(1, len(group))])
    for key, counts in totals.items():
        print("total", *key, dict(counts))
    a, b = windows
    print("five pairs, both windows, ppm ceiling", max(map(min, a, b[::-1])))
    observed = totals["blind", "primary"]["net"]
    nets, abstentions = [], []
    for run in product(*rotations):
        nets.append(sum(r["net"] for r in run))
        abstentions.append(sum(r["pairs"] - r["votes"] for r in run))
    print(
        "rotation net",
        sorted(Counter(nets).items()),
        "median",
        median(nets),
        "at least observed",
        sum(t >= observed for t in nets),
        "/",
        len(nets),
        "abstentions",
        sorted(Counter(abstentions).items()),
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args()
    run(args.root, args.details)
