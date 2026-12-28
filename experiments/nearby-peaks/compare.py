"""T-3921. Count changes, hold the roster still and measure matched losses."""
from collections import Counter, defaultdict
from functools import lru_cache
from fractions import Fraction
from math import comb, floor, ceil

import numpy as np

from sample import RULES


def total(scores):
    if not scores:
        return 0, 0, 0
    x = np.array(list(scores.values()))
    return x.shape[0] * x.shape[1], int(x[:, :, :12].sum()), int(x[:, :, 12:].sum())


def change(active):
    return active[:, 12:].sum(1) - active[:, :12].sum(1)


def opposite(a, b):
    return [(c, int(j)) for c in sorted(a.keys() & b.keys())
            for j in np.flatnonzero(change(a[c]) * change(b[c]) < 0)]


def thinning(f, old, keep, ledger=None):
    """Expected losses with each side count fixed, including shared bins."""
    expected = 0.0
    for c in old:
        pos = f.index[c + 180]
        strata = defaultdict(Counter)
        removed, by_bin = Counter(), Counter()
        for j in pos:
            b = int(f.tick[j] // 80000)
            side = tuple(-1 if -12 <= d < 0 else int(0 <= d < 12)
                         for d in b - f.splits)
            strata[side][b] += 1
            removed[side] += int(not keep[j])
            by_bin[b] += int(not keep[j])
        for side, bins in strata.items():
            u = sum(abs(v) for v in side)
            n, k = sum(bins.values()), removed[side]
            for b, m in bins.items():
                chance = 0.0
                if m >= 2 and k >= m - 1:
                    ways = m * comb(n-m, k-m+1)
                    if k >= m:
                        ways += comb(n-m, k-m)
                    chance = ways / comb(n, k)
                expected += u * chance
                if ledger is not None:
                    lost = int(m >= 2 and m - by_bin[b] < 2)
                    ledger[min(m, 3)] += u * np.array([1, by_bin[b], m*k/n, lost, chance])
    return expected


def clean_pairs(f, old, fixed):
    """Exclude both sides if either bin meets any printed bout plus 0.5 s."""
    left, right = 100 * f.edges[:, :-1], 100 * f.edges[:, 1:]
    good = np.ones_like(left, bool)
    for t, end, _ in f.events:
        good &= (right <= t) | (left >= end + 50)
    take = good[:, :12][:, ::-1] & good[:, 12:]
    out = [int(take.sum()) * len(old)]
    for scores in (old, fixed):
        out.extend([sum(int((x[:, :12][:, ::-1] & take).sum()) for x in scores.values()),
                    sum(int((x[:, 12:] & take).sum()) for x in scores.values())])
    return out


@lru_cache(None)
def draws(k):
    index = np.random.default_rng(0).integers(0, k, (4000, k))
    m = np.zeros((len(index), k), int)
    np.add.at(m, (np.arange(len(index))[:, None], index), 1)
    return m


def interval(week, numerator, n):
    idx = n > 0
    weeks, j = np.unique(week[idx], return_inverse=True)
    if not len(weeks):
        return 0, np.nan, np.nan, np.nan
    d, m = np.bincount(j, numerator[idx]), np.bincount(j, n[idx])
    r = draws(len(weeks))
    # Keep matrix products integer for counts and ratios deterministic.
    if np.issubdtype(numerator.dtype, np.integer):
        d = d.astype(np.int64)
    ratios = (r @ d) / (r @ m.astype(np.int64))
    return len(weeks), d.sum() / m.sum(), *np.percentile(ratios, [2.5, 97.5])


def point(week, data):
    n, pre, post = data.T
    k, avg, lo, hi = interval(week, post - pre, 12 * n)
    small = n.sum() >= 300 and k >= 12 and min(lo, avg) > -0.04 and max(hi, avg) < 0.04
    return (int(n.sum()), int(pre.sum()), int(post.sum()), k,
            100 * avg, 100 * lo, 100 * hi, bool(small))


def sweep(f, old):
    """Changes are possible only one tick after an observed edge length."""
    cuts = sorted({128, 401, *(d+1 for _, edges in f.graph for _, d in edges)})
    out = np.empty((len(RULES), 273, 6), dtype=int)
    memo = {}
    for start, end in zip(cuts, cuts[1:]):
        for r, rule in enumerate(RULES):
            keep = f.merge(start, rule)
            key = keep.tobytes()
            if key not in memo:
                new = f.score(keep)
                shared = len(old.keys() & new.keys()) * len(f.starts)
                memo[key] = (*total(new), int((~keep).sum()), shared, len(opposite(old, new)))
            out[r, start-128:end-128] = memo[key]
    return out


def single(f, old, outside, counts, examples):
    """One possible deletion per linked row, even if several edges touch it."""
    partners = defaultdict(list)
    for i, edges in f.graph:
        for j, _ in edges:
            partners[i].append(j)
            partners[j].append(i)
    n0, b0, a0 = total(old)
    keep = f.all.copy()
    for i, mates in sorted(partners.items()):
        keep[i] = False
        centres = f.select(keep, [i])
        new = f.score(keep, centres)
        swapped = centres != list(old)
        # One row can cross the activity threshold of at most one bin per case.
        assert not opposite(old, new)
        n, b, a = total(new)
        far = [j for j in mates if outside[i] and outside[j]]
        tags = ["linked"]
        if far:
            tags.append("both outside")
        if swapped:
            tags.append("roster")
            if far:
                tags.append("outside roster")
        if (n, a-b) != (n0, a0-b0):
            tags.append("score via roster" if swapped else "score only")
            if far:
                assert swapped
                tags.append("outside score")
                if a-b != a0-b0:
                    tags.append("outside D")
        counts.update(tags)
        for tag in tags:
            if tag not in examples:
                j = min(far if "outside" in tag else mates)
                examples[tag] = (f.stamp, int(f.tick[i]), int(f.tick[j]), list(old), centres,
                                 (n0, a0-b0), (n, a-b))
        keep[i] = True


def heterogeneous(week, scan):
    """Post hoc enclosure for a separate (rule, cut) in every file.

    Bound the numerator and denominator separately. The sampled weeks
    must be identical under every choice. Use exact rational quantiles.
    """
    n = scan[:, :, :, 0]
    d = scan[:, :, :, 2] - scan[:, :, :, 1]
    low, high = n.min((1, 2)), n.max((1, 2))
    low_d, high_d = d.min((1, 2)), d.max((1, 2))
    return envelope(week, low, high, low_d, high_d)


def envelope(week, low, high, low_d, high_d):
    """Give independent file count and D intervals, return an outer weekly band."""
    weeks = np.unique(week[high > 0])
    assert np.array_equal(weeks, np.unique(week[low > 0]))
    table = np.array([[x[week == w].sum() for x in (low, high, low_d, high_d)]
                      for w in weeks])
    rows = np.vstack((table.sum(0), draws(len(weeks)) @ table))
    left, right = [], []
    for m, M, a, b in rows.tolist():
        left.append(Fraction(25*a, 3*(m if a < 0 else M)))
        right.append(Fraction(25*b, 3*(M if b < 0 else m)))

    def percentile(values, q):
        j, rem = divmod((len(values)-1)*q, 40)
        v = sorted(values)
        return ((40-rem)*v[j] + rem*v[j+1]) / 40

    lo, hi = percentile(left[1:], 1), percentile(right[1:], 39)
    out = (floor(1000*left[0]), ceil(1000*right[0]), floor(1000*lo), ceil(1000*hi))
    return (*rows[0].tolist(), len(weeks), *(x / 1000 for x in out))
