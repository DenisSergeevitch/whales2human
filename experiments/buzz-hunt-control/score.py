"""Audit T-2061 on the two dates with nominal directional leads. See plan.md."""
from collections import Counter, defaultdict
import hashlib
from itertools import permutations
from pathlib import Path
import runpy
import sys

import numpy as np

PARENT = Path(__file__).resolve().parents[1] / "towards-buzz/towards_buzz.py"
if hashlib.sha256(PARENT.read_bytes()).hexdigest() != "51676bf35d3bdde2ea92ceb8261ff733a8188a1f83336eaebc682a9a03a0e497":
    raise ValueError("Use towards_buzz.py from 8f7bf60a")
parent = runpy.run_path(str(PARENT))
DATES = [d for d in parent["NEAR"] if d.startswith(("2003", "2018"))]
EXPECTED = [63, 32, 51, 27, 40, 41, 93, 93]


def read(path):
    with path.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != parent["SHA"]["clall.txt"]:
            raise ValueError("Wrong S429C input")
    rows = {tag: [] for d in DATES for tag in parent["NEAR"][d]}
    with path.open() as f:
        next(f)
        for line in f:
            _, t, tag, z = line.split()
            if tag[1:-1] in rows:
                rows[tag[1:-1]].append((float(t), float(z)))
    return {k: np.array(sorted(v)).T for k, v in rows.items()}


def build(data, date, a, b, shift=0):
    offsets = parent["NEAR"][date]
    x = parent["Whale"](data[a], offsets[a] + shift, None)
    y = parent["Whale"](data[b], offsets[b], None)
    y.learn(60)
    p = parent["Pair"](date, x, y)
    if len(p.g) <= 96 or not len(p.at):
        raise ValueError("Insufficient support")
    return x, y, p


def center(scores, groups):
    """All rotations in a cell give each tick equal weight."""
    sums = defaultdict(list)
    for key, score in zip(groups, scores, strict=True):
        sums[key].append(score)
    means = {k: np.mean(v) for k, v in sums.items()}
    return scores - np.array([means[k] for k in groups])


def support(g, groups, at):
    times = defaultdict(list)
    for t, k in zip(g, groups):
        times[k].append(t)
    cells = [times[groups[i]] for i in at]
    return (sum(len(v) == 1 for v in cells),
            sum(max(g[i] - v[0], v[-1] - g[i]) < 60 for i, v in zip(at, cells)))


def strata(x, y, g):
    side = np.sign(x.depth(g - 5) - y.depth(g))
    hunts = list(zip(x.hunt(g - 5), y.hunt(g)))
    cells = [(a, b, s) for (a, b), s in zip(hunts, side)]
    return side, hunts, cells


def earlier(x, y, p, side, cells):
    g, at = p.g, p.at
    e = g - 120
    score = side * (y.depth(e + 60) - y.depth(e) - y.past(e) @ y.w)
    covered = (y.hunt(e) == y.hunt(g)) & (e - y.hunt(e) >= 60) & np.isfinite(score)
    keys = [k for k, ok in zip(cells, covered) if ok]
    keep = covered[at]
    indices = (covered.cumsum() - 1)[at[keep]]
    # Pair.at includes one entry per buzz, even for a shared issue tick.
    i = np.searchsorted(g, x.buzz[:, 1] + 5).clip(max=len(g)-1)
    hit = (g[i] >= x.buzz[:, 1] + 5) & (g[i] < x.buzz[:, 1] + 10)
    np.testing.assert_array_equal(i[hit], at)
    overlap = (g[at[keep]] - 60 > x.buzz[hit, 0][keep]).sum()
    values = [center(s[covered], keys)[indices].mean() for s in (score, p.s)]
    print(f"  earlier n={len(indices)} overlaps={overlap} pre={values[0]:+.4f} post={values[1]:+.4f}")


def exclusions(x, y, g):
    """First failed gate, counting buzzes rather than ticks."""
    first = max(x.t[0], y.t[0]) + 70
    grid = np.arange(first, min(x.t[-1], y.t[-1]) - 130, 5)
    targets = x.buzz[:, 1] + 5
    t = grid[np.searchsorted(grid, targets).clip(max=len(grid)-1)]
    za, zb = x.depth(t - 5), y.depth(t)
    reason = np.select([
        (t < targets) | (t >= targets + 5),
        ~np.isfinite(x.hunt(t-5)) | ~np.isfinite(y.hunt(t)) | (t-y.hunt(t) < 60),
        ~np.isfinite(za + zb) | (za < 200) | (zb < 200) | (abs(za-zb) < 30),
        ~np.isfinite(y.past(t)).all(axis=1),
        (y.hunt(t+60) != y.hunt(t)) | ~np.isfinite(y.depth(t+60)),
    ], [0, 1, 2, 3, 4], default=5)
    np.testing.assert_array_equal(t[reason == 5], g)
    print("  outside/hunts/depth/past/follow-up/kept", *np.bincount(reason, minlength=6))


