"""Offline source counting on four receivers. Pass the pinned simulator directory explicitly."""

import sys
import numpy as np
import pandas as pd
from scipy import signal
from pathlib import Path

sos = signal.butter(4, [3000, 19500], fs=48000, btype="bandpass", output="sos")


def original_peaks(x, threshold):
    n = len(x) // 24
    y = abs(x[: n * 24].reshape(n, 24))
    a = y.max(1)
    floor = np.repeat(
        [max(np.median(a[j : j + 2000]), 1e-8) for j in range(0, n, 2000)], 2000
    )[:n]
    p = signal.find_peaks(
        a, height=threshold * floor, distance=36 if threshold == 4 else 6
    )[0]
    return p * 24 + y[p].argmax(1)


def arrivals31(raw, dense=False):

    y = signal.sosfilt(sos, signal.resample_poly(raw, 1, 6, axis=1), axis=1).astype("f")
    rows = []
    if dense:
        blocks = abs(y[0].reshape(-1, 24))
        env = blocks.max(1)
        level = np.repeat(
            [max(np.median(env[j : j + 2000]), 1e-8) for j in range(0, len(env), 2000)],
            2000,
        )[: len(env)]
        p = signal.find_peaks(env, height=4 * level, distance=3)[0]
        peaks = p * 24 + blocks[p].argmax(1)
    else:
        peaks = original_peaks(y[0], 4)
    for k in peaks:
        if not 12000 <= k < 492000:
            continue
        w = y[0, k - 38 : k + 38].astype(float)
        amp = np.linalg.norm(w)
        w /= max(amp, 1e-14)
        picks = []
        for z in y[1:]:
            # Retain signal strength in multi-path matching. A weak copy can have a slightly higher normalized correlation.
            block = z[k - 2630 : k + 2630].astype(float)
            e = np.r_[0, np.cumsum(block * block)]
            energy = np.sqrt(np.maximum(e[76:] - e[:-76], 1e-18))
            quality = abs(np.correlate(block, w)) / energy
            best = np.argmax(quality * np.minimum(energy / amp, 1.25) ** 0.45)
            lag = (best - 2592) / 48
            q = quality[best]
            if q < (0.57 if dense else 0.65):
                break
            loc = k + round(lag * 48)
            picks.extend([lag, q, np.linalg.norm(z[loc - 38 : loc + 38])])
        if len(picks) == 9:
            rows.append([(k - 12000) / 48, amp, *picks, *w])
    return np.array(rows, dtype="f").reshape(-1, 87)


def tracks31(x, qmin, minimum, guard=True):
    # Fit the first two delay components and check the remaining receiver separately.
    q = x[:, [3, 6, 9]].min(1)
    lag = x[:, [2, 5, 8]].astype(float)
    t = x[:, 0].astype(float)
    arrivals = t[:, None] + np.c_[np.zeros(len(x)), lag]
    keep = q >= qmin
    clusters = []
    while keep.sum() >= minimum:
        ids = np.where(keep)[0]
        u = lag[ids, :2]
        same = np.linalg.norm(u[:, None] - u, axis=2) < 1.15
        seed = ids[same[same.sum(1).argmax()]]
        if len(seed) < minimum:
            break
        group = seed
        for _ in range(2):
            X = np.c_[np.ones(len(t)), (t - t[group].mean()) / 1000]
            beta = np.linalg.lstsq(X[group], lag[group, :2], rcond=None)[0]
            beta[1] = beta[1].clip(-0.34, 0.34)
            group = ids[np.linalg.norm((X @ beta - lag[:, :2])[ids], axis=1) < 0.85]
            if len(group) < minimum:
                break
        keep[seed] = False
        if len(group) < minimum:
            continue
        keep[group] = False
        last = lag[group, 2]
        agree = abs(last - np.median(last)) < 1.1
        if agree.mean() < 0.7:
            continue
        group = group[agree]
        if len(group) < minimum or np.ptp(t[group]) < 2500:
            continue
        clusters.append(group)
    kept = []
    for group in clusters:
        # A second path may reuse a direct arrival on a subset of receivers.
        if guard:
            other = np.setdiff1d(np.where(q >= 0.7)[0], group)
            if len(other):
                gap = arrivals[group, None, :] - arrivals[None, other, :]
                lagged = (gap[:, :, 0] > 1) & (gap[:, :, 0] < 360) & (gap.min(2) > -1)
                repeated = (abs(gap[:, :, 1:]) < 0.6).any(2)
                samewave = np.abs(x[group, 11:] @ x[other, 11:].T) > 0.55
                weaker = x[group, 1, None] < x[other, 1][None, :] * 1.15
                shadow = (lagged & (samewave | repeated) & weaker).any(1)
                if shadow.mean() >= 0.45:
                    continue
                group = group[~shadow]
        if len(group) < minimum or np.ptp(t[group]) < 2500:
            continue
        kept.append(group)
    # A split of the same direction is not evidence for two animals.
    result = []
    for g in sorted(kept, key=lambda g: -len(g)):
        if any(
            np.linalg.norm(np.median(lag[g], 0) - np.median(lag[h], 0)) < 2.5
            for h in result
        ):
            continue
        result.append(g)
    return result


