"""Four receivers propose a site and its mixed-path rival. Score both peaks on the fifth."""
import math
import runpy
import sys
from bisect import bisect_left, bisect_right
from hashlib import sha256
from itertools import combinations, product
from pathlib import Path

import numpy as np
from scipy.optimize import least_squares

REFERENCE = runpy.run_path("experiments/adeon/bahamas.py")
DETECT = runpy.run_path("experiments/autec-echo/check.py")
SEC = DETECT["SEC"]  # five ticks per sample, exact published offset
NAMES = "ABCEF"
XYZ = REFERENCE["PLACE"] * [1, 1, -1]
BOUNDS = np.array([[8000, -1000, 100], [21000, 12500, 1400]])
SHIFTS = np.r_[0, -1000:0:100, 100:1001:100]
LIMIT = 16000  # histogram half-range in ms, checked against predictions
WINDOW = .015


def recordings(folder):
    manifest = Path("experiments/adeon/bahamas.sha256").read_text(encoding="ascii")
    assert sha256(manifest.encode()).hexdigest() == (
        "c8968b9560cbb45ef7bce8bd67e46597bd6c2f601a7c4bda4b93b77518555b14")
    hashes = {name: h for h, name in map(str.split, manifest.splitlines())}
    out = []
    for name, channel, late in zip(NAMES, REFERENCE["CHANNEL"], REFERENCE["LATE"], strict=True):
        parts = []
        for start, span in [(600, "45-50"), (900, "50-55")]:
            file = f"{channel}_{span}.wav"
            row = dict(file=file, sha256=hashes[file], start_s=start, add_s=-late)
            parts.append(DETECT["peaks"](folder, row))
        print(name, "peaks in the two files", *map(len, parts))
        out.append(np.concatenate(parts))
    return out


def travel(points):
    """Columns A-D,A-R,B-D,B-R,... where R uses the reflected receiver."""
    ears = (XYZ[:, None] * np.array([[1, 1, 1], [1, 1, -1]])).reshape(-1, 3)
    delta = np.atleast_2d(points)[:, None] - ears
    return np.sqrt(np.einsum("ijk,ijk->ij", delta, delta)) / 1500


def ranges(point):
    # Independent direct distance. Use the squared-range identity for reflection.
    x, y, z = point
    times = []
    for a, b, depth in XYZ:
        r = math.dist((x, y, z), (a, b, depth))
        times.extend((r, math.sqrt(r*r + 4*z*depth)))
    return np.array(times) / 1500


def grid(bounds, step):
    axes = [range(a, b+1, step) for a, b in zip(*bounds)]
    return np.stack(np.meshgrid(*axes, indexing="ij"), axis=-1).reshape(-1, 3)


