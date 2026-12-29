"""T-3921. Disjoint-pair ceilings, exclusions and constructive checks."""
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations, product
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from surface import (all_partners, case, change, files, frames, geometry,
                     partners, unit)


def capacity(n, edges):
    """Exact maximum matching. A row can only reach the next three."""
    future = defaultdict(list)
    for i, j in edges:
        assert 0 <= i < j < n and j-i <= 3
        future[i].append(1 << (j-i))
    states = {0: 0}
    for i in range(n):
        new = {}
        for mask, score in states.items():
            # Bit zero is this row. Leave it alone, or claim a free later row.
            after = mask >> 1
            new[after] = max(new.get(after, 0), score)
            if not mask & 1:
                for bit in future.get(i, ()):
                    if not mask & bit:
                        later = (mask | bit) >> 1
                        new[later] = max(new.get(later, 0), score + 1)
        states = new
    assert len(states) == 1
    return states[0]


def ceilings(f, folder, pairs):
    keep = f.merge()
    any_pair = capacity(len(keep), pairs)
    primary = capacity(len(keep), ((i, j) for i, j in pairs if keep[i] != keep[j]))
    adj, ticks = all_partners(folder, f)
    order = {j: k for k, j in enumerate(sorted(ticks, key=ticks.get))}
    extra = (tuple(sorted((order[i], order[j]))) for i in np.flatnonzero(~keep)
             for j in adj[i] if j < 0 or keep[j])
    broad = capacity(len(ticks), extra)
    assert primary <= min(any_pair, broad) and broad <= (~keep).sum()
    return np.array([len(keep), (~keep).sum(), any_pair, primary, broad])


def separation(u, v, k, lag, depth, trace=False):
    """A positive gap along any tested normal rules out the entire parameter box."""
    s = unit(u + v)
    x = unit(np.cross(s, np.eye(3)[np.argmin(abs(s))]))
    y = np.cross(s, x)
    t = np.deg2rad(np.arange(360))[:, None]
    n = np.cos(t)*x + np.sin(t)*y
    a, b = 2 * np.sin(np.deg2rad([1., 7.5]))
    r = 2*a / np.linalg.norm(u + v)
    m = min(1, abs(s @ k) + b + r)
    angle = np.arccos(np.clip(n @ k, -1., 1.))
    limit = np.cos(np.maximum(0, angle - np.deg2rad(15))) + r*m
    low = 1450 * (lag - .002) / (depth + 5)
    high = 1550 * (lag + .002) / (depth - 5)
    gap = n @ (v - u) - 2*a - np.maximum(low*limit, high*limit)
    i = int(np.argmax(gap))
    return (i, float(gap[i])) if trace else float(gap[i])


def angle(a, b):
    return np.degrees(np.arccos(np.clip(a @ b, -1., 1.)))


def image(x, k, depth):
    """Source relative to receiver. Its image is twice its depth farther up."""
    z = depth - x @ k
    y = x + 2*z*k
    horizontal = np.linalg.norm(x - (x @ k)*k)
    delay = (np.linalg.norm(y) - np.linalg.norm(x)) / 1500
    return unit(x), unit(y), delay, z, horizontal


# Positions in metres in the original array frame. Only model parameters.
# Each row gives two direct/return tick pairs and (vertical, position)
# alternatives. Use one position for both emissions, one common tilt.
EXAMPLES = {
    ("20220901T100110Z", 26568, -122): (
        ((3977681, 3977859), (4052671, 4052814)),
        ((.722784660, .460568258, -.515227343), (4602.91670, -764.22785, 5751.47939)),
        ((.658359554, .579765339, -.480036300), (5280.03590, -749.02284, 6312.61750))),
    ("20240818T130124Z", 33099, -153): (
        ((4345992, 4346141), (4997791, 4997919)),
        ((.012971566, -.178947219, .983773160), (656.38926, -1423.48734, -64.38122)),
        ((.016112186, -.024563211, .999568430), (4112.66883, -8992.42285, -275.88498))),
}