def audit31(x):
    from itertools import combinations

    base = tracks31(x, 0.7, 8)
    robust = base.copy()
    for q, n in [(0.7, 11), (0.76, 8)]:
        other = tracks31(x, q, n)
        robust = [
            g
            for g in robust
            if any(
                len(np.intersect1d(g, h)) >= 0.7 * min(len(g), len(h)) for h in other
            )
        ]
    # Look for trains related by a lag drifting up to 6 ms per second.
    positions = x[:, 0, None] + np.c_[np.zeros(len(x)), x[:, [2, 5, 8]]]
    for size in range(len(robust), 0, -1):
        for subset in combinations(robust, size):
            start = max(x[g, 0].min() for g in subset)
            stop = min(x[g, 0].max() for g in subset)
            if stop - start < 2000:
                continue
            worst = 0.0
            for g, h in combinations(subset, 2):
                a, b = (g, h) if len(g) <= len(h) else (h, g)
                dt = positions[b][None, :, :] - positions[a][:, None, :]
                i, j = np.where(
                    ((dt.min(2) > 0) | (dt.max(2) < 0)) & (abs(dt[:, :, 0]) < 360)
                )
                if len(i) < 4:
                    continue
                t = x[a[i], 0] / 1000
                lag = dt[i, j, 0]
                for slope in np.arange(-6, 6.1, 0.5):
                    rest = lag - slope * t
                    order = np.argsort(rest)
                    v = rest[order]
                    for lo, hi in enumerate(np.searchsorted(v, v + 4, side="right")):
                        if hi - lo < 4:
                            continue
                        use = order[lo:hi]
                        worst = max(
                            worst,
                            min(len(np.unique(i[use])), len(np.unique(j[use])))
                            / len(a),
                        )
            if worst < 0.45:
                return [
                    next(k for k, u in enumerate(base) if u is g) for g in subset
                ], float(worst)
    return [], 0.0


def resolve33(x, minimum=5, qmin=0.65, width=0.25, correct=True):
    from scipy.spatial.distance import cdist

    t = x[:, 0].astype(float)
    lag = x[:, [2, 5, 8]].astype(float)
    q = x[:, [3, 6, 9]].min(1)
    times = t[:, None] + np.c_[np.zeros(len(t)), lag]
    keep = q >= qmin
    # Look for earlier and stronger versions of the same pulse. Never compare across clocks.
    a, b = np.where((t[:, None] - t > 1) & (t[:, None] - t < 360))
    gap = times[a] - times[b]
    possible = (gap.min(1) > -1) & (x[a, 1] < 1.14 * x[b, 1]) & (q[b] > 0.6)
    a, b = a[possible], b[possible]
    shadow = np.zeros(len(t), bool)
    if len(a):
        u = x[a, 11:]
        v = x[b, 11:]
        corr = np.max(
            [abs((u[:, 6:-6] * v[:, k : k + 64]).sum(1)) for k in range(13)], axis=0
        )
        shared = (abs(times[a, 1:] - times[b, 1:]) < 0.55).any(1)
        # A similar earlier waveform by itself is not evidence in a dense group.
        shadow[a[shared]] = True
        similar = (corr > 0.7) & (x[a, 1] < 0.84 * x[b, 1])
        a, b = a[similar], b[similar]
    if correct:
        # A peak picked late on the reference channel shifts all three delays together.
        lag = lag - 0.8 * lag.mean(axis=1, keepdims=True)
    dst = cdist(lag, lag)
    mask = (dst < width * 1.6) & (abs(t[:, None] - t) > 0.9)
    groups = []
    while keep.sum() >= minimum:
        count = mask[:, keep].sum(1) * keep
        peak = count.argmax()
        if count[peak] < minimum - 2:
            break
        seed = mask[peak] & keep
        seed[peak] = True
        group = np.where(seed)[0]
        for _ in range(3):
            X = np.c_[np.ones(len(t)), (t - t[group].mean()) / 1000]
            slope = np.linalg.lstsq(X[group], lag[group], rcond=None)[0][1].clip(
                -0.32, 0.32
            )
            offset = np.median(lag[group] - X[group, 1:] * slope, axis=0)
            err = np.linalg.norm(lag - offset - X[:, 1:] * slope, axis=1)
            ix = np.where(keep & (err < width))[0]
            if len(ix) < 3:
                break
            group = ix
        keep[group] = False
        keep[peak] = False
        # Apply the refractory interval within one trajectory only.
        order = group[np.argsort(-x[group, 1])]
        hits = []
        for i in order:
            if all(abs(t[i] - t[j]) >= 18 for j in hits):
                hits.append(i)
        g = np.sort(hits)
        if len(g) < minimum or np.ptp(t[g]) < 1900 or shadow[g].mean() >= 0.45:
            continue
        support = np.isin(a, g)
        if support.sum() >= 4:
            u, v = a[support], b[support]
            echo = False
            for slope in np.arange(-5, 5.1, 0.5):
                rest = t[u] - t[v] - slope * t[u] / 1000
                order = np.argsort(rest)
                sorted_lag = rest[order]
                size = np.searchsorted(sorted_lag, sorted_lag + 3) - np.arange(len(u))
                if size.max() >= max(4, 0.48 * len(g)):
                    j = size.argmax()
                    if len(np.unique(u[order[j : j + size[j]]])) >= 0.48 * len(g):
                        echo = True
                        break
            if echo:
                continue
        groups.append(g)
    result = []
    for g in sorted(groups, key=lambda g: -np.median(x[g, 1])):
        reject = False
        for h in result:
            if (
                np.linalg.norm(np.median(lag[g], 0) - np.median(lag[h], 0))
                < width * 1.7
            ):
                reject = True
                break
            gap = times[g, None, :] - times[None, h, :]
            if (abs(gap[:, :, 1:]) < 0.5).any((1, 2)).mean() > 0.45:
                reject = True
                break
            # Repeated lag across the whole track, allowing smooth motion.
            i, j = np.where((gap.min(2) > 0) & (gap[:, :, 0] < 360))
            if len(i) >= 4:
                for slope in np.arange(-5, 5.1, 0.5):
                    a = np.sort(gap[i, j, 0] - slope * t[g[i]] / 1000)
                    if (np.searchsorted(a, a + 4) - np.arange(len(a))).max() >= max(
                        4, 0.55 * len(g)
                    ):
                        reject = True
                        break
            if reject:
                break
        if not reject:
            result.append(g)
    return result


