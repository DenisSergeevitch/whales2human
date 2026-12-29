"""Check a potential mismatch using local tetrahedral time differences.

The 3-D direct fit is an independent prediction of the angle. The stronger
interval comparison does not rely on that particular position estimate.
"""

from collections import Counter
from fractions import Fraction as Q
from itertools import combinations
import json
import math
from pathlib import Path
import sys

import numpy as np
from scipy.signal import sosfiltfilt

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from acoustic import SOS, features, assess, slice4
from slices import centres, segments, digest
from study import load, describe, ALL, CHECKS
from layer import Model, veto

GRID = 10**6
EDGES = list(combinations(range(4), 2))
TOLERANCES = {"primary": (187000, 90000), "relaxed": (281000, 180000)}


def delays(trace):
    """The sign is the arrival time on the second sensor minus the first."""
    y = sosfiltfilt(SOS, trace, axis=1)
    peaks = {}
    for a, b in EDGES:
        u = y[a, 3750:4250].copy()
        u -= np.mean(u)
        v = y[b, 3705:4295]
        powers = (
            np.convolve(v * v, np.ones(500), "valid")
            - np.convolve(v, np.ones(500), "valid") ** 2 / 500
        )
        raw = np.correlate(v, u, "valid")
        denom = np.sqrt(np.maximum(0, powers) * np.dot(u, u))
        scores = np.divide(raw, denom, out=np.full(91, -2.0), where=denom > 0)
        i = int(scores.argmax())
        peaks[a, b] = (float(scores[i]), i - 45)
    return peaks


def mag2(v):
    # Squared distance in unit-vector space, exact in the assumed array.
    return Q(14691, 385000) ** 2 * Q(4 * sum(z * z for z in v) - sum(v) ** 2, 2)


def usable(level, peaks, key):
    if not all(x >= 3 for x in level):
        return None
    strict = key == "primary"
    for (a, b), (s, lag) in peaks.items():
        if (strict or a == 0) and (s < 0.55 or abs(lag) > (28 if strict else 30)):
            return None
        if strict and a and abs(lag - peaks[0, b][1] + peaks[0, a][1]) > 2:
            return None
    p = tuple(peaks[0, j][1] for j in range(1, 4))
    error = Q(TOLERANCES[key][0], GRID)
    return p if (1 - error) ** 2 <= mag2(p) <= (1 + error) ** 2 else None