def pursuit(y, p, phase):
    """Post hoc control for recipient buzz starts. See dated addendum."""
    onset = y.buzz[:, 0]
    recent = np.searchsorted(onset, p.g) > np.searchsorted(onset, p.g-60)
    keys = list(zip(phase, recent))
    score = center(p.s, keys)
    groups = defaultdict(list)
    for i, k in enumerate(keys):
        groups[k].append(i)
    counts = np.bincount(p.at, minlength=len(keys))
    rng = np.random.default_rng(3156)
    shifted = np.zeros(9999)
    for indices in groups.values():
        at = np.repeat(np.arange(len(indices)), counts[indices])
        if len(at):
            offsets = rng.integers(len(indices), size=len(shifted))
            shifted += score[indices][(at + offsets[:, None]) % len(indices)].sum(axis=1)
    shifted /= len(p.at)
    observed = score[p.at].mean()
    lo, hi = np.quantile(shifted, [.025, .975])
    own = recent[p.at]
    print("  split singleton/no distant alternative: %d/%d" % support(p.g, keys, p.at))
    print(f"  own starts={own.sum()} without={score[p.at[~own]].mean():+.4f} "
          f"with={score[p.at[own]].mean():+.4f} split={observed:+.4f} rotated=[{lo:+.4f},{hi:+.4f}] >=obs={(shifted >= observed-1e-9).sum()}/9999")


def report(data, date, a, b, x, y, p):
    g, at, s = p.g, p.at, p.s
    side, hunts, cells = strata(x, y, g)
    phase = [(*k, (t-k[1]) // 300) for k, t in zip(cells, g)]
    # k in [24, N-25] leaves out exactly -24 through +23.
    excluded = (at[:, None] + np.arange(-24, 24)) % len(g)
    ref = (s.sum() - s[excluded].sum(axis=1)) / (len(g) - 48)
    original = (s[at] - ref).mean()
    within = center(s, cells)[at]
    late = center(s, phase)[at]
    ids = np.searchsorted(y.start, y.hunt(g[at])) + 1
    counts = Counter(ids)
    deletions = {k: within[ids != k].mean() for k in sorted(counts)} if len(counts) > 1 else {}
    state = "unresolved"
    if original <= 0 or within.mean() <= original / 2 or any(v <= 0 for v in deletions.values()):
        state = "fails"
    elif deletions:
        state = "retained"
    print(f"{a} -> {b}: A buzzes={len(x.buzz)} eligible ticks={len(g)} cases={len(at)} "
          f"distinct ticks={len(set(at))} B hunts={len(counts)}")
    print(f"  observed={s[at].mean():+.4f} shifts={original:+.4f} all={s[at].mean()-s.mean():+.4f} "
          f"hunts={center(s, hunts)[at].mean():+.4f} side={within.mean():+.4f} phase={late.mean():+.4f} {state}")
    print("  singleton/no distant alternative: side=%d/%d phase=%d/%d" %
          (*support(g, cells, at), *support(g, phase, at)))
    print("  B hunt:n:omit", " ".join(f"{k}:{counts[k]}:{v:+.4f}" for k, v in deletions.items()))
    misses = within < 0
    print(f"  negative/zero={misses.sum()}/{(within == 0).sum()}", end="")
    if misses.any():
        j = within.argmin()
        print(f" worst case #{j+1} B hunt {ids[j]} score={s[at[j]]:+.4f} contrast={within[j]:+.4f}", end="")
    print()
    exclusions(x, y, g[at])
    earlier(x, y, p, side, cells)
    pursuit(y, p, phase)
    for delta in (-20, 20):
        u, v, q = build(data, date, a, b, delta)
        keys = strata(u, v, q.g)[2]
        print(f"  A{delta:+d}s n={len(q.at)} side={center(q.s, keys)[q.at].mean():+.4f}")


def main(path):
    data = read(path)
    pairs = [(d, a, b) for d in DATES for a, b in permutations(parent["NEAR"][d], 2)]
    runs = [build(data, *pair) for pair in pairs]
    counts = [len(p.at) for x, y, p in runs]
    if counts != EXPECTED:
        raise ValueError(f"Parent counts differ: {counts}")
    for tag, (times, _) in data.items():
        print(tag, len(times), "marks")
    for pair, run in zip(pairs, runs):
        report(data, *pair, *run)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
