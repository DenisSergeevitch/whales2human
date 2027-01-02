"""Competing local lag and medium assumptions, using only the original usable marks."""

from collections import Counter
from dataclasses import replace
from itertools import product
import json
from math import isqrt
from pathlib import Path
from statistics import median
import sys

import numpy as np
from scipy.signal import sosfiltfilt

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from angle import EDGES, GRID, TOLERANCES, angles, check_ranges, delays, joint, mag2
from acoustic import SOS, slice4
from layer import Model, forms, measurements, row_bins, size2, up, veto
from slices import centres, segments, digest
from study import ALL, load, describe


def alternatives(trace):
    """All signed normalized correlation threshold crossings, including shoulders."""
    x = sosfiltfilt(SOS, trace, axis=1)
    options = {}
    for i, j in EDGES:
        u = x[i, 3750:4250].copy()
        u -= u.mean()
        v = np.lib.stride_tricks.sliding_window_view(x[j, 3705:4295], 500).copy()
        v -= v.mean(axis=1, keepdims=True)
        den = np.linalg.norm(u) * np.linalg.norm(v, axis=1)
        hits = np.flatnonzero(((v @ u) >= 0.55 * den) & (den > 0))
        options[i, j] = set(int(h) - 45 for h in hits)
    power = np.sqrt(np.mean(x[1:].reshape(3, 160, 50) ** 2, axis=2))
    base = np.median(np.c_[power[:, :70], power[:, 90:]], axis=1)
    middle = power[:, 77:83]
    delta = [
        int(row.argmax()) * 500 - 1250
        for row, t in zip(middle, base)
        if t > 0 and row.max() >= 3 * t
    ]
    return options, round(median(delta)) if delta else None


def triples(opts, key, tol):
    cap = 28 if key == "primary" else 30
    choices = [sorted(x for x in opts[0, j] if abs(x) <= cap) for j in (1, 2, 3)]
    near = {}
    if key == "primary":
        for i, j in EDGES[3:]:
            near[i, j] = {v + e for v in opts[i, j] if abs(v) <= cap for e in range(-2, 3)}
    # EDGES is lexicographic, so entries 3..5 are the three side-to-side links.
    for q in product(*choices):
        if any(q[j - 1] - q[i - 1] not in allowed for (i, j), allowed in near.items()):
            continue
        sq = mag2(q)
        if (GRID - tol) ** 2 <= GRID**2 * sq <= (GRID + tol) ** 2:
            yield tuple(q)