def measured_chord(first, second, key):
    sq = mag2(tuple(x - y for x, y in zip(first, second))) * GRID**2
    floor = math.isqrt(sq.numerator // sq.denominator)
    ceil = floor + int(floor**2 != sq)
    e, turn = TOLERANCES[key]
    return max(0, floor - 2 * e - turn), ceil + 2 * e + turn


def fitted_chord(x, y):
    # Bound cos(theta) via the integer square root of |x|²|y|².
    length2 = sum(t * t for t in x) * sum(t * t for t in y)
    dot = sum(a * b for a, b in zip(x, y))
    scale = GRID**2
    floor = math.isqrt(length2 * scale**2)
    if not floor:
        return None
    low, high = sorted(Q(dot * scale, v) for v in (floor, floor + 1))
    return max(0, 2 - 2 * high), min(4, 2 - 2 * low)


def disagrees(x, y, interval):
    limits = fitted_chord(x, y)
    if limits is None:
        return None
    lo, hi = interval
    return limits[0] * GRID**2 > hi**2 or limits[1] * GRID**2 < lo**2


def incompatible(first, second, basis, error, chord):
    """True requires every direct range bin pair to fail at this pivot."""
    if not first or not second:
        return None
    dx, xs = first
    dy, ys = second
    scale = dx * dy
    for i, left in xs:
        for j, right in ys:
            drift = 4 * error * ((i + 1) * dy + (j + 1) * dx)
            min_chord = max(0, chord[0] * scale - GRID * drift)
            max_chord = chord[1] * scale + GRID * drift
            for (x, y), (u, v), (_, length, _) in zip(left, right, basis):
                sep = max(0, x * dy - v * dx, u * dx - y * dy)
                same = max(0, x * dy + u * dx, -y * dy - v * dx)
                if (sep * GRID) ** 2 > length * max_chord**2:
                    break
                if (same * GRID) ** 2 + length * min_chord**2 > 4 * length * (GRID * scale) ** 2:
                    break
            else:
                return False
    return True


def check_ranges(r, p, interval):
    from directions import bases, directions

    spans, basis = bases(r.positions, p, ALL, True)
    pos = [d + 1 + 2000 for d in r.motion]
    err = [s + math.ceil(Q(14691 * 1001, 10000)) for s in pos]
    bundles = []
    for row in r.times:
        bounds = []
        for j in ALL:
            if p == j:
                continue
            center = Q((row[j] - row[p]) * 14691, 10000)
            size = err[p] + err[j]
            bounds.append((math.floor(center) - size, math.ceil(center) + size))
        bundles.append(directions(spans, basis, bounds))
    return incompatible(*bundles, basis, pos[p], interval)


def proposals(links, data, rows):
    import reading, clocks

    files = {}
    waves = {}
    for p in clocks.inputs()[0]:
        waves[frozenset((p.group[0], j) for j in p.lines)] = p
    for i, r in enumerate(rows):
        if not r.parent:
            continue
        p = waves[r.keys]
        filename = p.group[3]
        if filename not in files:
            files[filename] = reading.navigation(data, filename)

        def point(t, j):
            sec = int(p.group[4]) + round(Q(t, 10**6))
            x = reading.sample(files[filename], sec)[j]
            return tuple(round(z * 1000) for z in x)

        raw = [point(t, j) for row in r.times for j, t in enumerate(row)]
        mm = [(x - raw[0][0], y - raw[0][1], z) for x, y, z in raw]
        assert all(mm[j + 4 * (r.times[1][j] < r.times[0][j])] == r.positions[j] for j in ALL)
        locations = clocks.locations(p, mm)
        assert reading.verify(locations, mm, r.times) == r.feasible
        x, _, y, _ = locations

        def minus(q, v):
            return tuple(a - b for a, b in zip(q, v))

        yield i, [(minus(x, mm[j]), minus(y, mm[4 + j])) for j in ALL]


def last_h(row):
    def excludes(h):
        return veto(row.score(Model(horizon_us=h * 1000, ear_mm=20000)))

    lo, hi = -1, 2001
    while hi - lo > 1:
        p = (lo + hi) // 2
        if excludes(p):
            lo = p
        else:
            hi = p
    assert (lo < 0 or excludes(lo)) and (hi > 2000 or not excludes(hi))
    return lo


def joint(rows, chosen):
    tests = {
        **CHECKS,
        "surface_wide": Model(position=5000, pick=3000, sorted_marks=True, surface=True),
    }
    out = {
        k: describe(rows, {i for i in chosen if veto(rows[i].score(m))}) for k, m in tests.items()
    }
    out["robust"] = describe(
        rows,
        {
            i
            for i in chosen
            if all(
                veto(rows[i].score(receivers=tuple(j for j in ALL if j != drop))) for drop in ALL
            )
        },
    )
    out["horizon_ms_cap_2000"] = sorted(last_h(rows[i]) for i in chosen)
    return out


def angles(rows, audio, links, data, detector=delays):
    checks = {k: {} for k in TOLERANCES}
    chosen = set()
    selected = set()
    for i, xy in proposals(links, data, rows):
        observations = []
        for key in centres(rows[i]):
            trace = slice4(audio, *key)
            f = features(trace)
            observations.append((assess(*f)["sides"], f[0], detector(trace)))
        selected.add(i)
        if all(s for s, _, _ in observations) and veto(rows[i].score()):
            chosen.add(i)
        for key in TOLERANCES:
            vectors = [usable(z, peak, key) for _, z, peak in observations]
            stations = []
            for j, (x, y) in enumerate(xy):
                a, b = vectors[2 * j : 2 * j + 2]
                if a is None or b is None:
                    continue
                chord = measured_chord(a, b, key)
                stations.append((j, disagrees(x, y, chord), check_ranges(rows[i], j, chord)))
            checks[key][i] = (sum(v is not None for v in vectors), stations)
    assert len(chosen) == 7 and len(selected) == 47
    return chosen, selected, checks


def summary(rows, cohort, detail):
    counts = Counter()
    hit = set()
    disputed = set()
    impossible = set()
    for i in cohort:
        n, stations = detail[i]
        counts["waves"] += n
        counts["buoys"] += len(stations)
        counts[f"usable_{len(stations)}"] += 1
        counts["range_abstentions"] += sum(z is None for _, _, z in stations)
        counts["single_misses"] += sum(bool(y) for _, y, _ in stations)
        counts["range_misses"] += sum(bool(z) for _, _, z in stations)
        if any(y for _, y, _ in stations):
            disputed.add(i)
        if any(z for _, _, z in stations):
            impossible.add(i)
        if (
            len(stations) >= 2
            and all(y is False for _, y, _ in stations)
            and not any(z for _, _, z in stations)
        ):
            hit.add(i)
    return dict(
        counts=dict(counts),
        fit_disagreement=describe(rows, disputed),
        all_incompatible=describe(rows, impossible),
        supported=describe(rows, hit),
    )


if __name__ == "__main__":
    if not __debug__ or len(sys.argv) != 5:
        raise SystemExit("angle.py PARENT NAVIGATION AUDIO EXTERNAL_JSON")
    p, d, w, out = map(Path, sys.argv[1:])
    if out.resolve().is_relative_to(HERE.parents[1]):
        raise SystemExit("Choose an output outside the checkout")
    rows = load(p, d)
    if digest(segments(rows), w) != (
        1224,
        "3da3b72c3540686d69b9f74eb9077e0296ee5e1aa0e11492c43bf01cfbfb462c",
    ):
        raise ValueError("Audio changed")
    chosen, selected, checks = angles(rows, w, p, d)
    report = {"joint": joint(rows, chosen)}
    for k, v in checks.items():
        report[k] = {"seven": summary(rows, chosen, v), "all": summary(rows, selected, v)}
        z = report[k]["seven"]
        print(k, z["counts"], "support", z["supported"]["n"], "refute", z["fit_disagreement"]["n"])
    report["met"] = report["primary"]["seven"]["supported"]["n"] >= 1
    with out.open("x") as f:
        f.write(json.dumps(report, indent=2, sort_keys=True) + "\n")
