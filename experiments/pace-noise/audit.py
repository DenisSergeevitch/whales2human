"""Common-row weak-click interaction. See plan.md for the two controls."""

import argparse
import contextlib
import hashlib
import json
import runpy
import sys
import tempfile
from collections import Counter
from functools import cache
from itertools import permutations
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from inject import DATES, checked, generate

parent = runpy.run_path(
    str(checked("pace-cutoff/score.py", "926318d7e86e7d85e6bc8aad0f787399d26e4ca21129925de05d7b3f0c20786c"))
)
manifest = checked(
    "coda-loudness/tables.sha256", "007e1834203a1e757379951c0d1dbb109ef3b6fbec874c55c49bf4a657ebca01"
)


def strong_tracks(day, tracks):
    parts = sorted((manifest.parent / "clicks").glob(day + "-*.txt"))
    data = np.array([s.split("/") for p in parts for s in p.read_text().split()], dtype=np.int64)
    data[:, 0] = np.cumsum(data[:, 0])
    with tempfile.TemporaryFile() as f:
        np.save(f, data / [1, 1, 100])
        f.seek(0)
        digest = hashlib.sha256(f.read()).hexdigest()
    if [digest, day + ".npy"] not in [s.split() for s in manifest.read_text().splitlines()]:
        raise ValueError(day)
    ticks = data[:, 0]
    counts = Counter()
    result = {}
    for key, (times, _) in tracks.items():
        target = np.rint(times * 1e5).astype(int)
        idx = ticks.searchsorted(target)
        n = ticks.searchsorted(target, "right") - idx
        counts["missing"] += int(sum(n == 0))
        counts["ambiguous"] += int(sum(n > 1))
        keep = (n == 1) & (data[idx.clip(max=len(data) - 1), 2] >= 1000)
        counts["strong"] += int(sum(keep))
        counts["tracks_ticks"] += len(times)
        result[key] = times[keep]
    print(day, "join", dict(counts))
    return result


def pace(times, t):
    j = t // 10 - 1
    p = parent["paces"](times, j, "prefix")
    x = times[times < t]
    assert p == parent["paces"](np.append(x, t), j, "prefix")
    if len(x) < 18 or not {j - 1, j} <= p.keys() or abs(p[j] - p[j - 1]) > 0.3:
        return None
    future = parent["paces"](times, j + 1, "prefix").get(j + 1)
    y = None if future is None else future - p[j]
    return np.diff(x), p[j] - p[j - 1], p[j], y


def eligible(trains, keys, losses):
    @cache
    def past(i, t):
        return pace(trains[i], t)

    for key in keys:
        t, a, b = key
        x, z = past(a, t), past(b, t)
        if x is None or z is None:
            losses["past"] += 1
        elif parent["copy"](x[0], z[0]):
            losses["copy"] += 1
        elif z[3] is None:
            losses["followup"] += 1
        elif abs(z[3]) > 0.3:
            losses["jump"] += 1
        else:
            losses["kept"] += 1
            yield key, [z[3], *z[1:3], *x[1:3]]


def design(data):
    return np.column_stack((np.ones(len(data)), data[:, [1, 2, 5, 6, 7, 3, 4]]))


def fit(train):
    x = design(train)

    def solve(n):
        beta, _, rank, _ = np.linalg.lstsq(x[:, :n], train[:, 0], rcond=None)
        if rank != n:
            raise ValueError("singular")
        return beta

    return solve(6), solve(8)


def errors(data, fit):
    x = design(data)
    return data[:, 0] - x[:, :6] @ fit[0], data[:, 0] - x @ fit[1]


def gain(data, fit):
    base, both = errors(data, fit)
    return 100 * (1 - (both @ both) / (base @ base))


