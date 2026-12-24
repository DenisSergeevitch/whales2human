"""Do whales that rest side by side stir and wake together? See plan-2.md.

Usage: python3 -I experiments/asleep/stir.py S06_DIR --planted | --real
"""
import importlib.util
import itertools
import pathlib
import sys

import numpy as np
import scipy.io

spec = importlib.util.spec_from_file_location("rest", pathlib.Path(__file__).with_name("rest.py"))
rest = importlib.util.module_from_spec(spec)
spec.loader.exec_module(rest)
folder, rng = sys.argv[1], np.random.default_rng(1)


def get(tag):
    path = rest.find(folder, tag)
    z, pitch = rest.load(path)
    m = scipy.io.loadmat(path, variable_names=["Aw", "fs"])
    fs = float(m["fs"].squeeze())
    a = np.nan_to_num(m["Aw"])
    cut = np.round(np.arange(len(z) + 1) * fs).astype(int).clip(0, len(a) - 1)
    jerk = np.r_[0, np.linalg.norm(np.diff(a, axis=0), axis=1)]
    return z, rest.rests(z, pitch), np.add.reduceat(jerk, cut[:-1]) / np.diff(cut).clip(1)


def stirs(v):
    """First seconds above 4 times the median after 5 s below it."""
    high = v > 4 * np.median(v)
    calm = np.convolve(high, np.ones(5), "full")[:len(v)]  # highs in this second and the 4 before
    return np.flatnonzero(high & (np.r_[0, calm[:-1]] == 0))


def share(sets):
    hit = n = 0
    for x, y in sets:
        for u, v in ((x, y), (y, x)):
            n += len(u)
            if len(u) and len(v):
                hit += np.sum(np.abs(u[:, None] - v).min(1) <= 3)
    return hit / max(n, 1)


def turn(sets, size):
    return [(x, np.sort((y + rng.integers(20, n - 20)) % n)) for (x, y), n in zip(sets, size)]


za, ra, ma = get("sw090a")
zb, rb, mb = get("sw090b")
offset, sets, size = 1449.7, [], []
for s, e, _ in ra.values:
    k = np.abs(rb.start + offset - s).values.argmin()
    if abs(rb.start[k] + offset - s) > 30:
        continue
    lo, hi = int(max(s, rb.start[k] + offset)) + 60, int(min(e, rb.end[k] + offset)) - 60
    shift = int(round(offset))
    sets.append((stirs(ma[lo:hi]), stirs(mb[lo - shift:hi - shift])))
    size.append(hi - lo)
print("common rest:", [f"{n} s, stirs {len(x)} and {len(y)}" for (x, y), n in zip(sets, size)])
if "--planted" in sys.argv:
    for part in (0, .1, .2, .4):
        hits = 0
        for _ in range(200):
            fake = []
            for (x, y) in turn(sets, size):
                take = x[rng.random(len(x)) < part]
                fake.append((x, np.unique(np.r_[y, take + rng.integers(-2, 3, len(take))])))
            null = np.array([share(turn(fake, size)) for _ in range(200)])
            hits += np.mean(null >= share(fake)) < .05
        print(f"shared stirs {100 * part:.0f}%: found {hits / 200:.2f}")
    sys.exit()
real, null = share(sets), np.array([share(turn(sets, size)) for _ in range(5000)])
lo, hi = np.quantile(null - null.mean(), [.025, .975])
d = real - null.mean()
print(f"stirs with a partner's within 3 s: {100 * real:.0f}%, turned {100 * null.mean():.0f}%, excess {100 * d:+.1f} points ({100 * (d - hi):+.1f} to {100 * (d - lo):+.1f}), one-sided p {(1 + np.sum(null >= real)) / 5001:.4f}")

pairs = []
for a, b, o in (("sw090a", "sw090b", 1449.7), ("sw100a", "sw100b", 2751.0)):
    (za, ra, _), (zb, rb, _) = get(a), get(b)

    def under(z, s, e):
        up, down = np.flatnonzero(z[:int(s)] < 1.5), np.flatnonzero(z[int(e):] < 1.5)
        return int(e) + down[0] - up[-1]

    got = []
    for s, e, _ in ra.values:
        k = np.abs(rb.start + o - s).values.argmin()
        if abs(rb.start[k] + o - s) <= 30:
            got.append((under(za, s, e), under(zb, rb.start[k], rb.end[k])))
    pairs.append(np.array(got, float))
    print(a, b, "time under in common rests, s:", [(int(x), int(y)) for x, y in got])
gap = lambda order: np.mean(np.concatenate([np.abs(p[:, 0] - p[list(q), 1]) for p, q in zip(pairs, order)]))
every = [gap(q) for q in itertools.product(*[itertools.permutations(range(len(p))) for p in pairs])]
real = gap([range(len(p)) for p in pairs])
print(f"mean difference in time under {real:.0f} s, with other rests of the pair {np.mean(every):.0f} s, as small in {np.mean(np.array(every) <= real + 1e-9):.4f} of {len(every)} matchings")