def eval31(x, truth, params, selected=None, assigned=None):
    from scipy.optimize import linear_sum_assignment

    tracks = tracks31(x, *params) if assigned is None else assigned
    if selected is not None:
        tracks = [tracks[i] for i in selected]
    t = x[:, 0, None] + np.c_[np.zeros(len(x)), x[:, [2, 5, 8]]]
    ref = truth[truth[:, 1] == 1]
    echo = truth[truth[:, 1] != 1]
    target = len(np.unique(ref[:, 0]))

    def compare(ref):
        return np.max(abs(t[:, None] - ref[None, :, 2:]), axis=2) < 1

    match = compare(ref)
    reflected = compare(echo).any(1) & ~match.any(1)
    cols = np.unique(ref[:, 0])
    counts = np.zeros((len(tracks), len(cols)), int)
    for i, g in enumerate(tracks):
        for j, c in enumerate(cols):
            counts[i, j] = match[g][:, ref[:, 0] == c].any(0).sum()
    ii, jj = linear_sum_assignment(-counts)
    size = np.array(list(map(len, tracks)), int)
    good = (counts[ii, jj] >= 4) & (counts[ii, jj] >= 0.8 * size[ii])
    accepted = np.concatenate(tracks) if tracks else np.array([], int)
    return [
        len(tracks),
        int(len(tracks) == target and good.sum() == target),
        len(ref),
        len(accepted),
        counts[ii, jj].sum(),
        reflected.sum(),
        reflected[accepted].sum(),
        match.any(0).sum(),
        int(good.sum()),
        int(len(tracks) > target),
    ]


def score(raw, truth):
    x = arrivals31(raw)
    ids, _ = audit31(x)
    baseline = eval31(x, truth, (0.7, 8, True), ids)
    dense = arrivals31(raw, True)
    revised = eval31(dense, truth, None, assigned=resolve33(dense))
    earlier = eval31(dense, truth, None, assigned=resolve33(dense, correct=False))
    return baseline, revised, earlier


if __name__ == "__main__":
    sys.path.insert(0, str(Path(sys.argv[1]).resolve()))
    import scene

    files = scene.inputs(sys.argv[2])
    run = int(sys.argv[3])
    rows = []
    for index, n, y, truth in scene.scenes(files, run):
        base, new, earlier = score(y, truth)
        rows.append(
            [
                run,
                index,
                n,
                base[1],
                new[0],
                new[1],
                new[2],
                new[3],
                new[4],
                new[6],
                earlier[1],
            ]
        )
    got = pd.DataFrame(
        rows,
        columns="run window emitters old_complete tracks complete emitted accepted matched echo earlier".split(),
    )
    expected = pd.read_csv(Path(__file__).with_name("scores.csv"))
    pd.testing.assert_frame_equal(
        got, expected[expected.run == run].reset_index(drop=True)
    )
    print(
        got.groupby("emitters")[
            ["old_complete", "earlier", "complete", "emitted", "matched"]
        ].sum()
    )