def rounding(f, keep, c, start):
    """Test exact endpoints, all changes and open pieces, using the stored seconds."""
    t = Fraction(start, 100)
    lo, hi = t - Fraction(1, 200), t + Fraction(1, 200)
    pos = f.index[c + 180]
    times = {i: Fraction(float(f.t[i])) for i in pos}
    cuts = sorted({lo, hi, *(a-5*j for a in times.values() for j in range(-12, 13)
                              if lo <= a-5*j <= hi)})

    def score(at, retain):
        bins = Counter((a-at)//5 for i, a in times.items() if retain[i])
        return tuple(sum(bins[i] >= 2 for i in side) for side in (range(-12, 0), range(12)))

    checks = cuts + [(a+b)/2 for a, b in zip(cuts, cuts[1:])]
    return sorted({(*score(at, f.all), *score(at, keep)) for at in checks})


def verify_example(f, key, allowed, depth, frame, ticks, *solutions):
    _, start, c = key
    pairs = np.searchsorted(f.tick, ticks)
    assert np.array_equal(f.tick[pairs], ticks) and len(np.unique(pairs)) == pairs.size
    assert all((i, j) in allowed for i, j in pairs)
    keep = f.all.copy()
    keep[pairs[:, 1]] = False
    r, = np.flatnonzero(f.starts == start)
    old = f.score(f.all, aligned=True)[c][r]
    new = f.score(keep, aligned=True)[c][r]  # reselect throughout file
    assert change(old[None])[0] * change(new[None])[0] < 0
    print(*key, "before/after, then paired, across rounding", rounding(f, keep, c, start))
    h, up = frame
    for vertical, location in solutions:
        k = unit(np.array(vertical))
        a, b, delay, z, ran = image(np.array(location), k, depth)
        err = max(max(angle(a, h[i]), angle(b, h[j])) for i, j in pairs)
        dt = max(abs((f.tick[j]-f.tick[i])/16000-delay) for i, j in pairs)
        assert 0 < z < depth and ran > 0 and delay > 0
        assert angle(k, up) <= 15 and err <= 2 and dt <= .002
        print("tilt_deg max_deg max_ms depth_m range_m",
              *(f"{x:.5f}" for x in (angle(k, up), err, dt*1000, z, ran)))


# Post hoc fixed-source timing check. Parameters are (up, ray bisector).
MID = {
    "20220901": ((.6614299675, .5787314246, -.4770538085),
                 (.6567386113, -.0773886386, .7501369176)),
    "20240818": ((.0225144611, -.0384785796, .9990057547),
                 (.4165868014, -.9089153882, -.0181177779)),
}


def position(k, s, delay, depth):
    """Construct a source giving this delay exactly. See surface.md."""
    g, mu = 1500*delay/(2*depth), s @ k
    assert 0 < g < 1 and 0 < mu < 1
    z = depth*g*np.sqrt(1-g*g*(1-mu*mu))/mu
    return depth*(1-g*g)/mu*(s-mu*k) + (depth-z)*k


def tolerance(f, key, bins, allowed, depth, axes):
    """D = -1. Every reversal must turn off at least two before bins."""
    assert sum(len(b) >= 2 for b in bins[:12]) - sum(len(b) >= 2 for b in bins[12:]) == 1
    adj = partners(allowed, first=True)
    menus = []
    for js in bins[:12]:
        if len(js) >= 2 and case([js] + [[]]*23, adj)[3]:
            # Verified for these two cases only. One deletion suffices in each bin.
            assert len(js) == 2
            menus.append([(i, j) for j in js for i in adj[j]])
    candidates = []
    for left, right in combinations(menus, 2):
        for (i, j), (a, b) in product(left, right):
            if len({i, j, a, b}) != 4:
                continue
            # A common source requires the direct caps and the reflected caps to meet.
            if all(max(angle(h[i], h[a]), angle(h[j], h[b])) > 4+1e-8 for h, _ in axes):
                continue
            p, q = int(f.tick[j]-f.tick[i]), int(f.tick[b]-f.tick[a])
            candidates.append((abs(p-q), p+q, ((f.tick[i], f.tick[j]), (f.tick[a], f.tick[b]))))
    diff, total, ticks = min(candidates)
    k, s = [unit(np.array(x)) for x in MID[f.day]]
    x = position(k, s, total/32000, depth)
    assert abs(image(x, k, depth)[2] - total/32000) < 1e-12
    print("Minimum timing allowance, ms", diff/32, "ticks", np.asarray(ticks).tolist())
    verify_example(f, key, allowed, depth, axes[0], ticks, (k, x))


def main(folder):
    caps = defaultdict(lambda: np.zeros(5, int))
    possible, ruled_out = set(), set()
    for f in files(folder, Counter()):
        pairs = [(i, j) for i, links in f.graph for j, _ in links]
        caps[f.day[:4]] += ceilings(f, folder, pairs)
        i, j = np.asarray(pairs, dtype=int).reshape(-1, 2).T
        bad = geometry(f, i, j)[2, "forward"]
        allowed = [p for p, fail in zip(pairs, bad) if not fail]
        earlier = partners(allowed, first=True)
        either = partners(pairs)
        depth, axes = frames(f)
        for c in f.select(f.all):
            pos = f.index[c + 180]
            for start, grid in zip(f.starts, f.aligned):
                z = np.searchsorted(f.t[pos], grid)
                bins = [pos[a:b].tolist() for a, b in zip(z, z[1:])]
                d, _, _, off, win = case(bins, either)
                assert bool(win) == bool(case(bins, earlier)[-1])
                if not win:
                    continue
                key = (f.stamp, int(start), c)
                possible.add(key)
                # Only pairs incident to the case can affect it. Permit either survivor.
                relevant = set(pos[z[0]:z[-1]])
                critical = {i for b in off if (b >= 12) == (d > 0) for i in bins[b]}
                safe, cuts = [], []
                for a, b in allowed:
                    if a not in relevant and b not in relevant:
                        continue
                    dt = (f.tick[b] - f.tick[a]) / 16000
                    proof = [separation(h[a], h[b], k, dt, depth, True) for h, k in axes]
                    if min(g for _, g in proof) <= 1e-10:
                        safe.append((a, b))
                    elif a in critical or b in critical:
                        cuts.append((f.tick[a], f.tick[b], *(f"{i}:{g:.8f}" for i, g in proof)))
                d, lo, hi, _, win = case(bins, partners(safe))
                print(*key, "separating directions, original min max", d, lo, hi)
                if not win:
                    ruled_out.add(key)
                    assert cuts
                    for cut in cuts:
                        print("excluded ticks, normal:gap in each frame", *cut)
                if key in EXAMPLES:
                    verify_example(f, key, safe, depth, axes[0], *EXAMPLES[key])
                    tolerance(f, key, bins, safe, depth, axes)
    print("Strict rows, primary deletions, any disjoint, primary matched, with other released partners")
    for year in sorted(caps):
        print(year, *caps[year])
    print("both", *sum(caps.values()))
    assert len(possible) == 5 and not ruled_out.intersection(EXAMPLES)
    assert possible == ruled_out.union(EXAMPLES)
    print("Candidates, ruled out, constructed", len(possible), len(ruled_out), len(EXAMPLES))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