def histograms(streams):
    """All ordered differences. Remove diagonal self-pairs only."""
    for i, a in streams.items():
        for j, b in streams.items():
            if i > j:
                continue
            lag = np.rint((b[None, :] - a[:, None]) / (SEC//1000)).astype(int).ravel()
            lag = lag[np.abs(lag) <= LIMIT]
            counts = np.bincount(LIMIT + lag, minlength=2*LIMIT+1)
            if i == j:
                counts[LIMIT] -= len(a)
            yield (i, j), np.r_[0, np.cumsum(counts)]


def scores(times, hist, width):
    total = np.zeros(len(times), dtype=np.int64)
    for (i, j), c in hist.items():
        pairs = [(2*i, 2*i+1)] if i == j else product([2*i, 2*i+1], [2*j, 2*j+1])
        for u, v in pairs:
            centre = np.rint(1000*(times[:, v] - times[:, u])).astype(int) + LIMIT
            assert centre.min() >= width and centre.max() + width <= 2*LIMIT
            total += c[centre + width+1] - c[centre - width]
    return total


def strongest(streams, coarse, coarse_times):
    hist = dict(histograms(streams))
    total = scores(coarse_times, hist, 50)
    candidates = []
    for _ in range(8):
        p = coarse[total.argmax()]
        total[np.sum((coarse[:, :2] - p[:2])**2, axis=1) < 300**2] = -1
        candidates.append(grid((np.maximum(p-100, BOUNDS[0]),
                                np.minimum(p+100, BOUNDS[1])), 10))
    sites = np.concatenate(candidates)
    fine = scores(travel(sites), hist, 15)
    site = np.array(min(map(tuple, sites[fine == fine.max()])))
    # Check the winning score with raw integer differences instead of lag histograms.
    times = travel(site)[0]
    assert np.max(np.abs(times - ranges(site))) < 1e-12
    ears = [2*i+k for i in streams for k in range(2)]
    verify = 0
    for u, v in combinations(ears, 2):
        a, b = streams[u//2], streams[v//2]
        delta = round(1000*(times[v]-times[u]))
        diff = (b[:, None] - a[None, :]).ravel()
        ticks = SEC // 1000
        q, r = np.divmod(diff, ticks)
        rounded = q + ((2*r > ticks) | ((2*r == ticks) & (q % 2 != 0)))
        verify += np.count_nonzero(abs(rounded-delta) <= 15)
        if u//2 == v//2 and abs(delta) <= 15:
            verify -= len(a)
    assert verify == fine.max()
    return site, times, verify


def rival(site, p):
    target = p[[1, 2, 4, 8]]
    def residual(x):
        d = travel(x)[0, [0, 2, 4, 8]] - target
        return d - d.mean()
    fit = least_squares(residual, [*site[:2], 150], bounds=BOUNDS)
    t = travel(fit.x)[0]
    assert np.max(np.abs(t - ranges(fit.x))) < 1e-12
    offset = (target - t[[0, 2, 4, 8]]).mean()
    return t + offset, np.max(abs(fit.fun)), fit.success


def forecasts(all_peaks, hidden, coarse, coarse_times):
    print(NAMES[hidden], "hidden")
    print("start best_score G_error_ms supported anchors queries")
    blocks = []
    for start in range(690, 930, 30):
        streams = {i: t[(t >= (start-8)*SEC) & (t < (start+38)*SEC)]
                   for i, t in enumerate(all_peaks) if i != hidden}
        site, p, score = strongest(streams, coarse, coarse_times)
        g, error, ok = rival(site, p)
        supported = ok and error <= .025
        ref = next(i for i in [1, 2, 4] if i != hidden)
        times = streams[ref] / SEC
        anchors = times[(times >= start) & (times < start+30)]
        emitted = anchors - p[2*ref]
        votes = np.zeros(len(anchors), dtype=int)
        for i, ticks in streams.items():
            if i != ref:
                votes += (abs(ticks[:, None]/SEC - (emitted+p[2*i])) <= WINDOW).any(0)
        kept = emitted[(votes >= 2) & supported]
        paths = np.stack([p, g])[:, 2*hidden:2*hidden+2]
        blocks.append(kept[:, None, None] + paths)
        print(start, score, f"{error*1000:.4f}", int(supported), len(anchors), len(kept))
    return blocks


def counts(peaks, expected, added=None):
    """Expected shape query x shift x candidate x arrival. Count distinct ordered pairs."""
    left = np.searchsorted(peaks, expected-WINDOW)
    right = np.searchsorted(peaks, expected+WINDOW, side="right")
    each = right-left
    shared = np.maximum(0, right.min(-1) - left.max(-1))
    if added is not None:
        near = abs(added[:, None, None, None, :] - expected[..., None]) <= WINDOW
        each += near.sum(-1)
        shared += near.all(-2).sum(-1)
    out = each.prod(-1)-shared

    # Check every row by constructing the index pairs directly, including planted peaks.
    for i, row in enumerate(expected):
        extra = [] if added is None else list(added[i])
        for j, shift in enumerate(row):
            for k, pair in enumerate(shift):
                bins = []
                for t in pair:
                    lo, hi = bisect_left(peaks, t-WINDOW), bisect_right(peaks, t+WINDOW)
                    ids = list(range(lo, hi))
                    ids.extend(len(peaks)+m for m, u in enumerate(extra) if abs(u-t) <= WINDOW)
                    bins.append(ids)
                assert out[i, j, k] == sum(a != b for a, b in product(*bins))
    return out


def outcomes(n):
    p, g = n[..., 0], n[..., 1]
    return np.stack([(p == 1) & (g == 0), (p == 0) & (g == 1), (p+g == 0),
                    ((p+g > 1) & ((p == 0) | (g == 0))), (p > 0) & (g > 0)], axis=-1)


def score_block(peaks, forecasts):
    expected = forecasts[:, None] + SHIFTS[None, :, None, None]/1000
    verdict = outcomes(counts(peaks, expected))
    assert np.all(verdict.sum(-1) == 1)
    reverse = outcomes(counts(peaks, expected[:, :, ::-1]))
    assert np.array_equal(reverse, verdict[..., [1, 0, 2, 3, 4]])
    columns = [verdict]
    for k in [0, 1]:
        planted = counts(peaks+2, expected, forecasts[:, k])
        recovered = outcomes(planted)[:, 0, k]
        substitute = planted[:, :, 1-k] == 1
        columns.append(np.stack([np.broadcast_to(recovered[:, None], substitute.shape),
                                 substitute], axis=-1))
    return np.concatenate(columns, axis=-1).sum(0)


def averages(rows):
    n = rows[:, 0, :5].sum(1)
    if np.any(n == 0):
        return np.full(rows.shape[1:], np.nan)
    return (rows/n[:, None, None]).mean(0)


def percentages(values):
    return " ".join(f"{v*100:.4f}" for v in values)


def contrasts(rows):
    pooled, e = averages(rows), averages(rows[[3]])
    wrong = pooled[:, [6, 8]].mean(1)
    values = [pooled[0, 0], pooled[0, 1], pooled[1:, 0].max(),
              e[0, 0], e[0, 1], e[1:, 0].max(), wrong[0], wrong[1:].mean()]
    p, g, top, ep, eg, etop, sub, null = values
    return percentages(values), p > max(g, top) and ep > max(eg, etop) and sub <= null


def summarize(table):
    print("hidden shift_ms P G absent multiple_one both planted_P_recovered "
          "G_substitute planted_G_recovered P_substitute")
    rows = table.sum(1)
    for name, group in zip(NAMES, rows):
        for shift, row in zip(SHIFTS, group):
            print(name, shift, *row)
    print("equal receiver percent by shift, same columns")
    for shift, row in zip(SHIFTS, averages(rows)):
        print(shift, percentages(row))
    print("omitted_start P G best_shift_P E_P E_G E_best_shift_P "
          "substitution mean_shift_substitution in percent")
    main, better = contrasts(rows)
    print("none", main)
    for i in range(8):
        print(690+30*i, contrasts(rows-table[:, i])[0])
    n = table[:, :, 0, :5].sum(-1)
    support = np.all(n.sum(1) >= 20) and np.all((n > 0).sum(1) >= 4)
    if "--audit" in sys.argv:
        unique = table[:, :, 0, 5]
        print("post hoc P planted unique A B C E F", *unique.sum(1))
        print("post hoc blocks with planted unique", *(unique > 0).sum(1))
        meets = np.all(unique.sum(1) >= 20) and np.all((unique > 0).sum(1) >= 4)
        print("post hoc support if P must be recoverable", bool(meets))
    print("queries A B C E F", *n.sum(1))
    print("blocks with queries", *(n > 0).sum(1))
    print("verdict", ("pass" if better else "unresolved") if support else "insufficient support")


def main(folder):
    peaks = recordings(folder)
    coarse = grid(BOUNDS, 100)
    times = travel(coarse)
    locked = [forecasts(peaks, h, coarse, times) for h in range(5)]
    rows = []
    for stream, blocks in zip(peaks, locked):
        rows.append([score_block(stream/SEC, block) for block in blocks])
    summarize(np.array(rows))
    if "--audit" in sys.argv:
        print("post hoc P single-path detections and mean across shifted timings")
        print("hidden D mean_D R mean_R")
        for name, stream, blocks in zip(NAMES, peaks, locked):
            obs = stream/SEC
            pred = np.concatenate(blocks)[:, 0, :]
            times = pred[:, None, :] + SHIFTS[None, :, None]/1000
            hit = np.searchsorted(obs, times + WINDOW, side="right") > np.searchsorted(obs, times - WINDOW)
            total = hit.sum(axis=0)
            print(name, total[0, 0], total[1:, 0].mean(), total[0, 1], total[1:, 1].mean())


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Use Python with assertions enabled")
    main(Path(sys.argv[1]))