def chord(a, b, err):
    if not a or not b or len(a) * len(b) > 10**6:
        return (0, 2 * GRID)

    def inner(v):
        return 4 * sum(x * x for x in v) - sum(v) ** 2

    low, high = 10**9, -1
    for x, y in product(a, b):
        n = inner([i - j for i, j in zip(x, y)])
        low = min(low, n)
        high = max(high, n)
    den = 2 * 385000**2
    sq = (14691 * GRID) ** 2
    left = isqrt(low * sq // den)
    right = isqrt(high * sq // den)
    right += int(right**2 * den != high * sq)
    return max(0, left - err), right + err


def layered_bad(r, j, ch, model=Model()):
    """Move nominal horizontal baselines to the actual location of each mark."""
    u, w = model.u, model.w
    error, _, times, keep = measurements(model, r.positions, r.motion, r.times, ALL)
    others = [a for a in keep if a != j]
    g = [tuple(r.positions[a][m] - r.positions[j][m] for m in (0, 1)) for a in others]
    rays = forms(g)
    sets = []
    for row in times:
        intervals = []
        for a in others:
            e = error[a] + error[j] + up(w * abs(r.positions[a][2] - r.positions[j][2]), u)
            t = w * (row[a] - row[j])
            intervals.append((t // 1000 - e, up(t, 1000) + e))
        bounds = row_bins(model, list(map(size2, g)), rays, intervals)
        if not bounds or not bounds[1]:
            return None

        def expand(strip):
            l, h = strip
            return (min(l * u**3, l * w**3), max(h * u**3, h * w**3))

        sets.append([[expand(strip) for strip in strips] for _, strips in bounds[1]])
    scale = (w * u * u) ** 2
    for left, right in product(*sets):
        for (a, b), (c, d), (_, norm, _) in zip(left, right, rays):
            lower = max(0, a - d, c - b)
            same = max(0, a + c, -b - d)
            if (GRID * lower) ** 2 > ch[1] ** 2 * norm * scale:
                break
            if (GRID * same) ** 2 > (4 * GRID**2 - ch[0] ** 2) * norm * scale:
                break
        else:
            return False
    return True


def report(rows, data, audio, parent):
    chosen, selected, checks = angles(rows, audio, parent, data)
    result = {}
    supported = {
        i
        for i in chosen
        if len(checks["primary"][i][1]) >= 2
        and not any(v or w for _, v, w in checks["primary"][i][1])
    }
    assert len(supported) == 5
    result["five"] = joint(rows, supported)
    stats = Counter()
    hits = {}
    moved = {}
    for i in sorted(selected):
        row = rows[i]
        alt = []
        main = []
        for loc in centres(row):
            trace = slice4(audio, *loc)
            alt.append(alternatives(trace))
            ds = delays(trace)
            main.append(tuple(ds[0, s][1] for s in (1, 2, 3)))
        if i in chosen:
            assert all(delta is not None for _, delta in alt)
            times = [
                [t + alt[2 * j + r][1] for j, t in enumerate(line)]
                for r, line in enumerate(row.times)
            ]
            moved[i] = veto(replace(row, times=times).score())
        for key in TOLERANCES:
            e, turn = TOLERANCES[key]
            for j, _, old in checks[key][i][1]:
                a, b = 2 * j, 2 * j + 1
                for suffix, has_options, layers in [
                    ("peak", False, False),
                    ("lag", True, False),
                    ("layer", False, True),
                    ("both", True, True),
                ]:
                    tol = e + 21000 * int(layers)
                    if has_options:
                        x, y = [list(triples(alt[k][0], key, tol)) for k in (a, b)]
                        assert main[a] in x and main[b] in y
                        if len(x) * len(y) > 10**6:
                            stats["over_limit"] += 1
                        if len(x) * len(y) > 1:
                            stats[key + "_" + suffix + "_multi"] += 1
                    else:
                        x, y = [main[a]], [main[b]]
                    interval = chord(x, y, 2 * tol + turn)
                    bad = (
                        layered_bad(row, j, interval) if layers else check_ranges(row, j, interval)
                    )
                    if suffix == "peak":
                        assert bad == old
                    tag = key + "_" + suffix
                    stats[tag + "_tested"] += 1
                    if bad is None:
                        stats[tag + "_abstain"] += 1
                    if bad:
                        hits.setdefault(tag, set()).add(i)
                        stats[tag + "_buoys"] += 1
    for key in TOLERANCES:
        start = hits.get(key + "_peak", set())
        for label in ("peak", "lag", "layer", "both"):
            cases = hits.get(key + "_" + label, set())
            result[key + "_" + label] = dict(
                all=describe(rows, cases),
                overlap=describe(rows, cases & start),
                seven=describe(rows, cases & chosen),
                five=describe(rows, cases & supported),
            )
    result["stats"] = dict(stats)
    result["met"] = result["primary_both"]["overlap"]["n"] > 0
    shifted = {i for i in chosen if moved[i]}
    result["side_time_seven"] = describe(rows, shifted)
    result["side_time_five"] = describe(rows, shifted & supported)
    return result


if __name__ == "__main__":
    if not __debug__ or len(sys.argv) != 5:
        raise SystemExit("rival.py PARENT NAVIGATION AUDIO EXTERNAL_JSON")
    parent, nav, audio, out = map(Path, sys.argv[1:])
    if out.resolve().is_relative_to(HERE.parents[1]):
        raise SystemExit("Choose an output outside the checkout")
    rows = load(parent, nav)
    assert digest(segments(rows), audio) == (
        1224,
        "3da3b72c3540686d69b9f74eb9077e0296ee5e1aa0e11492c43bf01cfbfb462c",
    )
    table = report(rows, nav, audio, parent)
    with out.open("x") as f:
        f.write(json.dumps(table, sort_keys=True, indent=2) + "\n")
    print("Rival prediction", table["met"])
