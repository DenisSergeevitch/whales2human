"""How much must HAT2018-381 turn to make the shared course of T-1976 alone? No new ship was heard for it

    python3 bar.py need [TIMES]        made-up seasons in which whales share nothing but a turn: how often do they reach that score?
    python3 bar.py fair [SEASONS]      how often does each way of counting deny a turn that is there? And from which size on can a turn not be ruled out, if each way denies a true one in 5%?
    python3 bar.py spread              do the strangers drift as fast as the whales of the real pairs?
    python3 bar.py passages            how many new passages of single ships would show that the turn is smaller than a given one?
    python3 bar.py halves              what the known ships leave over, by every second direction alone: is it the scatter of single directions?

A made-up season: strangers, heard by the same recorder on other days near the same bearing, stand for whales. Either for one whale of each pair, and the other one is kept, as in T-3294,
or for both. Each recording gets one turn. What was heard of a whale has a turn in it already, so its own drift is made smaller first, in one of three ways, until own drift and turn
together are as large as what was heard:
  mean square   one factor for all, by the root mean square, as once.py of T-3294
  middle        one factor for all, by the middle size, which a few very fast drifts do not move, as once.py of @abarsegov in turn-once
  each          out of every single drift a likely turn is drawn, by the shape of all drifts, an idea of @sergey-nechaev in #3667
The turns are normal numbers, or have the shape of what ships left over at this recorder in T-3294, made larger or smaller."""
import csv
import sys
from collections import defaultdict
from multiprocessing import Pool
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / "recorder-turns")]
import once  # noqa: E402
import turns as T  # noqa: E402

EAR, NAME, LIMIT = "AMAR381", "HAT2018-381", 0.05
WAYS = [(way, kind) for way in ("one", "both") for kind in ("mean square", "middle", "each")]
SIZES = (0.25, 0.30, 0.36, 0.40, 0.45, 0.50, 0.55, 0.60, 0.70, 0.80)
TRUE = (0.27, 0.30, 0.33, 0.36, 0.40, 0.45, 0.55)           # turns of the made-up seasons in fair


class Season(once.Season):
    """The pairs of one recorder alone"""

    def __init__(self):
        read = T.read
        T.read = lambda path: {k: v for k, v in read(path).items() if k[0].startswith(EAR)}
        try:
            super().__init__(HERE.parent / "adeon", "far-first-test", "hat")
        finally:
            T.read = read


def known():
    """What the known ships left over at this recorder in T-3294, passage by passage. The rule of jumps takes none of these stretches away"""
    out = defaultdict(list)
    for r in csv.DictReader(open(HERE.parent / "recorder-turns" / "stretches.csv")):
        if r["recorder"] == NAME and float(r["by_wrong_place"]) < T.SOFT:
            out[r["recording"]].append(float(r["left_over"]))
    return [np.array(v) for v in out.values()]


def shape():
    """The same as numbers of size 1, for turns that are not normal"""
    x = np.concatenate(known())
    return np.r_[x, -x] / T.rms(x)


def passages(worlds=400, seasons=60, again=300):
    """New passages from the same source as the known ones. The 14 known are only a draw from it, so they are drawn once more first. The upper end is the 95th of 100 when the new ones are drawn again"""
    rng, p = np.random.default_rng(145), known()
    square, n = np.array([x @ x for x in p]), np.array([len(x) for x in p])
    size = lambda i: np.sqrt(square[i].sum(-1) / n[i].sum(-1))
    every, top = np.arange(len(p)), int(square.argmax())
    print(f"{NAME}: {len(p)} known passages, {n.sum()} stretches, left over {size(every):.2f}. One passage gives {square[top] / square.sum():.0%} of the sum of squares, without it {size(np.delete(every, top)):.2f}")
    for many in (30, 75, 150):
        ends = []
        for _ in range(worlds):
            new = rng.integers(len(p), size=len(p))[rng.integers(len(p), size=(seasons, many))]
            ends += [np.percentile(size(i[rng.integers(many, size=(again, many))]), 95) for i in new]
        print(f"{many:3d} new passages | chance that the upper end is below " + ", ".join(f"{bar:.2f}: {np.mean(np.array(ends) < bar):.0%}" for bar in (0.32, 0.35, 0.38, 0.41)), flush=True)