def compare(label, keys, strong, full, fit, planted=None, cases=False):
    if not keys:
        raise ValueError("no common rows")
    base, both = errors(full, fit)
    scale = 100 / (base @ base)
    gains = []
    for a, b in [(0, 0), (1, 0), (0, 1), (1, 1)]:
        data = full.copy()
        if not a:
            data[:, 3:5] = strong[:, 3:5]
        if not b:
            data[:, :3] = strong[:, :3]
        own, plus = errors(data, fit)
        gains.append(scale * (own @ own - plus @ plus))
    g00, g10, g01, g11 = gains
    joint = g11 - g01 - g10 + g00
    da = (full[:, 3:5] - strong[:, 3:5]) @ fit[1][-2:]
    db = full[:, 0] - strong[:, 0] - (full[:, 1:3] - strong[:, 1:3]) @ fit[1][1:3]
    assert abs(joint - 2 * scale * (da @ db)) < 1e-9
    changed = abs(full[:, [3, 1]] - strong[:, [3, 1]]) > 1e-10
    extra = both**2 - base**2
    i = extra.argmax()
    print(
        label,
        len(keys),
        "B times",
        len({(*k[:-2], k[-1]) for k in keys}),
        "D changes A B both",
        changed.sum(0),
        changed.all(1).sum(),
        "worse",
        (extra > 0).sum(),
        "worst",
        keys[i],
        "y/base/both",
        np.round([full[i, 0], full[i, 0] - base[i], full[i, 0] - both[i]], 7),
    )
    print("G00 G10 G01 G11", np.round(gains, 8), f"shift {g11 - g00:.8f} J {joint:.8f}")
    if cases:
        for key, f, s, u, v in zip(keys, full, strong, base, both, strict=True):
            print("case", label, *key, *f, *s[:5], f[0] - u, f[0] - v)
    if planted is None:
        return [g11 - g00, joint]

    p, q = errors(planted, fit)
    truth = scale * (p @ p - q @ q)
    other = {key: i for i, key in enumerate(keys)}
    matches = [
        (i, other[(r, t + dt, a, b)])
        for i, (r, t, a, b) in enumerate(keys)
        if (r, t + (dt := 20 if t < 40 else -20), a, b) in other
    ]
    if not matches:
        print(f"planted {truth:.8f} full-minus-planted {g11 - truth:.8f} matched 0")
        return [g11 - truth, np.nan]
    idx, moved = np.array(matches).T
    synchronous, shifted = [200 * (da[k] @ db[idx]) / (base[idx] @ base[idx]) for k in [idx, moved]]
    print(
        f"planted {truth:.8f} full-minus-planted {g11 - truth:.8f}",
        "matched",
        len(idx),
        f"sync {synchronous:.8f} moved {shifted:.8f} excess {synchronous - shifted:.8f}",
    )
    # Different trials have the same sound bed, but their added clicks cannot collide.
    trials, times = np.array(keys)[idx, :2].T
    contrast = da[idx] - da[moved]
    donors = (trials[:, None] != trials) & (times[:, None] == times)
    keep = donors.any(axis=1)
    if keep.any():
        swapped = donors[keep] @ contrast / donors[keep].sum(axis=1)
        use = idx[keep]
        paired = [200 * (delta @ db[use]) / (base[use] @ base[use]) for delta in [contrast[keep], swapped]]
        print("cross-trial rows", len(use), "same/swapped excess", np.round(paired, 8))
    return [g11 - truth, synchronous - shifted]


def real_cases(tracks):
    rows = {}
    for day, day_tracks in tracks.items():
        with contextlib.redirect_stdout(None):
            _, all_rows = parent["audit"](day, day_tracks)
        rows[day] = {k[1:]: v[:8] for k, v in all_rows.items() if np.isfinite(v[6])}
    assert [len(d) for d in rows.values()] == [1778, 1531, 3449]
    return rows


def real(tracks, rows, fits, cases):
    totals, results = [], []
    for day, values in rows.items():
        total = gain(np.array(list(values.values())), fits[day])
        totals.append(total)
        strong = strong_tracks(day, tracks[day])
        matched = {}
        for faster in [True, False]:
            losses = Counter()
            group = [k for k, f in values.items() if (f[3] < 0) == faster]
            matched.update(eligible(strong, group, losses))
            print(day, "faster", faster, len(group), dict(losses))
        keys = sorted(matched)
        full = np.array([values[k] for k in keys])
        reduced = np.array([matched[k] for k in keys])
        lost = np.array([v for k, v in values.items() if k not in matched])
        print(f"all {total:.8f} lost {len(lost)} gain {gain(lost, fits[day]):.8f}")
        results.append(compare(day, keys, reduced, full, fits[day], cases=cases))
    assert round(float(np.mean(totals)), 8) == -0.22794199
    summary("real shift and J", results)


def simulated(day, stress, trials, fit):
    losses = [Counter() for _ in range(3)]
    rows = []
    for r, trial in enumerate(trials):
        sample = [(t, a, b) for t in (20, 30, 40, 50) for a, b in permutations(range(6), 2)]
        versions = []
        for floor, counts in zip([0, 1, 10], losses, strict=True):
            trains = [np.array(x)[np.array(level) >= floor] for _, x, level in trial]
            versions.append(dict(eligible(trains, sample, counts)))
        for key in sample:
            if all(key in v for v in versions):
                t, a, b = key
                context = [6, 0, abs(trial[a][0] - trial[b][0])]
                rows.append(((r, t, a, b), *(v[key] + context for v in versions)))
    print("planted/full/strong", [dict(c) for c in losses])
    if not rows:
        print(day, "stress", stress, "no common rows")
        return [np.nan, np.nan]
    keys, truth, full, strong = zip(*rows, strict=True)
    return compare((day, stress), keys, np.array(strong), np.array(full), fit, np.array(truth))


def summary(name, results):
    print(
        name,
        "mean",
        np.mean(results, axis=0).round(8),
        "omit in date order",
        ((np.sum(results, axis=0) - results) / 2).round(8).tolist(),
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path, nargs="?")
    parser.add_argument("--cases", action="store_true")
    parser.add_argument("--reuse", action="store_true", help="use inject.py output in DATA")
    args = parser.parse_args()
    tracks = parent["read"]()
    rows = real_cases(tracks)
    fits = {d: fit(np.array([x for day in DATES if d != day for x in rows[day].values()])) for d in DATES}
    real(tracks, rows, fits, args.cases)
    if args.data:
        source = json.loads((args.data / "recovery.json").read_text()) if args.reuse else generate(args.data)
        results = {False: [], True: []}
        for day, stress, trials in source:
            results[stress].append(simulated(day, stress, trials, fits[day]))
        for stress, scores in results.items():
            summary(f"stress={stress} full-planted and sync excess", scores)