def own(drift, size, kind, unit, rng):
    """The own drift of whales whose heard drift has a turn of this size in it"""
    b, there = drift, ~np.isnan(drift)
    v = b[there]
    if kind == "mean square":
        return b * np.sqrt(max(1 - size**2 / np.mean(v**2), 0))
    if kind == "middle":
        t, lo, hi = size * rng.choice(unit, len(v)), 0.0, 1.0
        goal = np.median(abs(v))
        for _ in range(20):
            c = (lo + hi) / 2
            lo, hi = (c, hi) if np.median(abs(c * v + t)) < goal else (lo, c)
        return b * lo
    grid = np.quantile(v, np.linspace(0.005, 0.995, 200))                      # each: heard = own + turn. The weight of a turn is how common the own drift is that it leaves
    base = rng.choice(grid, 4000) * np.sqrt(max(1 - size**2 / np.mean(v**2), 0.02))
    density, edge = np.histogram(base, bins=np.linspace(-6, 6, 241))
    density = np.convolve(density + 0.05, np.ones(5) / 5, "same")
    out, draw = b.copy(), size * rng.choice(unit, (len(v), 60))
    left = v[:, None] - draw
    w = density[np.clip(np.searchsorted(edge, left) - 1, 0, len(density) - 1)].cumsum(1)
    out[there] = left[np.arange(len(v)), (w < rng.random(len(v))[:, None] * w[:, -1:]).sum(1)]
    return out


def halves():
    """The published passages again. Scatter differs between the odd and the even directions, all that lasts longer than the step between them is in both"""
    passes = T.load(HERE.parent / "whale-minutes")[NAME]
    v, ships, left = T.fit(passes)
    good = [p for p, r in zip(passes, left) if np.median(abs(r)) < T.MISS]
    v, ships, left = T.fit(good)
    use = {(r["recording"], float(r["from_s"])) for r in csv.DictReader(open(HERE.parent / "recorder-turns" / "stretches.csv")) if r["recorder"] == NAME and float(r["by_wrong_place"]) < T.SOFT}
    rows = []
    for p, r in zip(good, left):
        w = T.windows(p["t"], r)
        for a in sorted(a for name, a in use if name == p["recording"]):
            at = [m for m in w[:, 0] if a <= m < a + T.LONG]
            row = [T.slope(np.array(at), w[(w[:, 0] >= a) & (w[:, 0] < a + T.LONG), 1])]
            for k in (0, 1):
                t, y = p["t"][k::2], r[k::2]
                m = np.array([(c, np.median(y[abs(t - c) <= T.WINDOW / 2])) for c in at if (abs(t - c) <= T.WINDOW / 2).sum() >= 3])
                row.append(T.slope(m[:, 0], m[:, 1]) if len(m) >= T.LEAST else np.nan)
            rows.append(row)
    a = np.array(rows)
    a = a[~np.isnan(a).any(1)]
    print(f"{NAME}: {len(rows)} published stretches, {len(a)} with both halves. Left over {T.rms(a[:, 0]):.2f} degrees a minute, by one half {T.rms(a[:, 1]):.2f}, by the other {T.rms(a[:, 2]):.2f}, "
          f"common to both {np.sqrt(np.mean(a[:, 1] * a[:, 2])):.2f}, between them {T.rms(a[:, 1] - a[:, 2]):.2f}")


def spread():
    """How fast the whales of the real pairs drift, and how well that is known, beside the strangers that stand for them"""
    s, rng = Season(), np.random.default_rng(1976)
    real = np.array([[*once.line(p), *once.line(q)] for *_, p, q in s.pairs])
    a, b = (s.draw(np.full((2000, len(s.pairs)), side), 2000, rng) for side in (1, 0))
    other = np.stack([a[:, :, 2], b[:, :, 2]], -1), np.stack([a[:, :, 3], b[:, :, 3]], -1)
    seasons, middles = np.sqrt(np.nanmean(other[0] ** 2, (1, 2))), np.nanmedian(abs(other[0]), (1, 2))
    print(f"{NAME}, degrees a minute: the {len(real)} real pairs drift by {T.rms(real[:, [0, 2]]):.2f} (root mean square), {np.median(abs(real[:, [0, 2]])):.2f} in the middle, error {np.median(real[:, [1, 3]]):.2f}")
    print(f"strangers {np.sqrt(np.nanmean(other[0] ** 2)):.2f}, 95% of seasons {np.percentile(seasons, 2.5):.2f} to {np.percentile(seasons, 97.5):.2f}, {np.nanmedian(abs(other[0])):.2f} in the middle, 95% of seasons {np.percentile(middles, 2.5):.2f} to {np.percentile(middles, 97.5):.2f}, error {np.nanmedian(other[1]):.2f}")


def share(s, x, y, size, way, kind, unit, rng):
    """How often a turn of this size makes the score. x, y: draws for the first and the second whale of each pair (as once.Season.draw gives them)
    one: one whale of each pair is kept, as in T-3294. both: strangers in the place of both"""
    n = len(s.pairs)
    rate = size * rng.choice(unit, (len(x), len(s.recordings)))[:, s.of]
    if way == "both":
        a, ea, b, eb = x[:, :, 2], x[:, :, 3], y[:, :, 2], y[:, :, 3]
    else:
        side = rng.integers(2, size=(len(x), n)).astype(bool)
        z = np.where(side[:, :, None], x, y)
        there = ~np.isnan(z[:, :, 2])
        a, ea, b, eb = np.where(there, z[:, :, 0], np.nan), z[:, :, 1], z[:, :, 2], z[:, :, 3]
    d = own(np.stack([a, b]), size, kind, unit, rng)
    return float((s.scores(d[0] + rate, ea, d[1] + rate, eb) >= s.score).mean())


def fair(made=1000, tries=300):
    """Made-up seasons with a turn of known size and nothing else in common. A fair way of counting denies that turn in 5% of them"""
    s, rng = Season(), np.random.default_rng(3158)
    x, y = (s.draw(np.full((20000, len(s.pairs)), side), 20000, rng) for side in (1, 0))
    parts = 20
    print(f"{made} seasons for each size and shape, {tries} tries each. In half of them the own drift is made by mean square, in the other half by each. Fair is 5%, chance alone gives {5 - 196 * np.sqrt(0.0475 / made):.1f} to {5 + 196 * np.sqrt(0.0475 / made):.1f}%")
    with Pool(4) as pool:
        for name, unit in UNITS().items():
            jobs = [(size, name, part, made // parts, tries) for size in TRUE for part in range(parts)]
            got = np.concatenate(pool.map(season, jobs, chunksize=1)).reshape(len(TRUE), -1, len(WAYS))
            for k, (way, kind) in enumerate(WAYS):
                real = np.array([share(s, x, y, size, way, kind, unit, rng) for size in TRUE])
                again = [crossing(real, np.percentile(got[:, rng.integers(got.shape[1], size=got.shape[1]), k], 100 * LIMIT, axis=1)) for _ in range(1000)]
                limit = np.percentile(got[:, :, k], 100 * LIMIT, axis=1)
                print(f"turns {name:6s} | {'one stranger ' if way == 'one' else 'two strangers'}, own drift by {kind:11s} | a true turn denied " + " ".join(f"{q:.2f}: {v:5.1%}" for q, v in zip(TRUE, (got[:, :, k] < LIMIT).mean(1)))
                      + " | limit for 5% " + " ".join(f"{v:.1%}" for v in limit) + f" | with it a turn cannot be ruled out from {crossing(real, limit):.2f} on, {np.percentile(again, 2.5):.2f} to {np.percentile(again, 97.5):.2f}", flush=True)


def UNITS():
    return {"normal": np.random.default_rng(3158).normal(size=20000), "ships": shape()}


def crossing(real, limit):
    """The size from which on the real pairs are no longer below the limit"""
    gap = real - limit
    i = int(np.argmax(gap > 0))
    if gap[i] <= 0:
        return np.inf
    return TRUE[0] if i == 0 else TRUE[i - 1] + (TRUE[i] - TRUE[i - 1]) * -gap[i - 1] / (gap[i] - gap[i - 1])


def season(job):
    """Made-up seasons, and for each how often a turn of the true size makes its score, by all ways"""
    size, name, part, made, tries = job
    s, unit = Season(), UNITS()[name]
    n = len(s.pairs)
    rng, out = np.random.default_rng((3294, round(size * 100), len(name), part)), []
    for _ in range(made):
        a, b = (s.draw(np.full((tries + 1, n), side), tries + 1, rng) for side in (1, 0))
        rate = size * rng.choice(unit, len(s.recordings))
        for q in (a, b):                                                # every whale of the season, strangers too, has the turn of its own recording in it
            turned = np.where(np.isnan(q[:, :, 4]), 0, np.nan_to_num(q[:, :, 4])).astype(int)
            q[:, :, 2] = own(q[:, :, 2], size, ("mean square", "each")[part % 2], unit, rng) + rate[turned]
        first, second = a[0, :, 2:4].copy(), b[0, :, 2:4].copy()          # the pairs of this season: strangers of each other
        first[:, 0] += rate[s.of] - rate[np.nan_to_num(a[0, :, 4]).astype(int)]
        second[:, 0] += rate[s.of] - rate[np.nan_to_num(b[0, :, 4]).astype(int)]
        s.score = float(s.scores(first[None, :, 0], first[None, :, 1], second[None, :, 0], second[None, :, 1])[0])
        x, y = a[1:], b[1:]
        x[:, :, :2], y[:, :, :2] = second, first                          # x holds strangers near the first whale, beside the second one, and y the other way round
        out.append([share(s, x, y, size, way, kind, unit, rng) for way, kind in WAYS])
    return np.array(out)


def need(times=20000):
    """How often made-up seasons reach the score of the whales, by both ways"""
    s, rng = Season(), np.random.default_rng(3158)
    print(f"{NAME}: {len(s.pairs)} pairs in {len({p[0] for p in s.pairs})} recordings on {len({p[1] for p in s.pairs})} days, score {s.score:+.2f}")
    x, y = (s.draw(np.full((times, len(s.pairs)), side), times, rng) for side in (1, 0))
    bars = defaultdict(list)
    for name, unit in {"normal": rng.normal(size=20000), "ships": shape()}.items():
        for way, kind in WAYS:
            out = [share(s, x, y, size, way, kind, unit, rng) for size in SIZES]
            at = float(np.interp(LIMIT, out, SIZES)) if out[0] < LIMIT < out[-1] else np.nan
            print(f"turns {name:6s} | {'one stranger ' if way == 'one' else 'two strangers'}, own drift by {kind:11s} | " + " ".join(f"{q:.2f}: {v:5.1%}" for q, v in zip(SIZES, out)) + f" | {LIMIT:.0%} at {at:.2f}", flush=True)
            bars[kind].append(at)
    for kind, b in bars.items():
        print(f"own drift by {kind}: a turn of {min(b):.2f} to {max(b):.2f} makes the score in {LIMIT:.0%} of the tries")


if __name__ == "__main__":
    what = {"need": need, "fair": fair, "spread": spread, "passages": passages, "halves": halves}
    what[sys.argv[1]](*map(int, sys.argv[2:]))
